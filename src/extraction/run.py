import uuid
import os
import argparse

import pandas as pd
import requests
import json

from common.models import (
    WebsitePipelineConfiguration,
    LlmType,
    PitchPipelineConfiguration,
)
from common.mongo_db_client import MongoDBClient, MongoCollection
from common.utils import BASE_PATH
from way_back_machine.crunchbase_client import CrunchbaseClient

BASE_URL = "http://0.0.0.0:8000"


def get_token():
    url = f"{BASE_URL}/token"

    payload = "username=mithpi&password=super_secret_password"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}

    response = requests.request("POST", url, headers=headers, data=payload)
    r = json.loads(response.text)

    return r["access_token"]


def get_extraction_for_website(
    company_url, pipeline_configuration: WebsitePipelineConfiguration, use_rag
):
    try:
        token = get_token()
        url = f"{BASE_URL}/url_master_data?url={company_url}&full_analysis=true&pipeline_configuration={pipeline_configuration.value}&use_rag={use_rag}&use_offline_data={False}"

        payload = {}
        headers = {"accept": "application/json", "Authorization": f"Bearer {token}"}

        response = requests.request("GET", url, headers=headers, data=payload)

        return json.loads(response.text)
    except:
        return None


def run_website_extraction():
    def call_api_for_websites(data, config, use_rag):
        if type(config) is WebsitePipelineConfiguration:
            company_url = data["company_url"]

            master_data = None
            extraction = get_extraction_for_website(company_url, config, use_rag)
            if extraction is not None:
                master_data = extraction["master_data"]

            company_info = {
                "company_url": company_url,
                "company_id": data["company_id"],
                "company_name": data["company_name"],
                "permalink": data["permalink"],
                "stage": data["stage"],
                "feature_set": master_data,
                "pipeline_configuration": config.value,
                "is_sustainable": data["is_sustainable"],
                "use_rag": use_rag,
            }

            mongo_db_client.add_or_update_features_for_company(
                company_info, c.value, use_rag
            )

    mongo_db_client_web_data = MongoDBClient(MongoCollection.WebData)
    mongo_db_client = MongoDBClient(MongoCollection.Website)

    all_web_data = mongo_db_client_web_data.get_all()
    for web_data in all_web_data:
        for c in WebsitePipelineConfiguration:
            call_api_for_websites(web_data, c, False)

        # call_api_for_websites(web_data, WebsitePipelineConfiguration.TextAndScreenshots, False) # No RAG


def run_pitch_deck_extraction():
    def call_api_for_pitch_deck(config, use_rag):
        if type(config) is PitchPipelineConfiguration:
            url = f"{BASE_URL}/pitch_deck_master_data?full_analysis=true&pipeline_configuration={config.value}&id={c_id}&use_rag={use_rag}"

            token = get_token()
            payload = {}
            headers = {"accept": "application/json", "Authorization": f"Bearer {token}"}

            files = [
                (
                    "file",
                    (
                        file_name,
                        open(os.path.join(directory_path, file_name), "rb"),
                        "application/pdf",
                    ),
                )
            ]

            response = requests.request(
                "POST", url, headers=headers, data=payload, files=files
            )
            extraction = json.loads(response.text)

            company_info = {
                "company_id": c_id,
                "feature_set": extraction["master_data"],
                "pipeline_configuration": config.value,
                "pitch_deck_file_name": file_name,
                "use_rag": use_rag,
            }

            mongo_db_client.add_or_update_features_for_company(
                company_info, c.value, use_rag
            )

    mongo_db_client = MongoDBClient(MongoCollection.PitchDeck)

    directory_path = os.path.join(BASE_PATH, "pitch_deck", "pitches")

    for file_name in os.listdir(directory_path):
        if not file_name.endswith(".pdf"):
            continue

        c_id = str(uuid.uuid4())
        print(f"looking at {file_name}")

        for c in PitchPipelineConfiguration:
            call_api_for_pitch_deck(c, False)

        # call_api_for_pitch_deck(PitchPipelineConfiguration.OCRAndImages, True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run data extraction processes.")
    parser.add_argument(
        "--task",
        choices=["website", "pitch_deck"],
        required=True,
        help="Specify the extraction task to run: 'website' or 'pitch_deck'.",
    )

    args = parser.parse_args()

    if args.task == "website":
        print("##### Starting Website Extraction #####")
        run_website_extraction()
    elif args.task == "pitch_deck":
        print("##### Starting Pitch Deck Extraction #####")
        run_pitch_deck_extraction()
