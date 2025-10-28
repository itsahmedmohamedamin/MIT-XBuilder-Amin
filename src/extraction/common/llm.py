import base64
import configparser
import json
import os
import random
import time
import typing
from io import BytesIO
from itertools import cycle
from typing import TypeVar

import google.generativeai as genai
import openai
import requests
import tiktoken
from PIL import Image
from PyPDF2 import PdfReader
from google.api_core.exceptions import (
    ResourceExhausted,
    DeadlineExceeded,
    InternalServerError,
)
from langchain_chroma import Chroma
from langchain_core.documents.base import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts.chat import ChatPromptTemplate
from langchain_core.runnables import (
    RunnableParallel,
)
from langchain_core.vectorstores import VectorStoreRetriever
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_openai import ChatOpenAI
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.rate_limiters import InMemoryRateLimiter
from openai import OpenAI

from common.graph import KnowledgeGraph
from common.models import (
    LlmType,
    FeatureSet,
    LlmInput,
    PredictionSet,
    BusinessModelCanvasSet,
    SentimentEmotionSet,
    VisualFeatureSetWebsite,
    VisualFeatureSetPitchDeck,
    PlayfulFeatureSetWebsite,
    PlayfulFeatureSetPitchDeck,
)
from common.output_postprocessor import clean_llm_outputs
from common.paths import BASE_PATH
from common.utils import (
    feature_categories_mapping,
    prediction_categories_mapping,
    business_model_canvas_mapping,
    FeatureType,
    sentiment_categories_mapping,
    visual_categories_mapping,
    pitch_soft_categories_mapping,
    playful_feature_mapping,
)

# Define a type variable for the feature set types
T = TypeVar("T", bound="FeatureSet")


def class_to_json(schema) -> dict:
    json_result = {}
    for key, value in schema.__annotations__.items():
        if "list" in str(value).lower():
            json_result[key] = f"<{key}1>', '<{key}2>', ..."
        else:
            json_result[key] = "<your_response>"

    return json_result


def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def save_image(image_data):
    temp_image_path = os.path.join(BASE_PATH, f"temp/openai_temp_image.png")
    if type(image_data) is list:
        image = image_data[0]
    else:
        image = image_data

    image.save(temp_image_path)

    return temp_image_path


class LlmWrapperInterface:
    def __init__(self, llm_type: LlmType):
        self.llm_type = llm_type

    def ask(self, data: LlmInput, generation_config=None, use_rag: bool = False) -> str:
        """Get response of LLM for the question based on the given data"""
        pass


class Llama3(LlmWrapperInterface):
    def ask(self, data: LlmInput, generation_config=None, use_rag: bool = False) -> str:
        url = "http://localhost:11434/api/generate"
        data = {
            "model": self.llm_type.value,
            "prompt": data.prompt + data.text_data,
        }

        response = requests.post(url, json=data)

        fluent_text = "".join(
            [
                json.loads(item)["response"] if item.strip() else ""
                for item in response.text.split("\n")
                if item.strip()
            ]
        )

        return fluent_text


class Llava(LlmWrapperInterface):
    def ask(self, data: LlmInput, generation_config=None, use_rag: bool = False) -> str:
        url = "http://localhost:11434/api/generate"
        images = []

        if data.image_data is not None:
            buffered = BytesIO()
            image = data.image_data

            # Save the image to the buffer in the desired format (e.g., PNG or JPEG)
            image.save(buffered, format="PNG")

            # Get the binary data from the buffer
            image_binary = buffered.getvalue()

            # Encode the binary data to a base64 string
            image_base64 = base64.b64encode(image_binary).decode("utf-8")

            images.append(image_base64)

        data = {
            "model": self.llm_type.value,
            "prompt": data.prompt + data.text_data,
            "images": images,
        }

        response = requests.post(url, json=data)

        fluent_text = "".join(
            [
                json.loads(item)["response"] if item.strip() else ""
                for item in response.text.split("\n")
                if item.strip()
            ]
        )

        return fluent_text


class LangchainLlm(LlmWrapperInterface):
    def __init__(self, llm_type: LlmType):
        try:
            print(f"Initializing LangchainLlm with type: {llm_type}")
            super().__init__(llm_type)

            self.model = self._set_model(llm_type)
            print("LangchainLlm initialized successfully")
            # self.retriever = self._build_vectorstore(llm_type)
        except Exception as e:
            print(f"ERROR in LangchainLlm.__init__: {str(e)}")
            import traceback
            traceback.print_exc()
            raise

    @staticmethod
    def _set_model(llm_type: LlmType):
        try:
            print(f"Setting up model for LLM type: {llm_type}")
            config = configparser.ConfigParser()
            config.read(f"{BASE_PATH}/config.ini")
            print("Config file read successfully")

            rate_limiter = InMemoryRateLimiter(
                requests_per_second=0.2,  # <-- Can only make a request once every 10 seconds!!
                check_every_n_seconds=0.1,  # Wake up every 100 ms to check whether allowed to make a request,
                max_bucket_size=10,  # Controls the maximum burst size.
            )
            print("Rate limiter created successfully")

            if llm_type == LlmType.GPT4:
                print("Setting up GPT4 model...")
                api_keys = config["OpenAI"]["api_key"].split(",")
                os.environ["OPENAI_API_KEY"] = api_keys[0]
                print("GPT4 API key set")
                return ChatOpenAI(model=llm_type.value, rate_limiter=rate_limiter)

            if llm_type == LlmType.Gemini15 or llm_type == LlmType.Gemini25:
                print("Setting up Gemini model...")
                api_keys = config["Google"]["developer_api_key"].split(",")
                print(f"API key found: {api_keys[0][:10]}...{api_keys[0][-10:] if api_keys[0] else 'EMPTY'}")
                os.environ["GOOGLE_API_KEY"] = api_keys[0]
                print("Gemini API key set in environment")
                
                # return ChatVertexAI(model=llm_type.value)
                model = ChatGoogleGenerativeAI(
                    model=llm_type.value,
                    google_api_key=api_keys[0],
                    rate_limiter=rate_limiter,
                )
                print("Gemini model created successfully")
                return model
        except Exception as e:
            print(f"ERROR in _set_model: {str(e)}")
            import traceback
            traceback.print_exc()
            raise

    @staticmethod
    def _build_vectorstore(llm_type: LlmType) -> VectorStoreRetriever:
        def extract_text_from_pdf(pdf_path):
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text()
            return text

        if llm_type == LlmType.GPT4:
            embedding = OpenAIEmbeddings()
        if llm_type == LlmType.Gemini15 or LlmType.Gemini25:
            embedding = GoogleGenerativeAIEmbeddings(model="models/embedding-001")

        directory_path = f"{BASE_PATH}/rag_data"

        docs = []
        for filename in os.listdir(directory_path):
            if filename.endswith(".pdf"):
                file_path = os.path.join(directory_path, filename)
                text = extract_text_from_pdf(file_path)
                docs.append(text)

        docs = [Document(text) for text in docs]

        # Split the documents into chunks for vector storage
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200
        )
        splits = text_splitter.split_documents(docs)

        # Create the vectorstore using Chroma with OpenAI embeddings
        vectorstore = Chroma.from_documents(documents=splits, embedding=embedding)

        # Return the vectorstore retriever
        return vectorstore.as_retriever(
            search_type="similarity", search_kwargs={"k": 6}
        )

    def ask(
        self, input_data: LlmInput, generation_config=None, use_rag: bool = False
    ) -> str:
        def get_system_prompt(generation_config, use_rag):
            if generation_config is not None:
                system_prompt = """
                    Please respond in the following JSON format. DO NEVER do use characters like \' or \" in the outputs. DO NOT even escape them! It is super important that you return VALID JSON!
                    \n\n
                    {format_instructions}
                    \n\n
                    Use the following pieces of context to answer the question at the end.
                    If you don't know the answer, just say None, don't try to make up an answer.
                """

                invoke_dict.update(
                    {
                        "format_instructions": str(
                            class_to_json(generation_config["response_schema"])
                        ),
                        "short_prompt": f"{input_data.short_prompt} \n\n {input_data.text_data}",
                    }
                )
            else:
                system_prompt = """
                    Use the following pieces of context to answer the question at the end.
                    If you don't know the answer, just say None, don't try to make up an answer.
                """

                invoke_dict.update({"short_prompt": f"{input_data.short_prompt}"})

            if use_rag:
                system_prompt = system_prompt + "\n {context}"

            return system_prompt

        def get_chain(use_rag):
            if use_rag:
                c = (
                    RunnableParallel(
                        {
                            "context": KnowledgeGraph.retriever,
                            "input": lambda _: invoke_dict["input"],
                            "format_instructions": lambda _: invoke_dict[
                                "format_instructions"
                            ],
                            "image_data": lambda _: invoke_dict["image_data"],
                        }
                    )
                    | prompt
                    | self.model
                    | StrOutputParser()
                )
            else:
                c = (
                    RunnableParallel(
                        {
                            "input": lambda _: invoke_dict["input"],
                            "format_instructions": lambda _: invoke_dict[
                                "format_instructions"
                            ],
                            "image_data": lambda _: invoke_dict["image_data"],
                        }
                    )
                    | prompt
                    | self.model
                    | StrOutputParser()
                )

            return c

        invoke_dict = {
            "short_prompt": "",
            "input": "",
            "image_data": "",
            "context": "",
            "format_instructions": "",
        }

        system_prompt = get_system_prompt(generation_config, use_rag)

        full_prompt = f"\n\n{input_data.prompt} \n\n {input_data.text_data} \n\n"

        if input_data.image_data is not None:
            image_path = save_image(input_data.image_data)
            image_data = encode_image(image_path)

            prompt = ChatPromptTemplate.from_messages(
                [
                    ("system", system_prompt),
                    (
                        "user",
                        [
                            {"type": "text", "text": "{input}"},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": "data:image/jpeg;base64,{image_data}"
                                },
                            },
                        ],
                    ),
                ]
            )

            invoke_dict.update({"input": full_prompt, "image_data": image_data})
        else:
            prompt = ChatPromptTemplate.from_messages(
                [
                    ("system", system_prompt),
                    (
                        "user",
                        [
                            {"type": "text", "text": "{input}"},
                        ],
                    ),
                ]
            )

            invoke_dict.update({"input": full_prompt})

        chain = get_chain(use_rag)

        response = chain.invoke(invoke_dict)

        return response


class Gemini(LlmWrapperInterface):
    def __init__(self, llm_type: LlmType):
        super().__init__(llm_type)

        self.current_api_key = ""

    def _get_model(self, generation_config=None):
        config = configparser.ConfigParser()
        config.read(f"{BASE_PATH}/config.ini")

        api_keys = config["Google"]["developer_api_key"].split(",")
        api_keys = [key for key in api_keys if key != self.current_api_key]

        # if there is no alternative key do not change the current API key
        if len(api_keys) > 0:
            self.current_api_key = random.choice(api_keys)

        genai.configure(api_key=self.current_api_key)
        return genai.GenerativeModel(
            self.llm_type.value, generation_config=generation_config
        )

    def ask(
        self,
        input_data: LlmInput,
        generation_config=None,
        use_rag: bool = False,
        retry_count=0,
        max_retries=100,
        is_internal_error=False,
    ) -> str:
        def wait_and_retry(e):
            print(e)
            print("Sleeping for the next 15s...")
            time.sleep(15)
            print("Continuing with new key...")

            ie = False
            if e.code == 500:
                ie = True

            return self.ask(
                input_data=input_data,
                generation_config=generation_config,
                use_rag=use_rag,
                retry_count=retry_count + 1,
                max_retries=max_retries,
                is_internal_error=ie,
            )

        if generation_config is not None:
            model = self._get_model(generation_config=generation_config)
            full_prompt = (
                f"NEVER do use characters like ' or \" in the outputs. ONLY for the JSON format!!"
                f"\n\n{input_data.prompt} \n\n {input_data.text_data} \n\n"
            )

            if (
                is_internal_error
            ):  # Gemini seems to have problems with the generation_config. Let's put the response JSON in the prompt.
                model = self._get_model(generation_config=generation_config)
                full_prompt = (
                    f"Please respond in the following JSON format. NEVER do use characters like ' or \" in the outputs. ONLY for the JSON format: {class_to_json(generation_config['response_schema'])}"
                    f"\n\n{input_data.prompt} \n\n {input_data.text_data} \n\n"
                )
        else:
            model = self._get_model(generation_config=None)
            full_prompt = f"\n\n{input_data.prompt} \n\n {input_data.text_data} \n\n"

        if input_data.image_data is not None:
            if type(input_data.image_data) is list:
                content = [full_prompt]
                for image in input_data.image_data:
                    content.append(image)
            else:
                content = [full_prompt, input_data.image_data]
        else:
            content = [full_prompt]

        try:
            response = model.generate_content(content, stream=False)
        except ResourceExhausted as e:
            if retry_count < max_retries:
                return wait_and_retry(e)
            else:
                print("Max retries reached for ResourceExhausted.")
                raise
        except DeadlineExceeded as e:
            if retry_count < max_retries:
                return wait_and_retry(e)
            else:
                print("Max retries reached for DeadlineExceeded.")
                raise
        except InternalServerError as e:
            if retry_count < max_retries:
                return wait_and_retry(e)
            else:
                print("Max retries reached for InternalServerError.")
                raise
        except Exception as e:
            if retry_count < max_retries:
                return wait_and_retry(e)
            else:
                print("Max retries reached for General Error.")
                raise

        response.resolve()

        try:
            return response.text
        except:  # safety rating hits
            print("error we currently cant handle occurred in the response")
            return ""


class OpenAIClient(LlmWrapperInterface):
    def __init__(self, llm_type: LlmType):
        super().__init__(llm_type)

        config = configparser.ConfigParser()
        config.read(f"{BASE_PATH}/config.ini")

        self.api_keys = cycle(config["OpenAI"]["api_key"].split(","))
        self.switch_api_key()

        self.rate_limit_reset_time = None

    def switch_api_key(self):
        self.current_key = next(self.api_keys)

        self.client = OpenAI(
            api_key=self.current_key,
        )

    @staticmethod
    def truncate_tokens(text, max_tokens):
        # Initialize the tokenizer for the specified model
        enc = tiktoken.get_encoding("cl100k_base")

        # Tokenize the text
        tokens = enc.encode(text)

        # Truncate to 30,000 tokens
        truncated_tokens = tokens[:max_tokens]

        # Decode the tokens back to text
        truncated_text = enc.decode(truncated_tokens)

        return truncated_text

    def ask(
        self,
        input_data: LlmInput,
        generation_config: typing.TypedDict = None,
        use_rag: bool = False,
    ) -> str:
        while True:
            try:
                # Check if we need to wait for rate limiting
                if (
                    self.rate_limit_reset_time
                    and time.time() < self.rate_limit_reset_time
                ):
                    wait_time = self.rate_limit_reset_time - time.time()
                    print(
                        f"OpenAI API: Rate limit exceeded, waiting for {wait_time:.2f} seconds"
                    )
                    time.sleep(wait_time)

                if generation_config is None:
                    full_prompt = f"{input_data.prompt} \n\n{input_data.text_data}"
                    reduced_tokens = self.truncate_tokens(full_prompt, 19500)
                else:
                    full_prompt = (
                        f"Please respond in the following JSON format. Do NEVER use characters like ' or \" in the texts. ONLY for the JSON format: {class_to_json(generation_config['response_schema'])}"
                        f"\n\n {input_data.prompt} \n\n{input_data.text_data}"
                    )
                    reduced_tokens = self.truncate_tokens(full_prompt, 19500)

                if input_data.image_data is None:
                    response = self.client.chat.completions.create(
                        messages=[
                            {
                                "role": "user",
                                "content": reduced_tokens,
                            }
                        ],
                        model=self.llm_type.value,
                    )
                else:
                    temp_image_path = save_image(input_data.image_data)

                    response = self.client.chat.completions.create(
                        messages=[
                            {
                                "role": "user",
                                "content": [
                                    {"type": "text", "text": reduced_tokens},
                                    {
                                        "type": "image_url",
                                        "image_url": {
                                            "url": f"data:image/png;base64,{encode_image(temp_image_path)}"
                                        },
                                    },
                                ],
                            }
                        ],
                        model=self.llm_type.value,
                    )

                return response.choices[0].message.content

            except openai.RateLimitError as e:
                print("Rate limit error:", e)
                self.switch_api_key()
                self.rate_limit_reset_time = time.time() + 15  # Wait for 60 seconds

            except openai.AuthenticationError as e:
                print("API key exhausted or invalid:", e)
                self.switch_api_key()  # Switch to the next API key

            except openai.OpenAIError as e:
                print("OpenAI error:", e)
                time.sleep(5)  # Wait before retrying


class TextFeatureExtractor:
    def __init__(self, llm_type: LlmType, use_rag=False):
        try:
            print(f"Initializing TextFeatureExtractor with LLM type: {llm_type}")
            self.llm_type = llm_type
            self.llm = self._get_llm_by_type(llm_type)
            print("TextFeatureExtractor initialized successfully")
        except Exception as e:
            print(f"ERROR in TextFeatureExtractor.__init__: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
        self.use_rag = use_rag

    def analyze(self, text_data: str, image_data: Image.Image | None) -> T:
        prompt = (
            "You are Kim, a VC start up expert. Extract all relevant features from this venture and write a comprehensive summary optimized for LLM understanding. "
            "The summary should include detailed information about the product, the company, the team, the market, "
            "and the business model. Specifically, address the following aspects:"
            f"{str(list(feature_categories_mapping.keys()))}. "
        )

        d = LlmInput(
            prompt=prompt,
            short_prompt=prompt,
            text_data=text_data,
            image_data=image_data,
        )

        print("Working on summary...")
        self.summary_text = self.llm.ask(d, use_rag=False)

        print("Working on hard fact feature extraction...")
        feature_dict = self._extract_hard_facts(self.summary_text)

        print("Done with feature extraction.")

        return FeatureSet(**json.loads(feature_dict))

    def predict(self, feature_set: FeatureSet) -> PredictionSet:
        score_prompts = [
            self.get_prompt_for_feature(feature_name, category_dict)
            for feature_name, category_dict in prediction_categories_mapping.items()
        ]

        prompt = f"You are Kim, a VC start up expert. For the venture summary below please extract the following feature: \n {score_prompts}"
        text_data = str(feature_set)

        generation_config = {
            "response_mime_type": "application/json",
            "response_schema": PredictionSet,
        }

        d = LlmInput(prompt=prompt, text_data=text_data, image_data=None)

        result = self.llm.ask(d, generation_config=generation_config)

        print("Done with prediction set.")

        result = clean_llm_outputs(result, prediction_categories_mapping)

        return PredictionSet(**json.loads(result))

    def create_business_model_canvas(
        self, feature_set: FeatureSet, prediction_set: PredictionSet
    ) -> BusinessModelCanvasSet:
        canvas_prompts = [
            self.get_prompt_for_feature(feature_name, category_dict)
            for feature_name, category_dict in business_model_canvas_mapping.items()
        ]
        prompt = f"You are Kim, a VC start up expert. For the creation of a business model canvas of the given company, please extract the following features as seen below: \n {canvas_prompts}"
        text_data = str(feature_set) + "\n" + str(prediction_set)

        generation_config = {
            "response_mime_type": "application/json",
            "response_schema": BusinessModelCanvasSet,
        }

        d = LlmInput(prompt=prompt, text_data=text_data, image_data=None)

        result = self.llm.ask(d, generation_config=generation_config)

        print("Done with business model canvas set.")

        result = clean_llm_outputs(result, business_model_canvas_mapping)

        return BusinessModelCanvasSet(**json.loads(result))

    def _extract_hard_facts(
        self, text_data: str, current_retry: int = 0, max_retries: int = 5
    ):
        prompt = (
            f"You are Kim, a VC start up expert. For the venture summary below please extract the following features: \n "
            f"{[self.get_prompt_for_feature(key, feature_categories_mapping[key]) for key in FeatureSet.__annotations__.keys()]}"
            "\n\n Always assign a category and use the full provided spectrum. Think silently step by step. If you can't find information for a feature, output None for the respective feature. "
            'Please do not provide the descriptions for the categories (starting with "(Description:"'
        )

        short_prompt = (
            f"You are Kim, a VC start-up expert. For the venture summary below, please extract the following features: \n "
            f"{str(list(feature_categories_mapping.keys()))}"
        )

        generation_config = {
            "response_mime_type": "application/json",
            "response_schema": FeatureSet,
        }

        d = LlmInput(
            prompt=prompt,
            short_prompt=short_prompt,
            text_data=text_data,
            image_data=None,
        )

        feature_dict = self.llm.ask(
            d, generation_config=generation_config, use_rag=self.use_rag
        )

        feature_dict = clean_llm_outputs(feature_dict, feature_categories_mapping)

        if (feature_dict == "{}") and (current_retry < max_retries):
            return self._extract_hard_facts(text_data, current_retry=current_retry + 1)
        else:
            return feature_dict

    def analyze_playful_features(self, text_data, image_data, feature_set):
        print("Working on playful feature extraction...")

        prompt = (
            f"You are Kim, a VC start up expert. For the venture information below please extract the following playful features: \n "
            f"{[self.get_prompt_for_feature(key, playful_feature_mapping[key]) for key in feature_set.__annotations__.keys()]}"
            "\n\n Always assign a category and use the full provided spectrum. Think silently step by step. If you can't find information for a feature output None for the respective feature. "
            'Please do not provide the descriptions for the categories (starting with "(Description:"'
        )

        short_prompt = (
            f"You are Kim, a VC start up expert. For the venture information below please extract the following playful features: \n "
            f"{str(list(playful_feature_mapping.keys()))}"
        )

        generation_config = {
            "response_mime_type": "application/json",
            "response_schema": feature_set,
        }

        d = LlmInput(
            prompt=prompt,
            short_prompt=short_prompt,
            text_data=text_data,
            image_data=image_data,
        )

        feature_dict = self.llm.ask(
            d, generation_config=generation_config, use_rag=self.use_rag
        )

        feature_dict = clean_llm_outputs(feature_dict, playful_feature_mapping)

        print("Done with playful feature extraction.")

        return PlayfulFeatureSetPitchDeck(**json.loads(feature_dict))

    @staticmethod
    def get_prompt_for_feature(feature_name: str, category_dict: dict):
        prompt = ""

        if category_dict["type"] == FeatureType.CATEGORICAL:
            prompt = f"{feature_name}: Categorize this feature under: {str(category_dict['value'])}."
        if category_dict["type"] == FeatureType.CATEGORICAL_EXPLAINED:
            prompt = (
                f"{feature_name}: Categorize this feature under: {str(category_dict['value'])}. "
                f"Explanation of the feature: {category_dict['explanation']}. \n"
                f"Please explain your categorization in one sentence. "
                f"Include this explanation in the {feature_name}_explanation field of the provided data structure you should return."
                f'Please do not provide the descriptions for the categories (starting with "(Description:"'
            )
        if category_dict["type"] == FeatureType.CATEGORICAL_LIST:
            prompt = (
                f"{feature_name}: Categorize this feature under: {str(category_dict['value'])}."
                f"You can choose multiple categories. Only name the matching categories and return them comma separated string, NOT as a list"
                f'Please do not provide the descriptions for the categories (starting with "(Description:"'
            )
        if category_dict["type"] == FeatureType.NUMERIC_SCALE_EXPLAINED:
            prompt = (
                f"Feature: {feature_name}. "
                f"Categorize this feature under: {category_dict['value']}. The scale goes from lowest (small number) to highest (high number)."
                f"Explanation of the feature: {category_dict['explanation']}. \n"
                f"Please explain your categorization in one sentence. "
                f"Include this explanation in the {feature_name}_explanation field of the provided data structure you should return."
            )
        if category_dict["type"] == FeatureType.NUMERIC_SCALE:
            prompt = (
                f"Feature: {feature_name}. "
                f"Categorize this feature under: {category_dict['value']}. The scale goes from lowest (small number) to highest (high number)."
                "Only return the number, nothing else, also no description."
            )
        if category_dict["type"] == FeatureType.NUMERIC:
            if category_dict["value"] is not None:
                prompt = f"{feature_name}: {str(category_dict['value'])}"
            else:
                prompt = f"{feature_name}:"

            prompt = (
                prompt + f"Only return the number, nothing else, also no description."
            )
        if category_dict["type"] == FeatureType.TEXT:
            prompt = f"{feature_name}: {str(category_dict['value'])}"
        if category_dict["type"] == FeatureType.LIST:
            prompt = f"{feature_name}: {str(category_dict['value'])} \n"
        if category_dict["type"] == FeatureType.LIST_EXPLAINED:
            prompt = (
                f"{feature_name}: {str(category_dict['value'])}. \n"
                f"Please explain your output for each entry of the list in one sentence. "
                f"Include these explanation entries as a list separated by ; in the {feature_name}_explanation field of the provided data structure you should return. Only use ; for the separation of the entries and do not use commas or any other characters."
            )
        return prompt

    @staticmethod
    def _get_llm_by_type(llm_type: LlmType) -> LlmWrapperInterface:
        try:
            print(f"Getting LLM by type: {llm_type}")
            if llm_type == LlmType.LLama3:
                print("Creating Llama3 LLM...")
                return Llama3(llm_type)
            if llm_type == LlmType.Gemini15 or llm_type == LlmType.Gemini25:
                print("Creating LangchainLlm for Gemini...")
                return LangchainLlm(llm_type)
            if llm_type == LlmType.LLava:
                print("Creating Llava LLM...")
                return Llava(llm_type)
            if llm_type == LlmType.GPT4:
                print("Creating LangchainLlm for GPT4...")
                return LangchainLlm(llm_type)
            # Add other LLM type checks and their corresponding classes here
            else:
                raise ValueError(f"Unsupported LLM type: {llm_type}")
        except Exception as e:
            print(f"ERROR in _get_llm_by_type: {str(e)}")
            import traceback
            traceback.print_exc()
            raise


class WebsiteTextFeatureExtractor(TextFeatureExtractor):
    def analyze(
        self,
        text_data: dict,
        image_data: list[Image.Image] | None,
        full_analysis: bool = False,
    ) -> FeatureSet:

        return_set = super().analyze(text_data["website_text"], None)

        if full_analysis:
            sentiment_feature_set = self.analyze_sentiment(text_data["website_text"])

            if (text_data["html"] is None) and (image_data is None):
                visual_feature_set = "{}"
            else:
                visual_feature_set = self.analyze_visual_features(
                    html_content=text_data["html"], images=image_data
                )

            playful_features = self.analyze_playful_features(
                text_data, image_data, PlayfulFeatureSetWebsite
            )

            return_set = {
                "hard_facts": return_set,
                "sentiment": sentiment_feature_set,
                "visual_features": visual_feature_set,
                "playful_features": playful_features,
            }

        return return_set

    def analyze_sentiment(self, website_text):
        prompt = (
            f"You are Kim, a sentiment and language expert. For the website text of a venture below please extract the following sentiment and language features: \n "
            f"{[self.get_prompt_for_feature(key, sentiment_categories_mapping[key]) for key in SentimentEmotionSet.__annotations__.keys()]}"
            "\n\n Always assign a category and use the full provided spectrum. Think silently step by step. If you can't find information for a feature output None for the respective feature. "
            'Please do not provide the descriptions for the categories (starting with "(Description:"'
        )

        short_prompt = (
            f"You are Kim, a sentiment and language expert. For the website text of a venture below please extract the following sentiment and language features: \n "
            f"{str(list(sentiment_categories_mapping.keys()))}"
        )

        generation_config = {
            "response_mime_type": "application/json",
            "response_schema": SentimentEmotionSet,
        }

        d = LlmInput(
            prompt=prompt,
            short_prompt=short_prompt,
            text_data=website_text,
            image_data=None,
        )

        print("Working on sentiment & emotion feature extraction...")
        feature_dict = self.llm.ask(
            d, generation_config=generation_config, use_rag=self.use_rag
        )

        feature_dict = clean_llm_outputs(feature_dict, sentiment_categories_mapping)
        print("Done with sentiment & emotion extraction.")

        return SentimentEmotionSet(**json.loads(feature_dict))

    def analyze_visual_features(
        self, html_content: str, images: list[Image]
    ) -> VisualFeatureSetWebsite:
        images_data = None
        text_data = ""
        prompt_start = ""

        if html_content is not None:
            text_data = html_content
            prompt_start = "the HTML code of the website given below."

        if images is not None:
            images_data = images
            prompt_start = "the website screenshot attached."

        prompt = (
            f"You are Kim, a design and communication expert. Please extract the following features from {prompt_start} The features to extract are: \n\n"
            f"{[self.get_prompt_for_feature(key, visual_categories_mapping[key]) for key in VisualFeatureSetWebsite.__annotations__.keys()]}"
            "\n\n Always assign a category and use the full provided spectrum. Think silently step by step. If you can't find information for a feature output None for the respective feature. "
            'Please do not provide the descriptions for the categories (starting with "(Description:"'
        )

        short_prompt = (
            f"You are Kim, a design and communication expert. Please extract the following features from {prompt_start} The features to extract are: \n\n"
            f"{str(list(visual_categories_mapping.keys()))}"
        )

        d = LlmInput(
            prompt=prompt,
            short_prompt=short_prompt,
            text_data=text_data,
            image_data=images_data,
        )

        print("Working on visual feature extraction...")
        generation_config = {
            "response_mime_type": "application/json",
            "response_schema": VisualFeatureSetWebsite,
        }
        feature_dict = self.llm.ask(
            d, generation_config=generation_config, use_rag=self.use_rag
        )

        feature_dict = clean_llm_outputs(feature_dict, visual_categories_mapping)
        print("Done with visual feature extraction.")

        return VisualFeatureSetWebsite(**json.loads(feature_dict))


class PitchDeckTextFeatureExtractor(TextFeatureExtractor):
    def analyze(
        self,
        text_data: str,
        image_data: Image.Image | None,
        full_analysis: bool = False,
    ) -> FeatureSet:
        return_set = super().analyze(text_data, image_data)

        if full_analysis:
            visual_feature_set = (self.analyze_visual_features(text_data, image_data),)
            playful_features = self.analyze_playful_features(
                text_data, image_data, PlayfulFeatureSetPitchDeck
            )

            return_set = {
                "hard_facts": return_set,
                "visual_features": visual_feature_set,
                "playful_features": playful_features,
            }

        return return_set

    def analyze_visual_features(
        self, text_content: str, images
    ) -> VisualFeatureSetPitchDeck:
        images_data = None
        text_data = ""

        if text_content is not None:
            text_data = text_content

        if images is not None:
            images_data = images

        prompt = (
            f"You are Kim, a design and communication expert. Please extract the following features: \n"
            f"{[self.get_prompt_for_feature(key, pitch_soft_categories_mapping[key]) for key in VisualFeatureSetPitchDeck.__annotations__.keys()]}"
            "\n\n Always assign a category and use the full provided spectrum. Think silently step by step. If you can't find information for a feature output None for the respective feature. "
            'Please do not provide the descriptions for the categories (starting with "(Description:"'
        )

        short_prompt = (
            f"You are Kim, a design and communication expert. Please extract the following features: \n"
            f"{str(list(pitch_soft_categories_mapping.keys()))}"
        )

        d = LlmInput(
            prompt=prompt,
            short_prompt=short_prompt,
            text_data=text_data,
            image_data=images_data,
        )

        generation_config = {
            "response_mime_type": "application/json",
            "response_schema": VisualFeatureSetPitchDeck,
        }
        feature_dict = self.llm.ask(
            d, generation_config=generation_config, use_rag=self.use_rag
        )

        feature_dict = clean_llm_outputs(feature_dict, pitch_soft_categories_mapping)

        return VisualFeatureSetPitchDeck(**json.loads(feature_dict))
