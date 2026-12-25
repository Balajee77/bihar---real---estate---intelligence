
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error


def train_price_model(data):

    df = data.copy()

    df = df.dropna(
        subset=[
            "district_name",
            "property_type",
            "area_sqft",
            "price"
        ]
    )

    df = df[
        (df["area_sqft"] > 0) &
        (df["price"] > 0)
    ]

    features = [
        "district_name",
        "property_type",
        "area_sqft",
        "bedrooms"
    ]

    df["bedrooms"] = pd.to_numeric(
        df["bedrooms"], errors="coerce"
    ).fillna(0)

    X = df[features]
    y = df["price"]

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "district_type",
                OneHotEncoder(handle_unknown="ignore"),
                ["district_name", "property_type"]
            )
        ],
        remainder="passthrough"
    )

    model = Pipeline([
        ("preprocessor", preprocessor),
        ("regressor", RandomForestRegressor(
            n_estimators=100,
            random_state=42
        ))
    ])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)

    return model, mae
