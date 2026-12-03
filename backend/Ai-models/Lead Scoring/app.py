from src.input_handler import get_user_input
from src.website_analyzer import analyze_websites
import pandas as pd
def main():
    print('LEAD Analysis and Scoring System')
    print('_______________\n')
    lead_name, website_url=get_user_input()
    leads_df = pd.DataFrame([{"Lead Name": lead_name,"Website": website_url}])
    print("\nAnalyzing Websites.Please Wait!\n")
    result = analyze_websites(leads_df)
    if result.empty:
        print("No analysis results found.") 
        return
    row = result.iloc[0]
    print("\n"+"="*40)
    print('       SEARCH COMPLETED')
    print("\n"+"="*40)
    print(f"\nLead Name       : {row.get('Lead Name', 'N/A')}")
    print(f"Website         : {row.get('Website', 'N/A')}")
    print(f"Lead Score      : {row.get('Lead Score', 'N/A')}")
    print(f"Priority        : {row.get('Priority', 'N/A')}")
    print(f"\nLighthouse Issue Summary: {row.get('Lighthouse Issues Summary', 'N/A')}")
    print(f"\nRecommended Services: {row.get('Recommended Services', 'N/A')}")
    print(f"\nNetwork Issue Summary: {row.get('Network Issues Summary', 'N/A')}")
    print("\n"+"="*40)
if __name__=='__main__':
    main()
