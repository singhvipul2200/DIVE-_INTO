from serpapi import GoogleSearch
from config import SERPAPI_KEY
from .email_fetcher import fetch_email_from_website
def search_businesses(location,industry,num_leads,existing_leads=None,):
    """
    Fetch business leads from Google Maps using SerpAPI.
    Deduplication is handled by the API endpoint.
    """
    try:
        num_leads = int(num_leads)
    except (TypeError, ValueError) as exc:
        raise ValueError("num_leads must be an integer.") from exc
    if num_leads <= 0:return []
    params = {
        "engine": "google_maps",
        "q": f"{industry} in {location}",
        "hl": "en",
        "api_key": SERPAPI_KEY,
    }
    try:
        response = GoogleSearch(params).get_dict()
    except Exception as exc:
        raise RuntimeError(f"SerpAPI search failed: {exc}") from exc
    if response.get("error"):
        raise RuntimeError(str(response["error"]))
    results = response.get("local_results", [])
    new_leads = []
    for place in results:
        company_name = place.get("title", "")
        website = place.get("website", "")
        address = place.get("address", "")
        phone = place.get("phone", "")
        if not company_name or not address:continue
        email = ""
        if website:
            try:
                email = fetch_email_from_website(website) or ""
            except Exception:
                email = ""
        new_leads.append({
            "Lead Name": company_name,
            "Website": website,
            "Website Available": "Yes" if website else "No",
            "Phone": phone,
            "Source": "SerpAPI",
            "Location": address,
            "Industry": industry,
            "Email": email,
        })
        # Stop once the requested number of raw leads is collected.
        if len(new_leads) >= num_leads:
            break
    return new_leads

