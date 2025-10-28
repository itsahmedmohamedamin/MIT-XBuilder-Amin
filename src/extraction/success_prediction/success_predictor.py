import pandas as pd
from pandas import json_normalize
from sklearn.preprocessing import OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

from common.mongo_db_client import MongoDBClient, MongoCollection
from common.models import FeaturePrefix
from common.paths import BASE_PATH
from common.output_postprocessor import feature_categories_mapping


class Predictor:
    def __init__(
        self, prefix: FeaturePrefix, model_class=LogisticRegression, model_params={}
    ):
        self.prefix = prefix

        self.categorical_columns = [
            "product_hype_cycle_category",
            "product_category",
            "sales_model",
            "industry",
            "business_model",
            "revenue_model",
            "has_already_customers",
            "has_free_tier",
            "cb_industry",
            "cb_company_type",
        ]
        self.numerical_columns = [
            "innovativeness",
            "scalability",
            "competition_intensity",
            "employee_count",
            "number_of_founders",
        ]

        self.feature_columns = self.categorical_columns + self.numerical_columns
        self.feature_columns_prefix = [
            f"{prefix.value}{x}" for x in self.feature_columns
        ]
        self.target = "venture_still_in_business"

        self.db = MongoDBClient(MongoCollection.Training)
        self.model = model_class(**model_params)

        self._prepare_predictor()

    def _prepare_data(self):
        data = self.db.get_all()

        # Flattening nested objects, if any
        flat_data = json_normalize(data)

        # Convert the flattened dictionary to a DataFrame
        df = pd.DataFrame(flat_data)
        final_df = pd.read_csv(f"{BASE_PATH}/dataset/final.csv")
        df_fin = pd.merge(df, final_df, on="id", how="inner")

        # build target
        df_fin[self.target] = 1
        df_fin.loc[df_fin["new_url"] == "not available", self.target] = 0

        df_gemini = df_fin[
            df_fin["llm_type"] == "Gemini15" | df_fin["llm_type"] == "Gemini25"
        ]

        df_ml = df_gemini[self.feature_columns_prefix + [self.target]]

        # Initialize LabelEncoder
        self.encoder_dict = {}

        df_ml, self.encoder = self._one_hot_encode(df_ml)

        # Balance Data (we know this is not best practice, but better than unbalanced)
        df_not_successful_ventures = df_ml[df_ml[self.target] == 0]
        df_ml = pd.concat([df_ml, df_not_successful_ventures], ignore_index=True)
        df_ml = pd.concat([df_ml, df_not_successful_ventures], ignore_index=True)

        self.df_ml = pd.concat([df_ml, df_not_successful_ventures], ignore_index=True)

    def _one_hot_encode(self, df, encoder=None):
        non_numeric_cols = df.select_dtypes(exclude=["number"]).columns
        df[non_numeric_cols] = df[non_numeric_cols].astype(str)

        gt_columns = []

        # prepare columns
        columns_to_encode = [
            self.prefix.value + str(x) for x in self.categorical_columns
        ]

        if encoder is None:
            # Get possible categories for each column
            for column in columns_to_encode:
                column_full = feature_categories_mapping[column.split(".", 1)[1]][
                    "value"
                ]
                column_full = [x.split(" (D")[0].lower() for x in column_full]
                column_full.append("nan")

                gt_columns.append(column_full)

            # One Hot Encode Categorical Columns
            encoder = OneHotEncoder(categories=gt_columns, handle_unknown="ignore")

            # Fit and transform the data
            encoder_dict = encoder.fit_transform(df[columns_to_encode])
        else:
            df.loc[:, columns_to_encode] = df.loc[:, columns_to_encode].fillna("nan")
            encoder_dict = encoder.transform(df[columns_to_encode])

        encoded_df = pd.DataFrame(
            encoder_dict.toarray(), columns=encoder.get_feature_names_out()
        )

        # Append the encoded data to the original df
        df.drop(columns_to_encode, axis=1, inplace=True)
        df = pd.concat([df.reset_index(), encoded_df.reset_index()], axis=1).drop(
            ["index"], axis=1
        )

        return df, encoder

    def _train_logistic_regr_predictor(self):
        X = self.df_ml.loc[:, self.df_ml.columns != self.target]
        y = self.df_ml[self.target]

        # Handle missing data (if any)
        X = X.fillna(-1)  # Example: Fill missing values with the mean of each column

        # Split the data into training and testing sets
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Train the logistic regression model
        self.clf = self.model.fit(X_train, y_train)

        # Make predictions on the test set
        y_pred = self.clf.predict(X_test)

        # Calculate and print metrics
        self.accuracy = accuracy_score(y_test, y_pred)
        self.precision = precision_score(y_test, y_pred)
        self.recall = recall_score(y_test, y_pred)
        self.f1 = f1_score(y_test, y_pred)
        self.conf_matrix = confusion_matrix(y_test, y_pred)

        print(f"Accuracy: {self.accuracy}")
        print(f"Recall: {self.recall}")
        print(f"F1 Score: {self.f1}")

        # Get the logistic regression weights (coefficients)
        weights = self.clf.coef_[
            0
        ]  # clf.coef_ returns a 2D array, so we take the first row

        # Combine weights with feature names
        feature_importance = pd.DataFrame({"Feature": X.columns, "Weight": weights})

        # Sort features by absolute value of weights (importance)
        feature_importance["Absolute Weight"] = feature_importance["Weight"].abs()
        self.feature_importance = feature_importance

    def _prepare_predictor(self):
        self._prepare_data()
        self._train_logistic_regr_predictor()

    def predict(self, output_obj):
        df = pd.DataFrame([output_obj])

        # Rename Columns
        df.columns = [f"{self.prefix.value}{x}" for x in df.columns]

        # Select the columns for prediction
        df = df[self.feature_columns_prefix]

        df, _ = self._one_hot_encode(df, encoder=self.encoder)
        probabilities = self.clf.predict_proba(df.fillna(-1))

        # To get the probability for the positive class (class 1)
        positive_class_prob = probabilities[:, 1]
        print(positive_class_prob)

        most_positive_features = self._get_top_features(positive=True)
        most_negative_features = self._get_top_features(positive=False)

        return positive_class_prob, most_positive_features, most_negative_features

    def _get_top_features(self, positive=True):
        return_list = []

        if positive:
            asc = False
        else:
            asc = True

        for idx, x in (
            self.feature_importance.sort_values(by="Weight", ascending=asc)
            .iloc[:5]
            .iterrows()
        ):
            if any(feature in x["Feature"] for feature in self.numerical_columns):
                return_list.append(
                    (x["Feature"].split(".")[1], None, round(x["Weight"], 2))
                )
            else:
                return_list.append(
                    (
                        " ".join(x["Feature"].split(".")[1].split("_")[:-1]),
                        "".join(x["Feature"].split(".")[1].split("_")[-1:]),
                        round(x["Weight"], 2),
                    )
                )

        return return_list
