import traceback
from src.website_lighthouse_analyzer import lighthouse, clean_url
from src.website_network_analyzer import network_analyze

website = input("Enter Website URL: ").strip()
url = clean_url(website)

print("\n" + "=" * 50)
print("WEBSITE ANALYSIS TEST")
print("URL:", url)
print("=" * 50)

# 1. Lighthouse Test
print("\n[1] STARTING LIGHTHOUSE ANALYSIS...")

lighthouse_data = None

try:
    lighthouse_data = lighthouse(url)

    print("\nLIGHTHOUSE RESPONSE:")
    print(lighthouse_data)

    if isinstance(lighthouse_data, dict):
        print("\nLIGHTHOUSE STATUS:", lighthouse_data.get("Status"))
        print("LIGHTHOUSE ERROR:", lighthouse_data.get("Error", "None"))
    else:
        print("Invalid Lighthouse response:", type(lighthouse_data))

except Exception:
    print("\nLIGHTHOUSE EXCEPTION:")
    traceback.print_exc()


# 2. Network Analysis Test
print("\n" + "=" * 50)
print("[2] STARTING NETWORK ANALYSIS...")
print("=" * 50)

try:
    network_data = network_analyze(url, debug=True)

    print("\nNETWORK RESPONSE:")
    print(network_data)

except Exception:
    print("\nNETWORK EXCEPTION:")
    traceback.print_exc()


# 3. Final Status
print("\n" + "=" * 50)
print("FINAL TEST SUMMARY")
print("=" * 50)

if isinstance(lighthouse_data, dict) and lighthouse_data.get("Status") == "ANALYZED":
    print("LIGHTHOUSE: SUCCESS")
else:
    print("LIGHTHOUSE: FAILED")

print("NETWORK: CHECK ABOVE OUTPUT")
print("\nTEST COMPLETED")