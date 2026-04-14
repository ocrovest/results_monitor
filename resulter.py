import requests
from bs4 import BeautifulSoup

def fetch_results(LAST_MODIFIED=None, ITEMS_COUNT=0):
    URL = "https://results.cbse.nic.in/"
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Referer": "https://google.com"
    }
    
    if LAST_MODIFIED:
        HEADERS["If-Modified-Since"] = LAST_MODIFIED

    try:
        # Added a timeout to prevent the bot from hanging if the site is slow
        res = requests.get(URL, headers=HEADERS, timeout=15)
        
        if res.status_code == 304:
            return {"changed": False, "items": ITEMS_COUNT, "last_mod": LAST_MODIFIED}

        if res.status_code == 200:
            new_last_mod = res.headers.get("Last-Modified")
            soup = BeautifulSoup(res.text, "html.parser")

            # Using your specific class string
            results = soup.find("div", class_="gen-list yes-bg padding-20 border-radius-medium default-list medium-font")
            if not results:
                return {"e": "Container not found"}
                
            ul = results.find("ul")
            if not ul: 
                return {"e": "UL not found inside container"}

            lists = ul.find_all("li")
            current_len = len(lists)
            
            # Check if count increased
            has_changed = (current_len > ITEMS_COUNT) if ITEMS_COUNT > 0 else False

            return {
                "changed": has_changed, 
                "items": current_len, 
                "last_mod": new_last_mod,
                "status": "success"
            }

    except Exception as e:
        return {"e": str(e)}
