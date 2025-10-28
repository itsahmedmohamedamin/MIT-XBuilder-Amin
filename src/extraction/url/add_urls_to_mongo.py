import csv
from configparser import ConfigParser
from pymongo import MongoClient
import uuid


def format_company_name(permalink):
    return " ".join(word.capitalize() for word in permalink.split("-"))


# Load config
config = ConfigParser()
config.read("config.ini")

db_name = config.get("Database", "db")
mongo_uri = config.get("Database", "uri")
csv_path = config.get("Database", "url_export_path")

# Connect to MongoDB
client = MongoClient(mongo_uri)
db = client[db_name]
web_data = db.web_data_collection

# Track stats
updated = 0
inserted = 0

# Process CSV
with open(csv_path, newline="", encoding="utf-8") as csvfile:
    reader = csv.DictReader(csvfile, delimiter=";")

    for row in reader:
        permalink = row["permalink"]
        company_url = row["company_url"]
        company_name = format_company_name(permalink)

        existing = web_data.find_one({"permalink": permalink})

        if existing:
            update_fields = {
                "company_url": company_url,
                "company_name": company_name,
            }

            if "company_id" not in existing:
                update_fields["company_id"] = str(uuid.uuid4())
            if "is_sustainable" not in existing:
                update_fields["is_sustainable"] = False
            if "stage" not in existing:
                update_fields["stage"] = "Unknown"

            web_data.update_one({"_id": existing["_id"]}, {"$set": update_fields})
            updated += 1
            print(f"Updated: {permalink}")

        else:
            web_data.insert_one(
                {
                    "permalink": permalink,
                    "company_url": company_url,
                    "company_name": company_name,
                    "company_id": str(uuid.uuid4()),
                    "is_sustainable": False,
                    "stage": "Unknown",
                }
            )
            inserted += 1
            print(f"Inserted: {permalink}")

print(f"\nSummary: {updated} updated, {inserted} inserted.")
client.close()
