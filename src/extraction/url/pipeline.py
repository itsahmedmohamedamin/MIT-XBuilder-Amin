import os
import sys
import uuid

import pandas as pd
import requests
from PIL import Image

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from extractor import extract_html_from_url
from common.llm import WebsiteTextFeatureExtractor
from common.models import (
    LlmType,
    HTMLExtraction,
    FeatureSet,
    WebsitePipelineConfiguration,
)
from common.utils import proxies
from common.mongo_db_client import MongoDBClient, MongoCollection


def start_way_back_pipeline(
    url,
    llm_type: LlmType,
    full_analysis: bool = False,
    pipeline_configuration: WebsitePipelineConfiguration = WebsitePipelineConfiguration.TextAndHtml,
    use_rag: bool = False,
    use_offline_data: bool = False,
) -> FeatureSet | None:
    response = requests.get("http://httpbin.org/ip", proxies=proxies)
    print(f"Connected. Got IP {response.json()['origin']}")

    if use_offline_data:
        mongo_db_client = MongoDBClient(MongoCollection.WebData)

        e = mongo_db_client.get({"company_url": url})

        if e is not None:
            images = []
            for path in e["image_paths"]:
                images.append(Image.open(path))

            extraction = HTMLExtraction(
                e["landing_page"],
                set([]),
                0,
                url,
                e["product_text"],
                e["pricing_text"],
                e["team_text"],
                e["raw_text"],
                images,
                [],
            )

            print("Retrieved offline extraction.")
        else:
            extraction = None

    else:
        extraction = extract_html_from_url(url, full_analysis)

    if extraction is None:
        return None

    feature_extraction = start_extraction(
        extraction, url, llm_type, full_analysis, pipeline_configuration, use_rag
    )

    return feature_extraction


def start_extraction(
    extraction: HTMLExtraction,
    url: str,
    llm_type: LlmType,
    full_analysis: bool = False,
    pipeline_configuration: WebsitePipelineConfiguration = WebsitePipelineConfiguration.TextOnly,
    use_rag: bool = False,
) -> FeatureSet | None:
    text_feature_extractor = WebsiteTextFeatureExtractor(llm_type, use_rag)

    text_data = None
    image_data = None

    if pipeline_configuration == WebsitePipelineConfiguration.TextOnly:
        text_data = {
            "website_text": extraction.landing_page
            + extraction.product_text
            + extraction.pricing_text
            + extraction.team_text,
            "html": None,
        }
        image_data = None

    if pipeline_configuration == WebsitePipelineConfiguration.TextAndScreenshots:
        text_data = {
            "website_text": extraction.landing_page
            + extraction.product_text
            + extraction.pricing_text
            + extraction.team_text,
            "html": None,
        }
        image_data = extraction.screenshots

    if pipeline_configuration == WebsitePipelineConfiguration.TextAndHtml:
        text_data = {
            "website_text": extraction.landing_page
            + extraction.product_text
            + extraction.pricing_text
            + extraction.team_text,
            "html": extraction.raw_text,
        }
        image_data = None

    website_feature_set = text_feature_extractor.analyze(
        text_data, image_data, full_analysis=full_analysis
    )

    print(str(llm_type.name) + "Extraction for " + url + " completed.")

    return website_feature_set
