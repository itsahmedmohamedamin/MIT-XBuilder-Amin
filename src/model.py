import random
import json

# from transformers import pipeline
import pandas as pd
from dotenv import load_dotenv

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from rapidfuzz import process, fuzz

load_dotenv()

EMPLOYEE_RANGE_LABELS = {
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

ARCHETYPES = {
    0: {
        "model_name": "Maximize material and energy efficiency",
        "description": "Reducing waste, emissions and pollution by doing more with fewer resources.",
        "value_proposition": "Offering products/services with less material and energy usage",
        "value_creation": "Redesigning processes and products to minimize waste and resource usage",
        "value_capture": "Cost savings from efficiency improvements, potentially shared with customers",
        "business_models": [
            {"type": "Lean manufacturing", "company": "Toyota"},
            {"type": "Factor 4", "company": "Interface Inc."},
            {"type": "Natural Capitalism", "company": "Patagonia"},
        ],
    },
    1: {
        "model_name": "Create value from waste",
        "description": "Eliminating the concept of waste by turning waste streams into useful and valuable inputs for other processes, closing material loops.",
        "value_proposition": "Eliminating waste by turning waste streams into valuable inputs",
        "value_creation": "Developing new uses for waste, and establishing waste collection and processing systems",
        "value_capture": "Revenue from selling waste-derived products, and savings on waste disposal costs",
        "business_models": [
            {"type": "Industrial Symbiosis", "company": "Kalundborg Symbiosis"},
            {"type": "Cradle-to-Cradle", "company": "Herman Miller"},
            {"type": "Closed Loop", "company": "TerraCycle"},
        ],
    },
    2: {
        "model_name": "Substitute with renewables and natural processes",
        "description": "Reducing environmental impacts by replacing finite, non-renewable resources with renewable, bio-based, or biodegradable resources. It also involves using natural processes to replace industrial processes.",
        "value_proposition": "Providing eco-friendly products/services based on renewable and natural resources",
        "value_creation": "Developing and implementing renewable and natural technologies and processes",
        "value_capture": "Premium pricing for green products, and long-term savings from avoiding finite resources",
        "business_models": [
            {"type": "Substitution with renewable resources", "company": "Tesla"},
            {"type": "Local renewable energy solutions", "company": "SolarCity"},
            {
                "type": "Environmentally benign materials and production processes",
                "company": "Seventh Generation",
            },
        ],
    },
    3: {
        "model_name": "Deliver functionality rather than ownership",
        "description": "Providing services that satisfy users' needs without them having to own physical products.",
        "value_proposition": "Offering product access and functionality without the burden of ownership",
        "value_creation": "Developing product-service systems and maintaining ownership of products",
        "value_capture": "Recurring revenue from leasing or service contracts, and savings from product re-use",
        "business_models": [
            {"type": "Product Service Systems", "company": "Zipcar"},
            {"type": "Service Sharing Models", "company": "Airbnb"},
        ],
    },
    4: {
        "model_name": "Adopt a stewardship role",
        "description": "Take a proactive approach to engaging with all stakeholders to ensure their long-term health and well-being.",
        "value_proposition": "Providing products/services that actively improve stakeholder well-being",
        "value_creation": "Proactively engaging with stakeholders and investing in social and environmental initiatives",
        "value_capture": "Premium pricing, increased customer loyalty, and potentially additional revenue streams (an example can be carbon credits)",
        "business_models": [
            {"type": "Upstream Stewardship", "company": "Unilever"},
            {"type": "Downstream Stewardship", "company": "Apple"},
        ],
    },
    5: {
        "model_name": "Encourage Efficiency",
        "description": "Solutions that actively seek to reduce consumption and production.",
        "value_proposition": "Offering solutions that actively reduce consumption",
        "value_creation": "Designing long-lasting products and developing product-life extension services",
        "value_capture": "Revenue from product-life extension services, and savings from reduced production volumes",
        "business_models": [
            {
                "type": "Energy Service Companies (ESCOs)",
                "company": "Schneider Electric",
            },
            {"type": "Product durability and longevity", "company": "Levi's"},
            {"type": "Marketplaces for second-hand goods", "company": "eBay"},
            {"type": "Frugal business models", "company": "Tata Nano"},
        ],
    },
    6: {
        "model_name": "Re-purpose the business for society/environment",
        "description": "Prioritizing delivery of social and environmental benefits rather than economic profit maximization, by integrating closely with local communities and stakeholder groups.",
        "value_proposition": "Prioritizing delivery of societal and environmental benefits over profit",
        "value_creation": "Developing products/services that directly address societal and environmental needs",
        "value_capture": "Diverse funding from commercial activity, grants, donations, and subsidies",
        "business_models": [
            {"type": "Social Enterprises", "company": "TOMS"},
            {"type": "Non-profit Organizations", "company": "Goodwill"},
            {"type": "Hybrid Business Model", "company": "Warby Parker"},
        ],
    },
    7: {
        "model_name": "Develop scale-up solutions",
        "description": "Prioritizing delivery of social and environmental benefits rather than economic profit maximization, through close integration between the firm and local communities and other stakeholder groups.",
        "value_proposition": "Delivering sustainable solutions at large scale for maximum benefit",
        "value_creation": "Leveraging partnerships, platforms, and innovative technologies to enable scalability",
        "value_capture": "Depends on the specific solution, but could include licensing, membership fees, or traditional sales boosted by scale economies.",
        "business_models": [
            {"type": "Franchising", "company": "McDonald's"},
            {"type": "Licensing", "company": "Disney"},
            {"type": "Peer-to-peer", "company": "Uber"},
            {"type": "Crowdsourcing", "company": "Kickstarter"},
            {"type": "Open Innovation", "company": "Procter & Gamble (P&G)"},
        ],
    },
}


class Dendrogram:
    def __init__(self, similar_companies_path, company_data, selected_features=None, top_n=2):
        self.dataframe = pd.read_csv(similar_companies_path)
        company_name, company_d = self.create_company_name_d(company_data)
        d = self.find_most_similar_for_each_property(company_d, top_n, selected_features)
        self.content = {
            "name": company_name,
            "children": [
                {"name": d_prop, "children": d[d_prop]}
                for d_prop in d.keys()
                if len(d[d_prop]) > 0
            ],
            "similar_companies": company_data.get("similar_companies", []),
        }

    @staticmethod
    def is_textual(series: pd.Series) -> bool:
        if series.dtype == object:
            sample = series.dropna().astype(str).head(10)
            avg_len = sample.map(len).mean()
            space_ratio = sample.map(lambda x: x.count(" ") / (len(x) + 1e-5)).mean()
            return avg_len > 20 or space_ratio > 0.05
        return False
    
    @staticmethod
    def _dendro_feature_label(key):
        # Custom label mapping for dendrogram features
        if key == "num_employees_enum":
            return "num employees"
        return key.replace("_", " ")
    
    @staticmethod
    def _format_feature_value(prop, value):
        if prop == "num_employees_enum":
            return EMPLOYEE_RANGE_LABELS.get(value, value)
        return value

    def find_most_similar_for_each_property(
    self, input_json: dict, top_n: int = 2, selected_features=None
) -> dict:
        result = {}

        # Define strictness levels
        exact_match_fields = {"sales_model", "funding_stage", "num_employees_enum"}
        high_threshold_fields = {"short_description", "revenue_model", "industry_type"}

        for prop, value in input_json.items():
            # Only process selected features if provided
            if selected_features and prop not in selected_features:
                continue
            if prop not in self.dataframe.columns or value is None:
                continue

            column_data = self.dataframe[prop].dropna()
            value_str = str(value)

            if prop in exact_match_fields:
                exact_matches = column_data[column_data.astype(str) == value_str]
                closest_indices = exact_matches.index[:top_n]

            elif pd.api.types.is_numeric_dtype(column_data):
                try:
                    value_num = float(value)
                    column_data = column_data.astype(float)
                    similarity = (column_data - value_num).abs()
                    closest_indices = similarity.nsmallest(top_n).index
                except ValueError:
                    continue

            elif self.is_textual(column_data):
                tfidf = TfidfVectorizer()
                texts = column_data.astype(str).tolist() + [value_str]
                tfidf_matrix = tfidf.fit_transform(texts)
                cosine_sim = cosine_similarity(
                    tfidf_matrix[-1:], tfidf_matrix[:-1]
                ).flatten()
                cosine_series = pd.Series(cosine_sim, index=column_data.index)

                if prop in high_threshold_fields:
                    above_thresh = cosine_series[cosine_series > 0.75]
                    if len(above_thresh) < top_n:
                        below_thresh = cosine_series[cosine_series <= 0.75]
                        combined = pd.concat([above_thresh, below_thresh]).nlargest(top_n)
                        closest_indices = combined.index
                    else:
                        closest_indices = above_thresh.nlargest(top_n).index
                else:
                    closest_indices = cosine_series.nlargest(top_n).index

            else:
                choices = column_data.astype(str).tolist()
                if prop in high_threshold_fields:
                    matches = process.extract(
                        value_str, choices, scorer=fuzz.token_sort_ratio, limit=top_n * 2
                    )
                    filtered = [m for m in matches if m[1] >= 90]
                    if len(filtered) < top_n:
                        filtered += [m for m in matches if m not in filtered][:top_n - len(filtered)]
                    matches = filtered[:top_n]
                else:
                    matches = process.extract(
                        value_str, choices, scorer=fuzz.token_sort_ratio, limit=top_n
                    )

                matched_values = [match[0] for match in matches]
                closest_indices = column_data[
                    column_data.astype(str).isin(matched_values)
                ].index

            most_similar_rows = self.dataframe.loc[closest_indices].to_dict(
                orient="records"
            )
            result[prop] = [
                    {
                        "name": row.get("name", ""),
                        "short_description": row.get("short_description", ""),
                        "feature_value": self._format_feature_value(prop, row.get(prop, "")),
                        "website": row.get("website", "")
                    }
                    for row in most_similar_rows
                ][:top_n]

        return {self._dendro_feature_label(i): result[i] for i in result.keys()}

    def convert_to_name(self, d, prop):
        # return f"{d['name']} ({str(d[prop]).replace('_c', '').replace('_', '-') if pd.notnull(d[prop]) else ''})"
        return d['name']
    
    def find_range_label_in_employees(self, number):
        # Define the ranges as tuples with the corresponding labels
        if number is None:
            return None
        ranges = [
            ("c_00001_00010", 1, 10),
            ("c_00011_00050", 11, 50),
            ("c_00051_00100", 51, 100),
            ("c_00101_00250", 101, 250),
            ("c_00251_00500", 251, 500),
            ("c_00501_01000", 501, 1000),
            ("c_01001_05000", 1001, 5000),
            ("c_05001_10000", 5001, 10000),
            (
                "c_10001_max",
                10001,
                float("inf"),
            ),  # Use infinity for the upper bound of the last range
        ]

        # Check each range to see where the number falls
        for label, start, end in ranges:
            if start <= number <= end:
                return label
        return None  # Return None if the number doesn't fit any range

    def create_company_name_d(self, company_data):
        return company_data.get("name", "Unknown Company"), {
            "short_description": company_data.get("short_summary", ""),
            "funding_stage": company_data.get(
                "funding_stage", ""
            ),  # 'seed', 'late_stage_venture', 'early_stage_venture', 'private_equity'
            "num_founders": company_data.get("number_of_founders", 0),
            "num_employees_enum": self.find_range_label_in_employees(
                company_data.get("employee_count", None)
            ),  # c_minNum_maxNum
            "revenue_model": company_data.get("revenue_model", ""),
            "sales_model": company_data.get("sales_model", ""),
            "product_hypecycle_category": company_data.get(
                "product_hypecycle_category", ""
            ),
            "industry_type": company_data.get("industry_type", ""),
            "industry_image": company_data.get("industry_image", ""),
            "industry_description": company_data.get("industry_description", ""),
            #'product_features': master_data.get('product_features', []),
            "problem": company_data.get("problem", ""),
        }


HYPE_CYCLE_DESCRIPTIONS = {
    "innovation trigger": {
        "type_cycle": "innovation trigger",
        "description": "A potential technology breakthrough kicks things off. Early proof-of-concept stories and media interest trigger significant publicity. Often no usable products exist, and commercial viability is unproven.",
        "graph_image": "static/images/1_innovation-trigger.png",
        "type_image": "static/images/triger.png",
    },
    "peak of inflated expectations": {
        "type_cycle": "peak of inflated expectations",
        "description": "Early publicity produces a number of success stories — often accompanied by scores of failures. Some companies take action; many do not.",
        "graph_image": "static/images/2_Peak-Of-Inflated-Expectation.png",
        "type_image": "static/images/triger.png",
    },
    "trough of disillusionment": {
        "type_cycle": "trough of disillusionment",
        "description": "Interest wanes as experiments and implementations fail to deliver. Producers of the technology shake out or fail. Investments continue only if the surviving providers improve their products to the satisfaction of early adopters.",
        "graph_image": "static/images/3_Trough-Of-Disillusionment.png",
        "type_image": "static/images/triger.png",
    },
    "slope of enlightenment": {
        "type_cycle": "slope of enlightenment",
        "description": "More instances of how the technology can benefit the enterprise start to crystallize and become more widely understood. Second- and third-generation products appear from technology providers. More enterprises fund pilots; conservative companies remain cautious.",
        "graph_image": "static/images/4_Slope-Of-Enlightenment.png",
        "type_image": "static/images/triger.png",
    },
    "plateau of productivity": {
        "type_cycle": "plateau of productivity",
        "description": "Mainstream adoption starts to take off. Criteria for assessing provider viability are more clearly defined. The technology's broad market applicability and relevance are clearly paying off.",
        "graph_image": "static/images/5_Plateau-Of-Productivity.png",
        "type_image": "static/images/triger.png",
    },
}
ST_GALLEN_TO_AHMED = {
    "24 - Layer Player": "LayerPlayer",
    "38 - Performance-based-Contracting": "PerformanceBasedContracting",
    "31 - No frills": "NoFraills",
    "34 - Orchestrator": "Orchestrator",
    "51 - Trash to cash": "TrashToCash",
    "42 - Reverse Engineering": "ReverseEngineering",
    "28 - Long Tail": "LongTail",
    "9 - Crowdsourcing": "CrowdSourcing",
    "47 - Solution Provider": "SolutionProvider",
    "54 - User Designed": "UserDesigned",
    "48 - Subscription": "Subscription",
    "26 - License": "License",
    "29 - Make More of it": "MakeMoreOfIt",
    "35 - Pay per Use": "PayPerUse",
    "40 - Rent instead of Buy": "RentInsteadOfBuy",
    "16. Fractional Ownership": "FractionalOwnership",
    "2 - Affliation": "Affiliation",
    "22 - Brand Ingrident": "IngredientBranding",
    "32 - Open Business Model": "OpenBusinessModel",
    "18. Freemium": "Freemium",
    "50. Target The Poor": "TargetThePoor",
    "10. Customer Loyality": "CustomerLoyalty",
    "18 - Freemium": "Freemium",
    "35. Pay per Use": "PayPerUse",
    "36. Pay what you want": "PayWhatYouWant",
    "50 - Target the Poor": "TargetThePoor",
    "38. Subscription": "PerformanceBasedContracting",
    "39 - Razor and Blade": "RazorAndBlade",
    "8 - Crowdfunding": "Crowdfunding",
    "33- Open Source": "OpenSource",
    "54. User Designed": "UserDesigned",
    "34 – Orchestrator": "Orchestrator",
    "37 - Peer to Peer": "PeerToPeer",
    "8 - Crowdsourcing": "Crowdfunding",
    "19. From Push-to-Pull": "FromPushToPull",
    "13. E-Commerce": "Ecommerce",
    "28. Long Tail": "LongTail",
}
ST_GALLEN = {
    "1": {
        "st_gallen": [
            "24 - Layer Player",
            "38 - Performance-based-Contracting",
            "31 - No frills",
            "34 - Orchestrator",
            "51 - Trash to cash",
        ]
    },
    "2": {
        "st_gallen": [
            "51 - Trash to cash",
            "42 - Reverse Engineering",
            "28 - Long Tail",
            "9 - Crowdsourcing",
        ]
    },
    "3": {
        "st_gallen": [
            "24 - Layer Player",
            "47 - Solution Provider",
            "54 - User Designed",
        ]
    },
    "4": {
        "st_gallen": [
            "48 - Subscription",
            "26 - License",
            "29 - Make More of it",
            "35 - Pay per Use",
            "40 - Rent instead of Buy",
            "16. Fractional Ownership",
        ]
    },
    "5": {
        "st_gallen": [
            "2 - Affliation",
            "22 - Brand Ingrident",
            "32 - Open Business Model",
            "18. Freemium",
            "50. Target The Poor",
            "10. Customer Loyality",
        ]
    },
    "6": {
        "st_gallen": [
            "18 - Freemium",
            "35. Pay per Use",
            "36. Pay what you want",
            "50 - Target the Poor",
            "38. Subscription",
            "39 - Razor and Blade",
        ]
    },
    "7": {
        "st_gallen": [
            "8 - Crowdfunding",
            "50 - Target the Poor",
            "33- Open Source",
            "54 - User Designed",
        ]
    },
    "8": {
        "st_gallen": [
            "34 – Orchestrator",
            "33- Open Source",
            "32 - Open Business Model",
            "37 - Peer to Peer",
            "8 - Crowdsourcing",
            "19. From Push-to-Pull",
            "13. E-Commerce",
            "28. Long Tail",
        ]
    },
}
INDUSTRY_TYPES = {
    "1": {
        "industry_type": "Efficiency",
        "industry_image": "images/1-Effiency.png",
        "industry_description": "Reducing waste, emissions and pollution by doing more with fewer resources.",
    },
    "2": {
        "industry_type": "Waste Value",
        "industry_image": "images/2-Waste Value.png",
        "industry_description": "Eliminating the concept of waste by turning waste streams into useful and valuable inputs for other processes, closing material loops.",
    },
    "3": {
        "industry_type": "Substitution",
        "industry_image": "images/3-Substitution.png",
        "industry_description": "Reducing environmental impacts by replacing finite, non-renewable resources with renewable, bio-based, or biodegradable resources. It also involves using natural processes to replace industrial processes.",
    },
    "4": {
        "industry_type": "Functionality",
        "industry_image": "images/4-Functionality.png",
        "industry_description": "Providing services that satisfy users' needs without them having to own physical products.",
    },
    "5": {
        "industry_type": "Stewardship",
        "industry_image": "images/5-Stewardship.png",
        "industry_description": "Take a proactive approach to engaging with all stakeholders to ensure their long-term health and well-being.",
    },
    "6": {
        "industry_type": "Sufficiency",
        "industry_image": "images/6-Sufficiency.png",
        "industry_description": "Solutions that actively seek to reduce consumption and production.",
    },
    "7": {
        "industry_type": "Repurpose",
        "industry_image": "images/7-Repurpose.png",
        "industry_description": "Prioritizing delivery of social and environmental benefits rather than economic profit maximization, by integrating closely with local communities and stakeholder groups.",
    },
    "8": {
        "industry_type": "Scalability",
        "industry_image": "images/8-Scalability.png",
        "industry_description": "Prioritizing delivery of social and environmental benefits rather than economic profit maximization, through close integration between the firm and local communities and other stakeholder groups.",
    },
}


def get_archetype_by_model_name(business_archetypes, name):
    for key, data in business_archetypes.items():
        if data["model_name"].strip().lower() == name.strip().lower():
            return key, data
    return None, None


def create_dendrogram(company_data, selected_features=None, top_n=2):
    if not isinstance(company_data, dict):
        raise TypeError(
            f"'results' must be a dict, got {type(company_data)}: {company_data}"
        )

    dendro = Dendrogram("sustainable_companies.csv", company_data, selected_features, top_n)

    dendro_path = f"outputs/dendro_{int(random.random() * 100000)}.json"

    with open(dendro_path, "w") as f:
        json.dump(dendro.content, f, indent=4)

    return dendro_path
