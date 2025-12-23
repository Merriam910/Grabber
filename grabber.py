import pyautogui
import keyboard
import pyperclip
import pandas as pd
import time
import re
import sys
from urllib.parse import urlparse

INPUT_FILE = "websites.csv"   # must have a column named Website
OUTPUT_FILE = "emails_output.csv"

df = pd.read_csv(INPUT_FILE)
results = []
current_index = 0
current_site = None
expecting = False

clean_edges = re.compile(r'^[\s.]+|[\s.]+$')

def clean_email(raw):
    if not raw:
        return "-"
    e = raw.strip()
    e = re.sub(clean_edges, "", e)
    e = e.strip(".,;:<>[]()\"'` ")
    return e

def base_url(url):
    """Extract only scheme + domain, remove extra paths like /offices/ottawa/"""
    if not url or url.lower() in ["-", "nan"]:
        return "-"
    url = url.strip()
    if not url.startswith("http"):
        url = "https://" + url
    try:
        parsed = urlparse(url)
        base = f"{parsed.scheme}://{parsed.netloc}"
        return base.rstrip("/")
    except Exception:
        return url.rstrip("/")

def save_and_exit():
    if results:
        pd.DataFrame(results).to_csv(OUTPUT_FILE, index=False)
        print(f"\n✅ Saved {len(results)} entries to {OUTPUT_FILE}")
    sys.exit()

def open_next():
    """Open Google search for '<website>  email'"""
    global current_index, current_site, expecting

    if current_index >= len(df):
        print("\n🎉 All done!")
        save_and_exit()

    site = str(df.iloc[current_index]["Website"]).strip()

    # keep order exact — add dash rows directly
    if not site or site.lower() in ["nan", "-"]:
        results.append({"Website": site, "Email": "-"})
        current_index += 1
        open_next()
        return

    # 🧹 Clean site
    site = base_url(site)
    current_site = site
    expecting = True

    print(f"\n🌐 [{current_index+1}/{len(df)}] Searching: {site}")

    pyautogui.hotkey("ctrl", "t")
    time.sleep(0.7)

    search_query = f"{site}  contact email"
    pyperclip.copy(search_query)
    pyautogui.hotkey("ctrl", "v")
    pyautogui.press("enter")

def record_email():
    global current_index, current_site, expecting
    if not expecting:
        return
    pyautogui.hotkey("ctrl", "c")
    time.sleep(0.3)
    raw = pyperclip.paste()
    cleaned = clean_email(raw)
    results.append({"Website": current_site, "Contact Email": cleaned})
    print(f"✅ {current_site} → {cleaned}")
    pyautogui.hotkey("ctrl", "w")
    current_index += 1
    expecting = False
    time.sleep(0.6)
    open_next()

def record_dash():
    global current_index, current_site, expecting
    if not expecting:
        return
    results.append({"Website": current_site, "Contact Email": "-"})
    print(f"➖ {current_site} → -")
    pyautogui.hotkey("ctrl", "w")
    current_index += 1
    expecting = False
    time.sleep(0.6)
    open_next()

def quit_now():
    print("\n🛑 Quitting...")
    save_and_exit()

def main():
    print("""
=== Google Email Assistant ===
Input file: websites.csv  (must have column: Website)

Shortcuts:
  • 1 → save selected email (close tab, open next)
  • 2 → save dash if no email (close tab, open next)
  • Q → quit & save CSV

⚠️ Keep Chrome active while running.
""")

    keyboard.add_hotkey("1", record_email)
    keyboard.add_hotkey("2", record_dash)
    keyboard.add_hotkey("q", quit_now)

    open_next()
    keyboard.wait()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        save_and_exit()
