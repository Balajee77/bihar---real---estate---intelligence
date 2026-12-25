
import pandas as pd
from pathlib import Path

# Data folder create/check
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

# Bihar ke all 38 districts
districts = [
    "Araria", "Arwal", "Aurangabad", "Banka",
    "Begusarai", "Bhagalpur", "Bhojpur", "Buxar",
    "Darbhanga", "East Champaran", "Gaya", "Gopalganj",
    "Jamui", "Jehanabad", "Kaimur", "Katihar",
    "Khagaria", "Kishanganj", "Lakhisarai", "Madhepura",
    "Madhubani", "Munger", "Muzaffarpur", "Nalanda",
    "Nawada", "Patna", "Purnia", "Rohtas",
    "Saharsa", "Samastipur", "Saran", "Sheikhpura",
    "Sheohar", "Sitamarhi", "Siwan", "Supaul",
    "Vaishali", "West Champaran"
]

# Create DataFrame
df = pd.DataFrame({
    "district_id": range(1, 39),
    "district_name": districts,
    "state": "Bihar",
    "data_status": "Pending"
})

# Export CSV
df.to_csv(DATA_DIR / "districts.csv", index=False)

print("Bihar District Dataset Created!")
print("Total Districts:", len(df))
print(df)
