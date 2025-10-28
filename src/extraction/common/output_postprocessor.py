import json
from common.utils import (
    feature_categories_mapping,
    prediction_categories_mapping,
    FeatureType,
)
import ast
import re


def convert_dict_to_json_string(data):
    def convert_to_json_serializable(obj):
        if isinstance(obj, (type(None),)):
            return None
        return obj

    json_str = json.dumps(data, default=convert_to_json_serializable)
    return json_str


def extract_entries(input_string):
    try:
        # Remove newlines and strip leading/trailing whitespaces
        cleaned_string = input_string.replace("\n", "").strip()
        cleaned_string = cleaned_string.replace("[", "").strip()
        cleaned_string = cleaned_string.replace("]", "").strip()
        cleaned_string = cleaned_string.replace('"', "").strip()
        cleaned_string = cleaned_string.replace("'", "").strip()

        # Check if the string contains a valid Python list and extract it
        if cleaned_string.startswith("```python") and cleaned_string.endswith("```"):
            # Extract the part between the markdown code block tags
            code_block = cleaned_string[9:-3].strip()
            # Safely evaluate the list
            try:
                extracted_list = ast.literal_eval(code_block)
            except (SyntaxError, ValueError):
                extracted_list = []
        else:
            # Split by semi-colon to form a list
            extracted_list = [
                item.strip() for item in cleaned_string.split(";") if item.strip()
            ]
    except:
        extracted_list = []

    return extracted_list


def clean_string(input_string):
    # Replace newline characters with an empty string
    no_newlines = input_string.replace("\n", "")
    # Strip leading and trailing whitespace
    cleaned_string = no_newlines.strip()
    return cleaned_string


def remove_descriptions_and_lower(value):
    value = [entry.split(" (Description:")[0].lower() for entry in value]
    return value


def find_fitting_option(data, value):
    if isinstance(data, int):
        # Check if the integer is in the list of integers
        if data in value:
            return data
    elif isinstance(data, str):
        # Check if the string is a substring in any of the list elements
        data = data.lower()
        for option in value:
            if data in option.lower():
                return option
    return None


def extract_numbers(cell):
    if isinstance(cell, str):
        # Find the first number in the string
        import re

        match = re.search(r"\d+", cell)
        if match:
            return int(match.group())
        else:
            return None
    if isinstance(cell, int):
        return cell
    if isinstance(cell, float):
        return cell
    else:
        return None


def load_data(data):
    original_data = data

    # First: try valid JSON
    try:
        return json.loads(data)
    except json.JSONDecodeError:
        pass

    # Second: try parsing Python literal dict
    try:
        return ast.literal_eval(data)
    except Exception:
        pass

    # Third: try cleaning artifacts and loading again
    try:
        cleaned = remove_artifacts(original_data)
        return json.loads(cleaned)
    except Exception as e:
        print("Final fallback failed:", e)
        print("Original data:")
        print(original_data)

    # If all fail, return empty dict
    return {}


def no_explanation(key):
    if isinstance(key, str) and key.endswith("_explanation"):
        return key[: -len("_explanation")]
    return key


def is_effectively_none(value):
    if value is None:
        return True
    value_str = str(value).strip().lower()
    return value_str in {"none", "null", "n/a", ""}


def clean_llm_outputs(data, mapping):
    data = load_data(data)

    for key in data:
        base_key = no_explanation(key)
        if base_key not in mapping:
            continue

        feature_type = mapping[base_key]["type"]

        if key.endswith("_explanation"):
            data[key] = clean_string(data[key])

        if feature_type == FeatureType.CATEGORICAL:
            value_options = remove_descriptions_and_lower(mapping[base_key]["value"])
            cleaned_value = find_fitting_option(
                clean_string(str(data[key])), value_options
            )
            data[key] = None if is_effectively_none(cleaned_value) else cleaned_value

        elif feature_type == FeatureType.NUMERIC:
            numeric_value = extract_numbers(data[key])
            data[key] = None if is_effectively_none(numeric_value) else numeric_value

        elif feature_type == FeatureType.TEXT:
            cleaned_value = clean_string(data[key])
            data[key] = None if is_effectively_none(cleaned_value) else cleaned_value

        elif feature_type in {
            FeatureType.LIST,
            FeatureType.CATEGORICAL_LIST,
            FeatureType.LIST_EXPLAINED,
        }:
            data[key] = extract_entries(str(data[key]))

        elif feature_type == FeatureType.NUMERIC_SCALE_EXPLAINED and not key.endswith(
            "_explanation"
        ):
            numeric_value = extract_numbers(data[key])
            cleaned_value = find_fitting_option(
                numeric_value, mapping[base_key]["value"]
            )
            data[key] = None if is_effectively_none(cleaned_value) else cleaned_value

    return convert_dict_to_json_string(data)


def remove_artifacts(data):
    # Remove Markdown wrappers and newlines
    data = data.replace("```json", "").replace("```", "").replace("\n", "")

    # Convert single quotes to double quotes carefully (for outer keys/values)
    data = data.replace("'", '"')

    # Fix unescaped quotes inside string values (e.g., Lamarr.ai"s => Lamarr.ai's)
    # Step 1: replace smart quotes or wrong double quotes
    data = (
        data.replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2019", "'")
        .replace("\u2018", "'")
    )

    # Step 2: replace broken "s with apostrophe
    data = re.sub(r'(\w)"s\b', r"\1's", data)  # replaces Lamarr.ai"s -> Lamarr.ai's

    # Step 3: ensure None is valid
    data = re.sub(r'\bNone\b(?!")', '"None"', data)

    return data
