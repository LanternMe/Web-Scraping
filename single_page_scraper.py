from selenium import webdriver
from bs4 import BeautifulSoup
import os
import urllib.parse
import time
import re
import requests

def download_image(img_url, folder="images"):
    filename = os.path.basename(img_url.split("?")[0])
    path = os.path.join(folder, filename)
    if os.path.exists(path):
        print(f"Image already exists, skipping: {filename}")
        return
    try:
        img_data = requests.get(img_url).content
        with open(path, "wb") as f:
            f.write(img_data)
        print(f"Saved image: {filename}")
    except Exception as e:
        print(f"Error saving image {img_url}: {e}")

# --- Setup ---
# CONFIGURATION: Update this URL to your target website
url = "https://example-logistics.com/vi/"  # Replace with your target URL
os.makedirs("html", exist_ok=True)
os.makedirs("images", exist_ok=True)
os.makedirs("content", exist_ok=True)

# --- Selenium: Get rendered HTML ---
driver = webdriver.Firefox()
driver.get(url)
time.sleep(3)
soup = BeautifulSoup(driver.page_source, 'html.parser')
driver.quit()

# --- Save raw HTML ---
with open("html/home.html", "w", encoding="utf-8") as f:
    f.write(soup.prettify())

# --- Save text content ---
headings = [h.get_text(strip=True) for h in soup.find_all(['h1', 'h2', 'h3'])]
paragraphs = [p.get_text(strip=True) for p in soup.find_all('p')]
with open("content/home_content.txt", "w", encoding="utf-8") as f:
    f.write("== Headings ==\n")
    f.write("\n".join(headings) + "\n\n")
    f.write("== Paragraphs ==\n")
    f.write("\n".join(paragraphs))

# --- Download images from <img> tags ---
for img in soup.find_all("img"):
    src = img.get("src") or img.get("data-src") or img.get("data-lazy")
    if src:
        img_url = urllib.parse.urljoin(url, src)
        download_image(img_url)

# --- Download images from CSS background-image in <style> tags ---
image_urls = set()
for style in soup.find_all('style'):
    css = style.string
    if css:
        matches = re.findall(r'background-image:\s*url\(([^)]+)\)', css)
        for match in matches:
            img_url = match.strip('\'"')
            img_url = urllib.parse.urljoin(url, img_url)
            image_urls.add(img_url)

for img_url in image_urls:
    download_image(img_url)

print("Done scraping the target URL.")