import pandas as pd
import uuid
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from way_back_machine.extractor import extract_html_from_url
from way_back_machine.crunchbase_client import CrunchbaseClient
from common.mongo_db_client import MongoDBClient, MongoCollection

cb_client = CrunchbaseClient()
mongo_db_client = MongoDBClient(MongoCollection.WebData)

df_sustainable = cb_client.get_companies(filter_for_sustainability=True, n=2500)
df_not_sustainable = cb_client.get_companies(filter_for_sustainability=False, n=2500)

df = pd.concat([df_sustainable, df_not_sustainable], axis=0)

for idx, row in df.iterrows():
    try:
        company_url = row["company_url"]

        if mongo_db_client.check_if_exists({"company_url": company_url}):
            continue

        web_data = extract_html_from_url(company_url, True)

        if web_data is not None:
            c_id = str(uuid.uuid4())

            company_info = {
                "company_url": company_url,
                "company_id": c_id,
                "company_name": row["company_name"],
                "permalink": row["permalink"],
                "stage": row["stage"],
                "is_sustainable": row["is_sustainable"],
                "landing_page": web_data.landing_page,
                "product_text": web_data.product_text,
                "pricing_text": web_data.pricing_text,
                "team_text": web_data.team_text,
                "image_paths": web_data.image_paths,
                "raw_text": web_data.raw_text,
            }

            mongo_db_client.add(company_info)
    except:
        continue
