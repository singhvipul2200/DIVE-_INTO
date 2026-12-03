import re
import pandas as pd
STATE_ABBREVIATIONS = {
    "mp": "madhya pradesh",
    "mh": "maharashtra",
    "up": "uttar pradesh",
    "rj": "rajasthan",
    "gj": "gujarat",
    "dl": "delhi",
    "hr": "haryana",
    "pb": "punjab",
    "ka": "karnataka",
    "tn": "tamil nadu",
    "ap": "andhra pradesh",
    "br": "bihar",
    "cg": "chhattisgarh",
    "jh": "jharkhand",
    "kl": "kerala",
    "od": "odisha",
    "ts": "telangana",
    "uk": "uttarakhand",
    "wb": "west bengal",
}

INDIA_STATES = set(STATE_ABBREVIATIONS.values()) | {
    "andhra pradesh", "arunachal pradesh", "assam",
    "bihar", "chhattisgarh", "goa", "gujarat",
    "haryana", "himachal pradesh", "jharkhand",
    "karnataka", "kerala", "madhya pradesh",
    "maharashtra", "manipur", "meghalaya", "mizoram",
    "nagaland", "odisha", "punjab", "rajasthan",
    "sikkim", "tamil nadu", "telangana", "tripura",
    "uttar pradesh", "uttarakhand", "west bengal",
    "delhi", "chandigarh", "puducherry", "ladakh",
    "jammu and kashmir",
}
def normalize(value):
    if value is None or pd.isna(value):return ""
    value = str(value).casefold().strip()
    return " ".join(value.split())
def normalize_location(value):
    value = normalize(value)
    if not value:return ""
    # Standardize comma-separated address parts.
    parts = [p.strip() for p in value.split(",") if p.strip()]
    cleaned = []
    for part in parts:
        part = re.sub(r"\b(india|bharat)\b", "", part).strip()
        part = re.sub(r"\s+", " ", part)
        if not part:continue
        part = STATE_ABBREVIATIONS.get(part, part)
        if part in INDIA_STATES:continue
        cleaned.append(part)
    # Remove common PIN codes at the end of address parts.
    cleaned = [
        re.sub(r"\b\d{6}\b", "", part).strip()
        for part in cleaned
    ]
    cleaned = [part for part in cleaned if part]
    return " ".join(cleaned)

def get_identifiers(row):
    name = (
        row.get("Lead Name")
        or row.get("company_name")
        or row.get("companyName")
        or row.get("name")
        or ""
    )

    location = (
        row.get("Location")
        or row.get("location")
        or row.get("address")
        or ""
    )

    return {
        "name": normalize(name),
        "location": normalize_location(location),
    }

    name = (
        row.get("Lead Name")
        or row.get("company_name")
        or row.get("name")
        or ""
    )
    location = (
        row.get("Location")
        or row.get("address")
        or ""
    )
    return {
        "name": normalize(name),
        "location": normalize_location(location),
    }
def is_duplicate(current, previous):
    return (
        bool(current["name"])
        and bool(current["location"])
        and current["name"] == previous["name"]
        and current["location"] == previous["location"]
    )
def remove_duplicates(leads, existing_leads=None):
    if isinstance(leads, pd.DataFrame):new_df = leads.copy()
    elif isinstance(leads, dict):new_df = pd.DataFrame([leads])
    else:new_df = pd.DataFrame(leads or [])
    if isinstance(existing_leads, pd.DataFrame):existing_df = existing_leads.copy()
    elif isinstance(existing_leads, dict):existing_df = pd.DataFrame([existing_leads])
    else:existing_df = pd.DataFrame(existing_leads or [])
    if new_df.empty:return new_df, new_df.copy(), 0, 0
    for field in ["Lead Name", "Location"]:
        if field not in new_df.columns:
            new_df[field] = ""
    seen = set()
    for _, row in existing_df.iterrows():
        item = get_identifiers(row)
        if item["name"] and item["location"]:
            seen.add((item["name"], item["location"]))
    unique_rows = []
    duplicate_rows = []
    for _, row in new_df.iterrows():
        item = get_identifiers(row)
        key = (item["name"], item["location"])
        if item["name"] and item["location"] and key in seen:
            duplicate_rows.append(row)
        else:
            unique_rows.append(row)
            if item["name"] and item["location"]:seen.add(key)
    unique_df = pd.DataFrame(unique_rows, columns=new_df.columns)
    duplicates_df = pd.DataFrame(duplicate_rows, columns=new_df.columns)
    return unique_df, duplicates_df, len(duplicates_df), len(unique_df)
