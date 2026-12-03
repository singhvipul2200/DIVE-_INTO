import json
import os
import tempfile
import subprocess
import shutil
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
TIMEOUT = 90
required_issue = ["is-on-https","viewport","speed-index","errors-in-console","image-aspect-ratio","image-size-responsive","font-display","network-server-latency","lcp-lazy-loaded","html-has-lang","image-alt","input-button-name","input-image-alt","link-in-text-block","meta-refresh","td-has-header","offscreen-images","render-blocking-resources","unminified-css","unminified-javascript","unused-css-rules","unused-javascript","modern-image-formats","uses-optimized-images","uses-text-compression","uses-responsive-images","dom-size","meta-description","link-text","crawlable-anchors","hreflang","canonical","cache-insight","lcp-discovery-insight","first-contentful-paint","largest-contentful-paint","first-meaningful-paint","server-response-time"]
issue_to_service = {     # Issue -> Service mapping
    "is-on-https": "Security",
    "viewport": "Responsive Design",
    "speed-index": "Website Performance",
    "errors-in-console": "Website Performance",
    "image-aspect-ratio": "Image Optimization",
    "image-size-responsive": "Image Optimization",
    "font-display": "Website Performance",
    "network-server-latency": "Website Performance",
    "lcp-lazy-loaded": "Website Performance",
    "html-has-lang": "Accessibility",
    "image-alt": "Accessibility",
    "input-button-name": "Accessibility",
    "input-image-alt": "Accessibility",
    "link-in-text-block": "Accessibility",
    "meta-refresh": "SEO",
    "td-has-header": "Accessibility",
    "offscreen-images": "Image Optimization",
    "render-blocking-resources": "Website Performance",
    "unminified-css": "Website Performance",
    "unminified-javascript": "Website Performance",
    "unused-css-rules": "Website Performance",
    "unused-javascript": "Website Performance",
    "modern-image-formats": "Image Optimization",
    "uses-optimized-images": "Image Optimization",
    "uses-text-compression": "Website Performance",
    "uses-responsive-images": "Image Optimization",
    "dom-size": "Website Performance",
    "meta-description": "SEO",
    "link-text": "Accessibility",
    "crawlable-anchors": "SEO",
    "hreflang": "SEO",
    "canonical": "SEO",
    "cache-insight": "Website Performance",
    "lcp-discovery-insight":"Website Performance",
    "first-contentful-paint":"Website Performance",
    "largest-contentful-paint":"Website Performance",
    "first-meaningful-paint":"Website Performance",
    "server-response-time":"Website Performance",
}
def clean_url(url):
    if not url.startswith(("http://", "https://")):url = "https://" + url
    parts = urlsplit(url)
    query_params = parse_qsl(parts.query, keep_blank_values=True)
    # Tracking parameters remove
    tracking_params = {"utm_source","utm_medium","utm_campaign","utm_term","utm_content",}
    query_params = [(key, value) 
                    for key, value in query_params 
                        if key.lower() not in tracking_params]
    
    return urlunsplit((parts.scheme,parts.netloc,parts.path,urlencode(query_params),parts.fragment))
def lighthouse(url):
    Issues = []
    Services = []
    with tempfile.NamedTemporaryFile(suffix=".json",delete=False) as temp_file:report_path = temp_file.name
    try:
        if not url.startswith(("http://", "https://")): url = "https://" + url  # Add HTTPS if protocol is missing
        audit_list = ",".join(required_issue)
        lighthouse_cmd = shutil.which("lighthouse")
        print("Lighthouse Path:", lighthouse_cmd)
        if not lighthouse_cmd:
            print("Lighthouse command not found") 
            return {"Status": "LIGHTHOUSE_NOT_FOUND","Issues": [],"Services": [], "total_parameters": len(required_issue)}
        command = [lighthouse_cmd,url,"--only-audits",audit_list,"--output=json",f"--output-path={report_path}","--chrome-flags=--headless --no-sandbox --disable-gpu"]

        print(f"Running Lighthouse....")
        # Run Lighthouse
        result = subprocess.run(command,capture_output=True,text=True,timeout=TIMEOUT)
        print("======================================")
        print("LIGHTHOUSE RETURN CODE:", result.returncode)
        print("LIGHTHOUSE STDOUT:", result.stdout[-2000:])
        print("LIGHTHOUSE STDERR:", result.stderr[-4000:])
        # Read Lighthouse JSON
        if not os.path.exists(report_path):
            print("Lighthouse report was not generated.")
            return {"Status": "LIGHTHOUSE_FAILED","Issues": [],"Services": [], "total_parameters": len(required_issue)}
        try:
            with open(report_path, "r", encoding="utf-8") as file:content = file.read()
            #print("JSON Report Path:", report_path)
            #print("Report size:", len(content))
            # Empty report
            if not content.strip():
                print("Lighthouse generated an empty report.")
                return {"Status": "LIGHTHOUSE_EMPTY_REPORT","Issues": [],"Services": [], "total_parameters": len(required_issue)}
            # Convert JSON safely
            lighthouse_data = json.loads(content)
        except json.JSONDecodeError as e:
            print("Invalid Lighthouse JSON:", e)
            print("Report content:", repr(content[:500]))
            return {"Status": "LIGHTHOUSE_INVALID_JSON","Issues": [],"Services": [], "total_parameters": len(required_issue)}
        # Check runtime error
        runtime_error = lighthouse_data.get("runtimeError")
        if runtime_error:
            error_code = runtime_error.get("code")
            error_message = runtime_error.get("message")
            print("LIGHTHOUSE RUNTIME ERROR:", runtime_error)
            if "403" in str(error_message): # Specifically handle 403
                return {"Status": "Error: 403 - Website access denied to Lighthouse","Issues": [],"Services": [], "total_parameters": len(required_issue)}
            return {"Status": f"Error--> {error_code}","Issues": [],"Services": [], "total_parameters": len(required_issue)}
        # Check predefined audits only
        audits = lighthouse_data.get("audits", {})
        for audit_id in required_issue:
            audit = audits.get(audit_id)
            if not audit:continue
            score = audit.get("score")
            if score is None:continue
            # Score < 0.9 = Issue
            if score < 0.9:
                Issues.append({"Audit":audit_id,"Score":score})
                # Issue -> Service
                service = issue_to_service.get(audit_id)
                if service and service not in Services:Services.append(service)
        return {"Status": "ANALYZED","Issues": Issues,"Services": Services, "total_parameters": len(required_issue)}
    except subprocess.TimeoutExpired:
        print(f"Lighthouse timed out after "f"{TIMEOUT} seconds: {url}")
        return {"Status": "LIGHTHOUSE_TIMEOUT","Issues": [],"Services": [], "total_parameters": len(required_issue)}
    except Exception as e:
        print(f"Lighthouse error: {e}")
        return {"Status": "ERROR","Issues": Issues,"Services": Services, "total_parameters": len(required_issue)}
    finally: # Delete temporary JSON
       if os.path.exists(report_path):os.remove(report_path)