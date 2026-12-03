from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
from src.website_lighthouse_analyzer import lighthouse, clean_url
from src.website_network_analyzer import network_analyze
from src.lead_score import calculate_lead_score
NON_WEBSITE_DOMAINS = {
    # Social media
    "instagram.com","facebook.com","linkedin.com","youtube.com","twitter.com","x.com","tiktok.com","pinterest.com",
    # Messaging
    "wa.me","whatsapp.com","telegram.me","t.me",
    # Business directories / listing platforms
    "justdial.com","yelp.com","tripadvisor.com","zomato.com","swiggy.com","magicpin.in",
    # Marketplace / e-commerce platforms
    "amazon.in","amazon.com","flipkart.com","meesho.com",
    # Maps
    "google.com","maps.google.com","google.co.in",
}
def is_valid_website(url):
    if not url:return False
    try:
        url = str(url).strip()
        # Add scheme if missing
        if not url.startswith(("http://", "https://")):url = "https://" + url
        parsed = urlparse(url)
        domain = parsed.netloc.lower().split(":")[0]
        if domain.startswith("www."):domain = domain[4:]
        if not domain:return False
        # Reject known non-business platforms
        if domain in NON_WEBSITE_DOMAINS:return False
        # Reject subdomains of known platforms
        for blocked_domain in NON_WEBSITE_DOMAINS: 
            if domain.endswith("." + blocked_domain):return False
        # Domain should contain a valid dot
        if "." not in domain:return False
        return True
    except Exception:return False
def analyze_single_lead(index, lead):
    website = lead.get("Website")
    website = str(website).strip() if pd.notna(website) else ""
    result = {
        "Lighthouse Issues Summary": "",
        "Recommended Services": "",
        "Lead Score": None,
        "Lead Priority": None,
        "Network Total Requests": None,
        "Network Failed Requests": None,
        "Network Issue Requests": None,
        "Network Issues Summary": "",
        "Total Transferred Size": "0.00 MB",
        "Total Resource Size": "0.00 MB",
    }
    # Existing business rule: no website = Hot, score 100.
    if not website:
        result["Lighthouse Issues Summary"] = "No website available"
        result["Lead Score"] = 100
        result["Lead Priority"] = "Hot"
        result["Network Issues Summary"] = "Analysis skipped: no website"
        return index, result
    if not is_valid_website(website):
        result["Lighthouse Issues Summary"] = "Non-website link"
        result["Network Issues Summary"] = "SKIPPED"
        return index, result

    url = clean_url(website)
    # Each analyzer handles its own errors.
    def run_lighthouse():
        try:
            data = lighthouse(url)
            if not isinstance(data, dict):return None, "Invalid Lighthouse response"
            if data.get("Status") != "ANALYZED":
                return None, data.get(
                    "Error",
                    data.get("Message", data.get("Status", "Lighthouse failed"))
                )
            return data, None
        except Exception as exc:return None, str(exc)
    def run_network():
        try:
            return network_analyze(url, debug=False), None
        except Exception as exc:
            return None, str(exc)
  # Run Lighthouse and Network Analysis sequentially.
    lighthouse_data, lighthouse_error = run_lighthouse()

    network_data, network_error = run_network()

    # Process Lighthouse results and calculate score ONLY from Lighthouse.
    if lighthouse_error:
        result["Lighthouse Issues Summary"] = lighthouse_error
    else:
        lighthouse_issues = lighthouse_data.get("Issues", [])
        services = lighthouse_data.get("Services", [])
        total_parameters = lighthouse_data.get("total_parameters", 0)

        result["Lighthouse Issues Summary"] = ", ".join(
            f'{item.get("Audit", "Unknown")} ({item.get("Score", "N/A")})'
            for item in lighthouse_issues
        )
        result["Recommended Services"] = ", ".join(services)

        try:
            score_result = calculate_lead_score(lighthouse_issues,total_parameters)
            result["Lead Score"] = score_result["Lead Score"]
            result["Lead Priority"] = score_result["Lead Priority"]
        except Exception as exc:
            result["Lighthouse Issues Summary"] = (f"Score calculation failed: {exc}")

    # Preserve network results even when Lighthouse fails.
  # Preserve network results even when Lighthouse fails.
    if network_error:
        result["Network Issues Summary"] = f"Network analysis failed: {network_error}"

    elif isinstance(network_data, dict):

        total_transferred = network_data.get("total_transferred") or 0
        total_resource = network_data.get("total_resource") or 0

        result["Network Total Requests"] = network_data.get("total_requests", 0)
        result["Network Failed Requests"] = network_data.get("failed_requests", 0)
        result["Network Issue Requests"] = network_data.get("issue_requests", 0)

        result["Network Issues Summary"] = network_data.get(
            "network_issue", "No network issues"
        )

        result["Total Transferred Size"] = (
            f"{total_transferred / (1024 * 1024):.2f} MB"
        )

        result["Total Resource Size"] = (
            f"{total_resource / (1024 * 1024):.2f} MB"
        )

    else:
        result["Network Issues Summary"] = "Invalid network response: analyzer returned None"
    return index, result

def analyze_websites(leads):
    if not isinstance(leads, pd.DataFrame):leads = pd.DataFrame(leads)
    leads = leads.copy()
    if "Website" not in leads.columns:leads["Website"] = ""
    for col in ["Lead Score","Network Total Requests","Network Failed Requests","Network Issue Requests",]:
        if col not in leads.columns:leads[col] = None
    print("\nStarting website analysis...")
    if leads.empty:return leads
    max_workers = 1
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(analyze_single_lead, index, lead)
            for index, lead in leads.iterrows()
        ]
        for future in as_completed(futures):
            index, result = future.result()
            for column, value in result.items():
                leads.at[index, column] = value
    # Arrange output columns in the required order
    preferred_order = [
        "Lead Name",
        "Website",
        "Lead Score",
        "Lead Priority",
        "Lighthouse Issues Summary",
        "Recommended Services",
        "Network Total Requests",
        "Network Failed Requests",
        "Network Issue Requests",
        "Network Issues Summary",
        "Total Transferred Size",
        "Total Resource Size",
    ]
    existing = [col for col in preferred_order if col in leads.columns]
    remaining = [col for col in leads.columns if col not in existing]
    leads = leads[existing + remaining]
    print("\nAll website analysis completed.")
    return leads