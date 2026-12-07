import pandas as pd
import requests
import re

# 1. Load your CSV file (matching your exact filename in the Project panel)
df = pd.read_csv("raw_hackney.xlsx.csv")

# 2. Clean extra spaces and trailing commas across text columns
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].astype(str).str.strip().str.replace(r"\s+", " ", regex=True).str.rstrip(",")
    df[col] = df[col].replace("nan", "")

# 3. Fill blank Premises Names using the street address
def make_display_name(row):
    if row["Premises Name"]:
        return row["Premises Name"]
    return f"{row['Premises Address 1']} {row['Premises Address 2']}".strip()

df["Display Name"] = df.apply(make_display_name, axis=1)

# 4. Standardize UK Postcodes (e.g., 'N1  3HU' -> 'N1 3HU')
def clean_postcode(pc):
    pc = re.sub(r"\s+", "", pc.upper())
    if len(pc) >= 5:
        return f"{pc[:-3]} {pc[-3:]}"
    return pc

df["Clean Postcode"] = df["Postcode"].apply(clean_postcode)

# 5. Tag Application Types
def categorize_app(details):
    text = details.lower()
    if "review" in text:
        return "Licence Review"
    elif "variation" in text:
        return "Variation (Hours/Terms)"
    elif "new" in text or "premises licence" in text:
        return "New Licence"
    return "Other"

df["Application Category"] = df["Details of Application"].apply(categorize_app)

# 6. Fetch Latitude & Longitude via Postcodes.io
unique_postcodes = [pc for pc in df["Clean Postcode"].unique() if pc]
coords = {}

for i in range(0, len(unique_postcodes), 100):
    batch = unique_postcodes[i:i+100]
    response = requests.post("https://api.postcodes.io/postcodes", json={"postcodes": batch}).json()
    for item in response.get("result", []):
        if item["result"]:
            coords[item["query"]] = (item["result"]["latitude"], item["result"]["longitude"])

df["Latitude"] = df["Clean Postcode"].map(lambda pc: coords.get(pc, (None, None))[0])
df["Longitude"] = df["Clean Postcode"].map(lambda pc: coords.get(pc, (None, None))[1])

# 7. Save cleaned dataset
df.to_csv("clean_hackney.csv", index=False)
print(f"Done! Cleaned {len(df)} venues and saved to clean_hackney.csv.")