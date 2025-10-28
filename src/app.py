from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    send_from_directory,
    session,
    jsonify,
)
import os
import json
import uuid
from werkzeug.utils import secure_filename
import configparser
import requests
from io import BytesIO
from .model import *

app = Flask(__name__)
config = configparser.ConfigParser()
config.read(f"config.ini")

app.secret_key = config["Flask"]["secret_key"]
app.config["UPLOAD_FOLDER"] = config["Flask"]["upload_folder"]
app.config["OUTPUT_FOLDER"] = config["Flask"]["output_folder"]

# Ensure upload and output folders exist
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
os.makedirs(app.config["OUTPUT_FOLDER"], exist_ok=True)


@app.route("/")
def login():
    return render_template("login.html")


@app.route("/home")
def home():
    feature_json_path = session.get("json_path")
    return render_template("home.html", json_path=feature_json_path, active_page="home")


@app.route("/business_models")
def business_models():
    feature_json_path = session.get("json_path")
    return render_template(
        "business_models.html",
        json_path=feature_json_path,
        active_page="business_models",
    )


@app.route("/company_details")
def company_details():
    # Fetch the json_path from the session
    feature_json_path = session.get("json_path")
    pdf_path = session.get("pdf_file_path")
    if not feature_json_path:
        # Handle the case where the json_path is not in session
        return redirect(url_for("home"))  # Or show an error message

    return render_template(
        "company_details.html",
        json_path=feature_json_path,
        pdf_path=pdf_path,
        active_page="company_details",
    )


@app.route("/similar_companies")
def similar_companies():
    # Retrieve the company JSON path from the session
    dendro_path = session.get("dendro_path")
    json_path = request.args.get("json_path") or session.get("json_path")

    if not (dendro_path or json_path):
        return redirect(url_for("home"))  # Handle missing json_path gracefully

    return render_template(
        "similar_companies.html",
        json_path=json_path,
        dendro_path=dendro_path,
        active_page="similar_companies",
    )


@app.route("/models")
def models():
    # Fetch the json_path from the session
    feature_json_path = session.get("json_path")
    if not feature_json_path:
        # Handle missing json_path gracefully
        return redirect(url_for("home"))

    # Pass the json_path to the template
    return render_template(
        "models.html", json_path=feature_json_path, active_page="models"
    )


@app.route("/predictions")
def predictions():
    # Fetch the json_path from the session
    json_path = request.args.get("json_path") or session.get("json_path")

    if not json_path:
        # Handle missing json_path gracefully
        return redirect(url_for("home"))

    # Pass the json_path to the template
    return render_template(
        "predictions.html", json_path=json_path, active_page="predictions"
    )


@app.route("/business_model_canvas")
def business_model_canvas():
    # Fetch the json_path from the session
    feature_json_path = session.get("json_path")
    if not feature_json_path:
        # Handle missing json_path gracefully
        return redirect(url_for("home"))

    # Pass the json_path to the template
    return render_template(
        "business_model_canvas.html",
        json_path=feature_json_path,
        active_page="business_model_canvas",
    )


def get_fastapi_token():
    response = requests.post(
        f"{config['API']['uri']}/token",
        data={
            "username": config["API"]["username"],
            "password": config["API"]["password"],
        },
    )
    response.raise_for_status()
    return response.json()["access_token"]


@app.route("/upload", methods=["POST"])
def upload_file():
    file = request.files.get("file")
    url = request.form.get("url")
    token = get_fastapi_token()
    headers = {"Authorization": f"Bearer {token}"}
    pdf_file_path = None
    dendro_json_path = None
    feature_json_path = None

    try:
        if file and file.filename:
            # Read file into memory once
            file_contents = file.read()

            # Send file to FastAPI
            response = requests.post(
                f"{config['API']['uri']}/pitch_deck_master_data",
                headers=headers,
                files={"file": (file.filename, BytesIO(file_contents), file.mimetype)},
                params={
                    "full_analysis": False,
                    "pipeline_configuration": "OCR And Images",
                    "use_rag": False,
                },
            )

            # Save the file locally
            random_filename = f"{uuid.uuid4().hex}{secure_filename(file.filename)}"
            pdf_file_path = os.path.join(
                config["Flask"]["upload_folder"], random_filename
            )
            with open(pdf_file_path, "wb") as f:
                f.write(file_contents)

        elif url:
            # Ensure the URL starts with https
            if not url.startswith("http://") and not url.startswith("https://"):
                url = f"https://{url}"

            # Send URL to FastAPI
            response = requests.get(
                f"{config['API']['uri']}/url_master_data",
                headers=headers,
                params={
                    "url": url,
                    "full_analysis": False,
                    "use_rag": False,
                    "pipeline_configuration": "Text And HTML",
                },
            )
        else:
            return redirect(url_for("home"))

        response.raise_for_status()
        company_data = response.json()
        # Validate expected keys before drilling
        if "master_data" not in company_data:
            raise ValueError("Missing 'master_data' in response")

        company_data = company_data["master_data"]

        # Make sure it's a dict before sending
        if not isinstance(company_data, dict):
            raise ValueError(f"'company_data' must be a dict, got {type(company_data)}")

        company_data["website"] = url if url else company_data["website"]

        # Call prediction route
        prediction_response = requests.post(
            f"{config['API']['uri']}/predict",
            headers={**headers, "Content-Type": "application/json"},
            json=company_data,
        )
        prediction_response.raise_for_status()
        prediction_data = prediction_response.json()

        if not isinstance(prediction_data, dict):
            raise ValueError(
                f"Expected dict from prediction response, got: {type(prediction_data)} with value: {prediction_data}"
            )

        # Remove unparsable fields from prediction_data (ending in_mapping or including success_score_calculated)
        prediction_data_modified = {
            k: (
                str(v) if not isinstance(v, list) else v
            )  # convert to string only if it's not a list
            for k, v in prediction_data.copy().items()
            if not (k.endswith("_mapping") or "success_score_calculated" in k)
        }

        # Call business model canvas route
        business_model_response = requests.post(
            f"{config['API']['uri']}/business_model_canvas",
            headers={**headers, "Content-Type": "application/json"},
            json={
                "feature_data": company_data,
                "prediction_data": prediction_data_modified,
            },
        )
        # TODO: Check similar company separation, remove ; separation in JS
        business_model_response.raise_for_status()
        business_model_data = business_model_response.json()
        if not isinstance(business_model_data, dict):
            raise ValueError(
                f"Expected dict from business model response, got: {type(business_model_data)} with value: {business_model_data}"
            )

        # Combine company_data and prediction_data
        combined_data = {**company_data, **prediction_data, **business_model_data}

        # Get Hype Cycle Data
        hype_cycle = combined_data.get("product_hype_cycle_category", "").lower()
        combined_data["hype_cycle"] = HYPE_CYCLE_DESCRIPTIONS.get(
            hype_cycle, "Unknown Hype Cycle"
        )

        # Get Archetype Data
        archetype = combined_data.get("archetype", None).lower()
        _, archetype_data = get_archetype_by_model_name(ARCHETYPES, archetype)
        combined_data["value_proposition"] = archetype_data["value_proposition"]
        combined_data["value_creation"] = archetype_data["value_creation"]
        combined_data["value_capture"] = archetype_data["value_capture"]

        # Create Dendrogram
        dendro_json_path = create_dendrogram(company_data=combined_data)

        # Save the extracted data as files (optional)
        feature_json_path = os.path.join(
            config["Flask"]["output_folder"], f"features_{uuid.uuid4().hex}.json"
        )

        # Save the combined data to the feature file
        with open(feature_json_path, "w") as f:
            json.dump(combined_data, f)

        # Store filenames in session
        session["dendro_path"] = dendro_json_path
        session["json_path"] = feature_json_path
        session["pdf_file_path"] = pdf_file_path

        return redirect(url_for("company_details"))

    except requests.exceptions.RequestException as e:
        print(f"Error calling FastAPI: {e}")
        return redirect(url_for("home"))


@app.route("/outputs/<path:filename>")
def output_files(filename):
    return send_from_directory(
        os.path.join("..", app.config["OUTPUT_FOLDER"]), filename
    )


@app.route("/uploads/<path:filename>")
def upload_files(filename):
    return send_from_directory(
        os.path.join("..", app.config["UPLOAD_FOLDER"]), filename
    )


@app.route("/api/dendrogram")
def api_dendrogram():
    # Get the features from the query parameter
    features = request.args.get("features", "")
    selected_features = [f for f in features.split(",") if f]

    # Get top_n from query parameter, default to 2 if not provided or invalid
    try:
        top_n = int(request.args.get("top_n", 2))
        if top_n < 1:
            top_n = 2
    except ValueError:
        top_n = 2

    # Get the company data from the session
    json_path = session.get("json_path")
    if not json_path:
        return jsonify({"error": "Missing company data"}), 400

    # Load the company data
    with open(json_path, "r") as f:
        company_data = json.load(f)

    # Create a new dendrogram with selected features and top_n
    dendro_json_path = create_dendrogram(
        company_data=company_data,
        selected_features=selected_features,
        top_n=top_n
    )

    # Load and return the dendrogram JSON directly
    with open(dendro_json_path, "r") as f:
        dendro_data = json.load(f)

    return jsonify(dendro_data)


if __name__ == "__main__":
    app.run(debug=True)
