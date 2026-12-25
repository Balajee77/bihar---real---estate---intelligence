
import pandas as pd
import pymysql
from pathlib import Path
from getpass import getpass

BASE_DIR = Path(__file__).resolve().parents[1]

DISTRICT_FILE = BASE_DIR / "data" / "districts.csv"
PROPERTY_FILE = BASE_DIR / "data" / "properties_cleaned.csv"

password = getpass("Enter MySQL root password: ")

connection = None

try:
    connection = pymysql.connect(
        host="localhost",
        user="root",
        password=password,
        database="bihar_real_estate",
        port=3306
    )

    print("MySQL Connected Successfully!")

    cursor = connection.cursor()

    # 1. Insert Districts
    districts_df = pd.read_csv(DISTRICT_FILE)

    district_query = """
    INSERT INTO districts (district_id, district_name, state)
    VALUES (%s, %s, %s)
    ON DUPLICATE KEY UPDATE
    district_name = VALUES(district_name),
    state = VALUES(state)
    """

    district_records = list(
        districts_df[["district_id", "district_name", "state"]]
        .itertuples(index=False, name=None)
    )

    cursor.executemany(district_query, district_records)
    connection.commit()

    print("Districts inserted/updated:", len(district_records))

    # 2. Read Cleaned Properties
    properties_df = pd.read_csv(PROPERTY_FILE)

    # 3. Get District IDs from MySQL
    cursor.execute("SELECT district_id, district_name FROM districts")
    district_map = {
        name.strip().lower(): district_id
        for district_id, name in cursor.fetchall()
    }

    # 4. Prepare Property Records
    property_records = []

    for _, row in properties_df.iterrows():
        district_name = str(row["district_name"]).strip().lower()
        district_id = district_map.get(district_name)

        if district_id is None:
            print("District not found:", row["district_name"])
            continue

        bedrooms = row["bhk"]
        if pd.isna(bedrooms):
            bedrooms = None
        else:
            bedrooms = int(bedrooms)

        price = round(float(row["price_inr"]), 2)
        area = int(row["area_sqft"])

        property_records.append((
            district_id,
            row["property_type"],
            price,
            area,
            bedrooms,
            row["location"]
        ))

    # 5. Insert Properties
    property_query = """
    INSERT INTO properties
    (district_id, property_type, price, area_sqft, bedrooms, location)
    VALUES (%s, %s, %s, %s, %s, %s)
    """

    cursor.executemany(property_query, property_records)
    connection.commit()

    print("Properties inserted:", len(property_records))
    print("Database integration completed successfully!")

except Exception as e:
    if connection:
        connection.rollback()
    print("Error:", e)

finally:
    if connection:
        connection.close()
        print("Database connection closed.")

