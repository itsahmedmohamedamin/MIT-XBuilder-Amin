# XBuilder Startup Extraction

This repo includes code to scrape startup websites, read pitch decks and retrieve information about startups from these sources. The extraction is done via MLLMs.

## Setup

### Config
Please rename `your_config.ini` into `config.ini` and fill in your passwords and keys.

### Pip
We provide working code in Python 3.11.7.
```
pip install -r requirements.txt
```
In order to run the extractions, you need to run FastAPI, MongoDB and Neo4J.

### FastAPI
The FastAPI can be hosted locally.
```
python main.py
```

### MongoDB
After installing MongoDB, please run:
```
sudo systemctl start mongod
```

### Neo4J
Neo4J is a graph database needed for the RAG approach. This also requires an OpenAI ChatGPT API key in `config.ini`.
You can host a Neo4J database locally via docker.

```
sudo docker run --name neo4j -p7474:7474 -p7687:7687 -d -e NEO4J_AUTH=neo4j/your_password neo4j:5
```

### OCR
In order to run the pitch deck extraction, `tesseract` needs to be installed on the system.
```
sudo apt update
sudo apt install tesseract-ocr
```

### LLM API Keys
In order to use LLMs, please specify an LLM API key for you model of choice in the config.ini.

### Run the code
You can either run the `website` or `pitch_deck` task by specifying the `--task` command line argument:

```
python run.py --task <your_choice>
```

## Data
Pitch decks should be located in `./pitch_deck/pitches` as .pdf files and will be automatically found by the system.

URLs to be processed can be added to the MongoDB via the MongoDB shell with the following commands:
```
mongosh
use your_database_name
db.web_data_collection.insertOne({
    company_url: "https://example.com",
    company_id: "12345",
    company_name: "Example Inc.",
    permalink: "example-inc",
    stage: "Seed",
    is_sustainable: true
})
```

## Credits
The original work for this repository has been done in 2024 by Matthias Schneider and Leo Schuhmann.
It has been taken over in 2025 by Leonard Dreeßen and Cedric Lorenz.
This project is part of the joint HPI-MIT program 'Designing for Sustainability' and the 'AI Startup Design for the Antropocene' project, supervised by Prof. Svafa Gronfeldt, Frank Pawlitschek (PhD), Michael Mansfeld and Norhan Bayomi (PhD).