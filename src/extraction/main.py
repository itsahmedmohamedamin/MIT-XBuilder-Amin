from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, status, Body
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi import Request
from pydantic import BaseModel
from jose import JWTError, jwt
from passlib.context import CryptContext
import uvicorn
from pdf2image import convert_from_bytes
from pdf2image.exceptions import PDFInfoNotInstalledError
import logging
from enum import Enum
import datetime
import configparser
import math
from typing import Any, List, Optional
import os

from url.pipeline import start_way_back_pipeline
from pitch_deck.pipeline import multi_model_extraction
from common.models import (
    LlmType,
    FeatureSet,
    PredictionSet,
    ScoreMapping,
    WebsitePipelineConfiguration,
    PitchPipelineConfiguration,
)
from common.llm import TextFeatureExtractor
from common.paths import BASE_PATH
from common.utils import prediction_categories_mapping

# Configure Poppler path for pdf2image
poppler_path = os.path.join(BASE_PATH, "poppler", "poppler-23.08.0", "Library", "bin")
print(f"Setting Poppler path: {poppler_path}")
os.environ["PATH"] = poppler_path + os.pathsep + os.environ["PATH"]
print(f"PATH updated with Poppler: {poppler_path}")

# Configure Tesseract path for pytesseract
tesseract_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
os.environ["TESSDATA_PREFIX"] = r"C:\Program Files\Tesseract-OCR\tessdata"

app = FastAPI()

SECRET_KEY = "your_secret_key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Token URL for OAuth2PasswordBearer
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

config = configparser.ConfigParser()
config.read(f"{BASE_PATH}/config.ini")


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None


class User(BaseModel):
    username: str
    password: str


class UserInDB(User):
    hashed_password: str


fake_users_db = {
    "mithpi": {
        "username": config["API"]["username"],
        "hashed_password": pwd_context.hash(config["API"]["password"]),
    }
}


class ExtractionType(Enum):
    Website = "website"
    PitchDeck = "pitch_deck"


LLM_TYPE = LlmType.Gemini25


def create_response(extraction: FeatureSet, extraction_type: ExtractionType):
    return {
        "meta_data": {
            "llm_type": LLM_TYPE.name,
            "input_type": extraction_type.value,
            "extraction_time": datetime.datetime.now(),
        },
        "master_data": extraction,
    }


def categorize_scores(predictions: PredictionSet) -> dict:
    num_intervals = 3
    suffix = "score_mapping"
    scores = [
        "innovativeness",
        "scalability",
        "competition_intensity",
        "feasibility",
        "environmental_sustainability",
        "desirability",
        "viability",
        "success_score_llm",
        "problem_solution_fit_score",
        "success_score_ml",
        "success_score_calculated",
    ]
    d = {}

    for key, value in predictions.items():
        if ("explanation" not in key) and (suffix not in key) and (key in scores):
            max_value = max(prediction_categories_mapping[key]["value"])

            for i in range(1, num_intervals + 1):
                interval_upper_boarder = (max_value / num_intervals) * i
                if int(value) <= interval_upper_boarder:
                    d[f"{key}_{suffix}"] = ScoreMapping(i).name
                    break

    predictions.update(d)

    return predictions


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password):
    return pwd_context.hash(password)


def authenticate_user(fake_db, username: str, password: str):
    user = fake_db.get(username)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    return user


def create_access_token(data: dict, expires_delta: datetime.timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.datetime.utcnow() + expires_delta
    else:
        expire = datetime.datetime.utcnow() + datetime.timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        token_data = TokenData(username=username)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token_data


@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(fake_users_db, form_data.username, form_data.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["hashed_password"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/url_master_data")
async def extract_master_data(
    url: str = None,
    full_analysis: bool = False,
    pipeline_configuration: WebsitePipelineConfiguration = WebsitePipelineConfiguration.TextOnly,
    use_rag: bool = False,
    use_offline_data: bool = False,
    token: TokenData = Depends(verify_token),
):
    if url:
        extraction = start_way_back_pipeline(
            url,
            LLM_TYPE,
            full_analysis=full_analysis,
            pipeline_configuration=pipeline_configuration,
            use_rag=use_rag,
            use_offline_data=use_offline_data,
        )
        return create_response(extraction, ExtractionType.Website)
    else:
        raise HTTPException(status_code=400, detail="No URL or file provided")


@app.post("/pitch_deck_master_data")
async def extract_master_data(
    file: UploadFile = File(),
    full_analysis: bool = False,
    pipeline_configuration: PitchPipelineConfiguration = PitchPipelineConfiguration.OCRAndImages,
    id: str = None,
    use_rag: bool = False,
    token: TokenData = Depends(verify_token),
):
    if file:
        contents = await file.read()
        try:
            print("Converting PDF to images...")
            images = convert_from_bytes(contents)
            print(f"PDF converted successfully: {len(images)} pages")
        except PDFInfoNotInstalledError as e:
            print(f"Poppler not found: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Poppler not installed or not in PATH: {str(e)}"
            )
        except Exception as e:
            print(f"PDF conversion error: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Error converting PDF to images: {str(e)}"
            )
        try:
            extraction = multi_model_extraction(
                images,
                LLM_TYPE,
                full_analysis=full_analysis,
                pipeline_configuration=pipeline_configuration,
                c_id=id,
                use_rag=use_rag,
            )
            return create_response(extraction, ExtractionType.PitchDeck)
        except Exception as e:
            print(f"Error in multi_model_extraction: {str(e)}")
            import traceback
            traceback.print_exc()
            raise HTTPException(
                status_code=500, detail=f"Error in pitch deck processing: {str(e)}"
            )
    else:
        raise HTTPException(status_code=400, detail="No URL or file provided")


@app.post("/predict")
async def predict(data: FeatureSet, token: TokenData = Depends(verify_token)):
    def calculate_accumulated_success_score():
        s = 0
        count = 0
        for key, value in extraction.items():
            if key in ["innovativeness", "scalability", "competition_intensity"]:
                weight = prediction_categories_mapping[key].get("weight", 0)
                if weight == 0:
                    continue
                s = s + int(value) * weight
                count = count + 1
        result = s / (
            count - 1
        )  # competition_intensity is not included in the count due to its negative weight
        return math.floor(result + 0.5)

    try:
        extractor = TextFeatureExtractor(LLM_TYPE, use_rag=False)
        extraction = extractor.predict(data)

        extraction["success_score_calculated"] = calculate_accumulated_success_score()
        extraction = categorize_scores(extraction)

        return dict(sorted(extraction.items()))
    except Exception as e:
        print(data)
        raise HTTPException(
            status_code=500, detail=f"Could not process the provided data."
        )


class BusinessModelCanvasRequest(BaseModel):
    feature_data: FeatureSet
    prediction_data: PredictionSet


@app.post("/business_model_canvas")
async def business_model_canvas(
    data: BusinessModelCanvasRequest, token: TokenData = Depends(verify_token)
):
    try:
        extractor = TextFeatureExtractor(LLM_TYPE, use_rag=False)
        extraction = extractor.create_business_model_canvas(
            data.feature_data, data.prediction_data
        )

        return dict(sorted(extraction.items()))

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Could not process the provided data."
        )


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
