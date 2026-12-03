import time
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
network_parameters = ["url","status","resource_type","method","duration","ttfb","transferred_size","resource_size","total_requests","failed_requests","total_transferred_size","total_resource_size","from_cache","content_encoding","protocol","initiator","is_third_party","timing_breakdown"]
DURATION_WARNING,DURATION_CRITICAL=1000,2000
TTFB_WARNING,TTFB_CRITICAL=500,1000
LARGE_RESOURCE_SIZE,TOTAL_SIZE,HIGH_REQUEST_COUNT=500*1024,6*1024*1024,150
def get_header(headers,name):
    name=name.lower()
    return next((v for k,v in headers.items() if k.lower()==name),None)
def get_resource_size(headers):
    try:
        value=get_header(headers,"content-length")
        return int(value) if value else None
    except (TypeError,ValueError): return None
def is_third_party(url,main_domain):
    try:
        host=(urlparse(url).hostname or "").lower()
        return bool(host and host!=main_domain and not host.endswith("."+main_domain))
    except Exception: return False
def get_initiator(data):
    if not data:return None
    frames=(data.get("stack") or {}).get("callFrames") or []
    return {"type":data.get("type"),"url":data.get("url") or (frames[0].get("url") if frames else None)}
def get_timing(t):
    def diff(a,b):
        x,y=t.get(a,-1),t.get(b,-1)
        return round(y-x,2) if x>=0 and y>=x else None
    return {"dns":diff("dnsStart","dnsEnd"),"connection":diff("connectStart","connectEnd"),"ssl":diff("sslStart","sslEnd"),"request_sent":diff("sendStart","sendEnd"),"waiting":diff("sendEnd","receiveHeadersStart"),"download":diff("receiveHeadersEnd","responseEnd")}
def find_issues(r):
    issues=[];status,duration,ttfb=r.get("status"),r.get("duration"),r.get("ttfb")
    if status is not None and 400 <= status < 500:issues.append(f"Client error ({status})")
    elif status is not None and 500 <= status < 600:issues.append(f"Server error ({status})")
    if duration is not None:
        if duration>DURATION_CRITICAL: issues.append(f"Very slow request ({round(duration)} ms)")
        elif duration>DURATION_WARNING: issues.append(f"Slow request ({round(duration)} ms)")
    if ttfb is not None:
        if ttfb>TTFB_CRITICAL: issues.append(f"Slow TTFB ({round(ttfb)} ms)")
        elif ttfb>TTFB_WARNING: issues.append(f"High TTFB ({round(ttfb)} ms)")
    for field in ("transferred_size","resource_size"):
        if r.get(field) is not None and r[field]>LARGE_RESOURCE_SIZE:
            issues.append(f"Large {field.replace('_',' ')} ({round(r[field]/1024,2)} KB)")
    if r.get("resource_type") in {"document","script","stylesheet","fetch","xhr"} and r.get("transferred_size",0)>100*1024 and not r.get("content_encoding"):
        issues.append("Large resource is not compressed")
    tb=r.get("timing_breakdown") or {}
    for key in ("dns","connection","ssl"):
        if tb.get(key) is not None and tb[key]>500: issues.append(f"High {key} time ({tb[key]} ms)")
    return issues

def network_analyze(url,debug=True):
    main_domain=(urlparse(url).hostname or "").lower()
    if not main_domain: raise ValueError("Invalid URL")
    requests,current={},{};counter=0
    print(f"Running Network....")
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True);page=browser.new_page();cdp=page.context.new_cdp_session(page);cdp.send("Network.enable")
        def on_request(e):
            nonlocal counter
            rid=e.get("requestId");q=e.get("request",{});counter+=1;key=f"{rid}_{counter}"
            requests[key]={"url":q.get("url"),"status":None,"resource_type":e.get("type"),"method":q.get("method"),"duration":None,"ttfb":None,"transferred_size":0,"resource_size":None,"from_cache":False,"content_encoding":None,"protocol":None,"initiator":get_initiator(e.get("initiator")),"is_third_party":is_third_party(q.get("url",""),main_domain),"timing_breakdown":{},"_start":e.get("timestamp"),"_failed":False}
            current[rid]=key
        def on_response(e):
            r=requests.get(current.get(e.get("requestId")))
            if not r:return
            response=e.get("response",{});headers=response.get("headers",{})
            try:r["status"]=int(response["status"])
            except (KeyError,TypeError,ValueError):r["status"]=None
            r.update(resource_size=get_resource_size(headers),from_cache=bool(response.get("fromDiskCache") or response.get("fromPrefetchCache") or response.get("fromServiceWorker")),content_encoding=get_header(headers,"content-encoding"),protocol=response.get("protocol"))
            t=response.get("timing") or {};rh=t.get("receiveHeadersStart",-1);r["ttfb"]=round(rh,2) if rh>=0 else None;r["timing_breakdown"]=get_timing(t)
        def on_finished(e):
            r=requests.get(current.get(e.get("requestId")))
            if not r:return
            if e.get("timestamp") is not None and r["_start"] is not None:r["duration"]=round((e["timestamp"]-r["_start"])*1000,2)
            if e.get("encodedDataLength") is not None:r["transferred_size"]=int(e["encodedDataLength"])
        def on_failed(e):
            r=requests.get(current.get(e.get("requestId")))
            if r:r["_failed"]=True
        cdp.on("Network.requestWillBeSent",on_request);cdp.on("Network.responseReceived",on_response);cdp.on("Network.loadingFinished",on_finished);cdp.on("Network.loadingFailed",on_failed)
        try:page.goto(url,wait_until="domcontentloaded",timeout=60000)
        except Exception as e:
            if debug:print("Page loading warning:",e)
        time.sleep(3);browser.close()

    all_requests=[]
    for raw in requests.values():
        r={k:v for k,v in raw.items() if not k.startswith("_")};r["issues"]=find_issues(r)
        all_requests.append(r)
    total_requests=len(all_requests)
    failed_requests=sum(1 for r in requests.values() if r["_failed"])
    total_transferred=sum(r.get("transferred_size") or 0 for r in all_requests)
    known_sizes=[r["resource_size"] for r in all_requests if r.get("resource_size") is not None]
    total_resource=sum(known_sizes) if known_sizes else None

    # Return ONLY requests that actually have request-level issues.
    issue_requests=[r for r in all_requests if r["issues"]]

    counts={}
    for r in issue_requests:
        for issue in r["issues"]:
            key=("status" if issue.startswith(("404","Client error","Server error")) else
                 "duration" if "request (" in issue.lower() or "slow request" in issue.lower() else
                 "ttfb" if "ttfb" in issue.lower() else
                 "size" if "large" in issue.lower() else
                 "timing" if any(x in issue.lower() for x in ("dns","connection","ssl")) else "other")
            counts[key]=counts.get(key,0)+1

    major=[]
    if counts.get("status"):major.append(f"{counts['status']} status issues")
    if failed_requests:major.append(f"{failed_requests} failed requests")
    if counts.get("duration"):major.append(f"{counts['duration']} slow requests")
    if counts.get("ttfb"):major.append(f"{counts['ttfb']} high TTFB requests")
    if counts.get("size"):major.append(f"{counts['size']} large resource requests")
    if counts.get("timing"):major.append(f"{counts['timing']} timing issues")
    if total_requests>HIGH_REQUEST_COUNT:major.append(f"high request count ({total_requests} > {HIGH_REQUEST_COUNT})")
    if total_transferred>TOTAL_SIZE:major.append(f"high total transferred size ({total_transferred/1024/1024:.2f} MB)")
    if total_resource is not None and total_resource>TOTAL_SIZE:major.append(f"high total resource size ({total_resource/1024/1024:.2f} MB)")

    summary={"total_requests":total_requests,"failed_requests":failed_requests,"issue_requests":len(issue_requests),"network_issue":"; ".join(major) if major else "No network issues","problematic_requests":issue_requests, "total_transferred":total_transferred,"total_resource": total_resource}

    if debug:
        print(f"Total Requests : {total_requests}");print(f"Failed Requests : {failed_requests}");print(f"Issue Requests : {len(issue_requests)}")
        print(f"Network Issues Summary: {summary['network_issue']}")
        print(f"Total Transferred Size : {total_transferred/1024/1024:.2f} MB")
        print(f"Total Resource Size : {total_resource/1024/1024:.2f} MB" if total_resource is not None else "Total Resource Size : N/A")
        if issue_requests:
            print("\nPROBLEMATIC REQUESTS")
            for i,r in enumerate(issue_requests,1):
                print(f"\n{i}. {r['url']}")
                print(f"   Status: {r['status']} | Duration: {r['duration']} ms | TTFB: {r['ttfb']} ms")
                print(f"   Transferred: {r['transferred_size']} bytes | Resource: {r['resource_size']} bytes")
                print(f"   Issues: {', '.join(r['issues'])}")
        else: print("\nNo problematic requests found.")
        print("="*20)
    return summary
