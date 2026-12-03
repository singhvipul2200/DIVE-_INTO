from src.serpapi_service import search_businesses
def search_leads(location,industry,num_leads,existing_leads=None,):
    return search_businesses(
        location=location,
        industry=industry,
        num_leads=num_leads,
        existing_leads=existing_leads,
    )
