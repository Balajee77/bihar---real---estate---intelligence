
import pandas as pd
from pathlib import Path

# Project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# File paths
INPUT_FILE = BASE_DIR / "data" / "properties.csv"
OUTPUT_FILE = BASE_DIR / "data" / "properties_cleaned.csv"

# Load original data
df = pd.read_csv(INPUT_FILE)

print("Original Records:", len(df))

# 1. Remove extra spaces from text columns
text_columns = df.select_dtypes(include="object").columns

for column in text_columns:
    df[column] = df[column].str.strip()

# 2. Correct district name
df["district_name"] = df["district_name"].replace({
    "Jamui Rural": "Jamui"
})

# 3. Convert numeric columns
numeric_columns = [
    "bhk",
    "area_sqft",
    "price_inr",
    "price_per_sqft",
    "property_age_years"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column], errors="coerce"
    )

# 4. Check duplicate property IDs
duplicate_ids = df["property_id"].duplicated().sum()

# 5. Check invalid values
invalid_records = df[
    (df["area_sqft"] <= 0) |
    (df["price_inr"] <= 0) |
    (df["price_per_sqft"] <= 0) |
    (df["property_age_years"] < 0)
]

# 6. Save cleaned data separately
df.to_csv(OUTPUT_FILE, index=False)

# 7. Final report
print("\n===== DATA CLEANING REPORT =====")
print("Cleaned Records:", len(df))
print("Duplicate Property IDs:", duplicate_ids)
print("Invalid Numeric Records:", len(invalid_records))
print("Jamui Properties:", (df["district_name"] == "Jamui").sum())
print("Jamui Rural Remaining:", (df["district_name"] == "Jamui Rural").sum())
print("Output File:", OUTPUT_FILE)

print("\nData Cleaning Completed!")
