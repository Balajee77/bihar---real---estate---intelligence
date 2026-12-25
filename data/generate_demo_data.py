
import pandas as pd
import random

random.seed(42)

district_counts = {
    "Patna": 45,
    "Muzaffarpur": 35,
    "Gaya": 28,
    "Bhojpur": 20,
    "Nalanda": 18,
    "Buxar": 12
}

# Baaki 32 districts ko 222 properties
remaining_districts = [
    "Araria", "Arwal", "Aurangabad", "Banka", "Begusarai",
    "Bhagalpur", "Darbhanga", "East Champaran", "Jamui",
    "Jehanabad", "Kaimur", "Katihar", "Khagaria", "Kishanganj",
    "Lakhisarai", "Madhepura", "Madhubani", "Munger",
    "Nawada", "Purnia", "Rohtas", "Saharsa", "Samastipur",
    "Saran", "Sheikhpura", "Sheohar", "Sitamarhi",
    "Siwan", "Supaul", "Vaishali", "West Champaran",
    "Jamui Rural"
]

for district in remaining_districts:
    district_counts[district] = random.randint(3, 10)

# Total properties ko 380 tak maintain karna
while sum(district_counts.values()) > 380:
    d = random.choice(remaining_districts)
    if district_counts[d] > 3:
        district_counts[d] -= 1

while sum(district_counts.values()) < 380:
    d = random.choice(remaining_districts)
    district_counts[d] += 1

property_types = [
    "Residential", "Commercial",
    "Residential Plot", "Agricultural Land",
    "Industrial"
]

rows = []
property_id = 1

for district, count in district_counts.items():
    for _ in range(count):
        area = random.randint(500, 3000)
        price_per_sqft = random.randint(1200, 5000)

        rows.append({
            "property_id": property_id,
            "district_name": district,
            "location": district + " City",
            "property_type": random.choice(property_types),
            "bhk": random.choice([1, 2, 3, 4]),
            "area_sqft": area,
            "price_inr": area * price_per_sqft,
            "price_per_sqft": price_per_sqft,
            "furnishing": random.choice(
                ["Furnished", "Semi-Furnished", "Unfurnished"]
            ),
            "property_age_years": random.randint(0, 20),
            "parking": random.choice(["Yes", "No"]),
            "status": random.choice(["Available", "Sold"]),
            "data_source": "Synthetic Demo Data"
        })
        property_id += 1

df = pd.DataFrame(rows)

df.to_csv("data/properties.csv", index=False)

print("Demo data generated successfully!")
print("Total Properties:", len(df))
print(df.groupby("district_name").size().sort_values(ascending=False))
