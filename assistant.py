from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

# Setup Chrome driver
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)

# Open Google
driver.get("https://www.google.com")

# Handle consent / cookie popup if it appears
try:
    consent_button = WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'I agree') or contains(text(),'Accept all')]"))
    )
    consent_button.click()
except:
    pass

# User input
query = input("Ki search korte chai? ")

# Search type menu
print("\nSearch type options:")
print("1. Web")
print("2. Images")
print("3. News")
print("4. Videos")

search_type = input("Choose search type (1-4): ")

# Map search type to URL
if search_type == "1":
    url = f"https://www.google.com/search?q={query}"
elif search_type == "2":
    url = f"https://www.google.com/search?tbm=isch&q={query}"
elif search_type == "3":
    url = f"https://news.google.com/search?q={query}"
elif search_type == "4":
    url = f"https://www.youtube.com/results?search_query={query}"
else:
    print("Invalid choice, defaulting to Web search.")
    url = f"https://www.google.com/search?q={query}"

driver.get(url)
time.sleep(2)  # allow page to load

# Function to get top results for web, news, images
def get_top_results(search_type):
    results_list = []

    try:
        if search_type == "1":  # Web search
            container = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "search"))
            )
            results = container.find_elements(By.CSS_SELECTOR, "h3")
            for r in results[:5]:
                try:
                    link = r.find_element(By.XPATH, "./ancestor::a").get_attribute("href")
                    results_list.append((r.text, link))
                except:
                    continue

        elif search_type == "2":  # Images
            images = WebDriverWait(driver, 10).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, "a.wXeWr.islib.nfEiy"))
            )
            for img in images[:5]:
                link = img.get_attribute("href")
                title = img.get_attribute("aria-label") or "Image result"
                results_list.append((title, link))

        elif search_type == "3":  # News
            articles = WebDriverWait(driver, 10).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, "article h3 a"))
            )
            for a in articles[:5]:
                title = a.text
                link = a.get_attribute("href")
                results_list.append((title, link))

        elif search_type == "4":  # YouTube
            videos = WebDriverWait(driver, 10).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, "a#video-title"))
            )
            for v in videos[:5]:
                title = v.get_attribute("title")
                link = v.get_attribute("href")
                results_list.append((title, link))

    except:
        print("Could not fetch top results for this search type.")

    return results_list

top_results = get_top_results(search_type)

# Menu to open results
if top_results:
    while True:
        print("\nMenu:")
        print("1. Open top result")
        print("2. Open top 5 results")
        print("3. Print top 5 titles & links")
        print("4. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            driver.execute_script(f"window.open('{top_results[0][1]}','_blank');")
            print(f"Opened: {top_results[0][0]}")
        elif choice == "2":
            for title, url in top_results:
                driver.execute_script(f"window.open('{url}','_blank');")
            print("Opened top 5 results in new tabs.")
        elif choice == "3":
            print("\nTop 5 results:\n")
            for i, (title, url) in enumerate(top_results, start=1):
                print(f"{i}. {title}\n   Link: {url}\n")
        elif choice == "4":
            break
        else:
            print("Invalid choice. Try again.")

else:
    print("No results found or could not fetch them.")

# Keep browser open until user presses Enter
input("Press Enter to exit and close the browser...")
driver.quit()
