import configparser
import os
import re

from PyPDF2 import PdfReader
from langchain.text_splitter import TokenTextSplitter
from langchain_community.graphs import Neo4jGraph
from langchain_community.vectorstores import Neo4jVector
from langchain_core.documents.base import Document
from langchain_experimental.graph_transformers import LLMGraphTransformer
from langchain_openai import ChatOpenAI
from langchain_openai import OpenAIEmbeddings

from common.paths import BASE_PATH


class KnowledgeGraph:
    def __init__(self):
        self._set_environment()
        self.graph = Neo4jGraph()

    @staticmethod
    def _set_environment():
        config = configparser.ConfigParser()
        config.read(f"{BASE_PATH}/config.ini")

        api_keys = config["OpenAI"]["api_key"].split(",")
        os.environ["OPENAI_API_KEY"] = api_keys[0]

        os.environ["NEO4J_URI"] = config["Neo4J"]["NEO4J_URI"]
        os.environ["NEO4J_USERNAME"] = config["Neo4J"]["NEO4J_USERNAME"]
        os.environ["NEO4J_PASSWORD"] = config["Neo4J"]["NEO4J_PASSWORD"]

    def build_graph(self):
        def extract_text_from_pdf(pdf_path):
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text()
            return text

        directory_path = f"{BASE_PATH}/rag_data"

        docs = []
        for filename in os.listdir(directory_path):
            if filename.endswith(".pdf"):
                file_path = os.path.join(directory_path, filename)
                text = extract_text_from_pdf(file_path)
                docs.append(text)
            if filename.endswith(".txt"):
                file_path = os.path.join(directory_path, filename)
                with open(file_path, "r") as f:
                    docs.append(f.read())

        docs = [Document(text) for text in docs]
        print(f"{len(docs)} documents created from raw data")

        text_splitter = TokenTextSplitter(chunk_size=512, chunk_overlap=24)
        documents = text_splitter.split_documents(docs)

        llm = ChatOpenAI(temperature=0, model_name="gpt-3.5-turbo-0125")
        llm_transformer = LLMGraphTransformer(llm=llm)

        print("Building Graph Documents...")
        graph_documents = llm_transformer.convert_to_graph_documents(documents)
        print("Done Building Graph Documents.")
        print(f"{len(graph_documents)} documents created.")

        print("Uploading to Neo4J...")
        self.graph.add_graph_documents(
            graph_documents, baseEntityLabel=True, include_source=True
        )
        print("Done Uploading to Neo4J.")

    @staticmethod
    def retriever(input: dict):
        def truncate_after_n_words(text, n):
            # Split the text into words
            words = text.split()

            # Check if the length of words exceeds the limit
            if len(words) > n:
                # Truncate the list to n words and join them back into a string
                truncated_text = " ".join(words[:n])
                return truncated_text
            else:
                # If the text has less than or equal to n words, return the original text
                return text

        def remove_special_characters(text):
            pattern = r"[^a-zA-Z_\s]"

            cleaned_text = re.sub(pattern, "", text)

            return cleaned_text

        KnowledgeGraph._set_environment()

        vector_index = Neo4jVector.from_existing_graph(
            OpenAIEmbeddings(),
            url=os.getenv("NEO4J_URI"),
            username=os.getenv("NEO4J_USERNAME"),
            password=os.getenv("NEO4J_PASSWORD"),
            search_type="hybrid",
            node_label="Document",
            text_node_properties=["text"],
            embedding_node_property="embedding",
        )

        short_prompt = truncate_after_n_words(input["short_prompt"], 700)
        short_prompt = remove_special_characters(short_prompt)
        print(f"Search query: {short_prompt}")

        unstructured_data = [
            el.page_content for el in vector_index.similarity_search(short_prompt)
        ]

        final_data = f"""
        Unstructured data:
        {"#Document ".join(unstructured_data)}
            """
        return final_data


# g = KnowledgeGraph()
# g.build_graph()
