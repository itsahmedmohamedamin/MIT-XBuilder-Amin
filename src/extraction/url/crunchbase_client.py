import configparser
import requests
import pandas as pd
from tqdm import tqdm

from common.paths import BASE_PATH

revenue_codes = {
    None: "None",
    "r_00000000": "Less than $1M",
    "r_00001000": "$1 M to $10M",
    "r_00010000": "$10M to $50M",
    "r_00050000": "$50M to $100M",
    "r_00100000": "$100M to $500M",
    "r_00500000": "$500M to $1B",
    "r_01000000": "$1B to $10B",
    "r_10000000": "$10B +",
}

num_employee_codes = {
    None: "None",
    "c_00001_00010": "1-10",
    "c_00011_00050": "11-50",
    "c_00051_00100": "51-100",
    "c_00101_00250": "101-250",
    "c_00251_00500": "251-500",
    "c_00501_01000": "501-1000",
    "c_01001_05000": "1001-5000",
    "c_05001_10000": "5001-10000",
    "c_10001_max": "10001+",
}


# Funding stages
# early_stage_venture - Early Stage Venture
# ipo - IPO
# late_stage_venture - Late Stage Venture
# m_and_a - M&A
# private_equity - Private Equity
# seed - Seed


class CrunchbaseClient:
    def __init__(self):
        config = configparser.ConfigParser()
        config.read(f"{BASE_PATH}/config.ini")

        self.api_key = config["Crunchbase"]["api_key"]

        self.base_url = "https://api.crunchbase.com/api/v4"
        self.headers = {
            "accept": "application/json",
            "X-cb-user-key": f"{self.api_key}",
            "Content-Type": "application/json",
        }

    def get_companies(
        self, filter_for_sustainability: bool | None = None, n: int = 100
    ) -> pd.DataFrame:
        print("Fetching companies from Crunchbase...")

        url = f"{self.base_url}/searches/organizations"

        sustainability_filter = {
            "type": "predicate",
            "field_id": "categories",
            "operator_id": "includes",
            "values": ["e391c491-c09d-a04e-b5b6-57aa8b8d0fc6"],
        }

        payload = {
            "field_ids": [
                "identifier",
                "categories",
                "location_identifiers",
                "short_description",
                "rank_org",
            ],
            "order": [{"field_id": "rank_org", "sort": "asc"}],
            "query": [
                {
                    "type": "predicate",
                    "field_id": "revenue_range",
                    "operator_id": "includes",
                    "values": ["r_00000000", "r_00001000", "r_00010000"],
                }
            ],
            "limit": n,
        }

        if filter_for_sustainability:
            sustainability_filter["operator_id"] = "includes"
            payload["query"].append(sustainability_filter)

        if (not filter_for_sustainability) and (filter_for_sustainability is not None):
            sustainability_filter["operator_id"] = "not_includes"
            payload["query"].append(sustainability_filter)

        response = requests.post(url, headers=self.headers, json=payload)

        if response.status_code == 200:
            data = []
            entities = response.json()["entities"]

            # Initialize tqdm progress bar, total is n (the input limit)
            for elem in tqdm(entities, total=n, desc="Processing companies"):
                cb_info = self.get_full_company_info_by_permalink(
                    elem["properties"]["identifier"]["permalink"]
                )

                url = (
                    cb_info.get("cards", {})
                    .get("fields", {})
                    .get("website", {})
                    .get("value", None)
                )
                operating_status = (
                    cb_info.get("cards", {})
                    .get("fields", {})
                    .get("operating_status", None)
                )
                funding_stage = (
                    cb_info.get("cards", {})
                    .get("fields", {})
                    .get("funding_stage", None)
                )

                company_info = {
                    "company_url": url,
                    "company_id": elem["uuid"],
                    "company_name": elem["properties"]["identifier"]["value"],
                    "permalink": elem["properties"]["identifier"]["permalink"],
                    "operating_status": operating_status,
                    "stage": funding_stage,
                    "is_sustainable": filter_for_sustainability,
                }

                data.append(company_info)

            print("Done fetching companies from Crunchbase.")

            return pd.DataFrame(data)
        else:
            response.raise_for_status()

    def get_company_info_by_uuid(self, uuid: str):
        url = f"{self.base_url}/entities/organizations/{uuid}?card_ids=fields"

        response = requests.get(url, headers=self.headers)

        response.raise_for_status()

        try:
            try:
                url = response.json()["cards"]["fields"]["website"]["value"]
            except:
                url = None

            try:
                operating_status = response.json()["cards"]["fields"][
                    "operating_status"
                ]
            except:
                operating_status = None

            try:
                investor_stage = ";".join(
                    response.json()["cards"]["fields"]["investor_stage"]
                )
            except:
                investor_stage = None

            return url, operating_status, investor_stage
        except:
            reason = "Could not derive URL from crunchbase company details."
            print("%s" % reason)

            return None

    def get_full_company_info_by_permalink(self, permalink: str):
        url = f"{self.base_url}/entities/organizations/{permalink}?card_ids=fields"

        response = requests.get(url, headers=self.headers)

        response.raise_for_status()

        return response.json()

    def get_uuid_by_company_url(self, company_url: str):
        url = f"{self.base_url}/searches/organizations"

        body = {
            "field_ids": ["identifier", "website_url"],
            "query": [
                {
                    "type": "predicate",
                    "field_id": "website_url",
                    "operator_id": "domain_eq",
                    "values": [f"{company_url}"],
                }
            ],
        }

        # Making the POST request
        response = requests.post(url, headers=self.headers, json=body)

        try:
            return response.json()["entities"][0]["uuid"]
        except:
            reason = (
                f"Could not derive UUID from crunchbase using this url {company_url}."
            )
            print("%s" % reason)

            return None

    def get_company_description_by_uuid(self, uuid: str) -> str:
        url = f"{self.base_url}/entities/organizations/{uuid}?card_ids=fields"

        response = requests.get(url, headers=self.headers)

        response.raise_for_status()

        try:
            return response.json()
        except:
            raise "Could not derive URL from company details."

    def get_uuid_by_permalink(self, permalink):
        url = f"{self.base_url}/entities/organizations/{permalink}?user_key={self.api_key}"

        response = requests.get(url)

        if response.status_code == 200:
            uuid = response.json()["properties"]["identifier"]["uuid"]
            print(uuid)

            return uuid
        else:
            print(response.status_code)
            return None
