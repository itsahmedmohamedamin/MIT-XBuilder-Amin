import configparser
import json
from enum import Enum

from pymongo.mongo_client import MongoClient

from common.paths import BASE_PATH
from common.models import LlmType

config = configparser.ConfigParser()
config.read(f"{BASE_PATH}/config.ini")


class MongoCollection(Enum):
    Website = config["Database"]["website"]
    WebsiteGPT = config["Database"]["website_gpt"]
    PitchDeck = config["Database"]["pitch_deck"]
    WebData = config["Database"]["web_data"]
    HumanEvaluation = config["Database"]["human_evaluation"]


class MongoDBClient:
    def __init__(self, collection: MongoCollection):
        user = config["Database"]["user"]
        password = config["Database"]["password"]
        uri = config["Database"]["uri"].format(user, password)

        self.client = MongoClient(uri)
        self.db = self.client[config["Database"]["db"]]
        self.collection = self.db[collection.value]

        try:
            self.client.admin.command("ping")
        except Exception as e:
            raise "Could not connect to MongoDB."

    def check_if_exists(self, filter):
        result = self.collection.find_one(filter)

        if result is not None:
            return True

        return False

    def add_or_update_features_for_company(
        self, company_info: dict, pipeline_configuration: str, use_rag
    ):
        query_filter = {
            "company_id": company_info["company_id"],
            "pipeline_configuration": pipeline_configuration,
            "use_rag": use_rag,
        }

        result = self.collection.update_one(
            query_filter, {"$set": company_info}, upsert=True
        )

        return result

    def add(self, data):
        self.collection.insert_one(data)

    def get_all(self):
        documents = self.collection.find({})

        return [x for x in documents]

    def get(self, filter):
        return self.collection.find_one(filter)

    def get_company_by_id(self, id: str):
        query_filter = {"company_id": id}

        return self.collection.find_one(query_filter)

    def get_company_by_pipeline_configuration(self, pipeline_configuration: str):
        query_filter = {
            "pipeline_configuration": pipeline_configuration,
            "use_rag": True,
        }

        documents = self.collection.find(query_filter)

        return [x for x in documents]

    @staticmethod
    def to_dict(obj):
        return json.loads(json.dumps(obj, default=lambda o: o.__dict__))
