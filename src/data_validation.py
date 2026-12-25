
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

district_file = BASE_DIR / "data" / "districts.csv"
property_file = BASE_DIR / "data" / "properties_cleaned.csv"

districts = pd.read_csv(district_file)
properties = pd.read_csv(property_file)

print("\n===== BIHAR REAL ESTATE DATA VALIDATION =====")

# 1. Missing values
print("\n1. MISSING VALUES")
print(properties.isnull().sum())

# 2. Duplicate records
print("\n2. DUPLICATE RECORDS")
print("Duplicates:", properties.duplicated().sum())

# 3. District validation
official_districts = set(
    districts["district_name"].str.strip().str.lower()
)

property_districts = set(
    properties["district_name"].str.strip().str.lower()
)

invalid_districts = property_districts - official_districts
missing_districts = official_districts - property_districts

print("\n3. DISTRICT VALIDATION")
print("Invalid Districts:", invalid_districts)
print("Districts Without Property Records:", missing_districts)

# 4. Numeric validation
numeric_columns = [
    "area_sqft",
    "price_inr",
    "price_per_sqft",
    "property_age_years"
]

print("\n4. INVALID NUMERIC VALUES")

for column in numeric_columns:
    properties[column] = pd.to_numeric(
        properties[column], errors="coerce"
    )

    print(
        column,
        "Invalid:",
        properties[column].isna().sum(),
        "Zero or Negative:",
        (properties[column] <= 0).sum()
    )

# 5. Price per square feet validation
expected_price = (
    properties["price_inr"] / properties["area_sqft"]
)

difference = (
    properties["price_per_sqft"] - expected_price
).abs()

print("\n5. PRICE PER SQFT VALIDATION")
print(
    "Records with mismatch:",
    (difference > 1).sum()
)

# 6. Property type validation
print("\n6. PROPERTY TYPE DISTRIBUTION")
print(properties["property_type"].value_counts())

# 7. Final summary
print("\n===== VALIDATION COMPLETED =====")
