from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from bs4 import BeautifulSoup
import os
import urllib.parse
import time
import re
import requests
from urllib.parse import urljoin, urlparse

def download_image(img_url, folder="images"):
    if img_url.startswith("data:"):
        print(f"Skipping data URI image.")
        return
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

def is_internal(link, base):
    return urlparse(link).netloc == urlparse(base).netloc or urlparse(link).netloc == ''

def scrape_page(driver, url, base_url):
    driver.get(url)
    time.sleep(3)
    soup = BeautifulSoup(driver.page_source, 'html.parser')
    # Download images from <img> tags
    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src") or img.get("data-lazy")
        if src:
            img_url = urllib.parse.urljoin(url, src)
            download_image(img_url)
    # Download images from CSS background-image in <style> tags
    image_urls = set()
    for style in soup.find_all('style'):
        css = style.string
        if css:
            matches = re.findall(r'background-image:\s*url\(([^)]+)\)', css)
            for match in matches:
                img_url = match.strip('"\'')
                img_url = urllib.parse.urljoin(url, img_url)
                image_urls.add(img_url)
    for img_url in image_urls:
        download_image(img_url)
    return soup

# --- Setup ---
# url = "https://example-logistics.com/vi/"  # Replace with your target URL
url = "https://example-logistics.com/en/"  # Replace with your target URL
os.makedirs("html", exist_ok=True)
os.makedirs("images", exist_ok=True)
os.makedirs("content", exist_ok=True)

options = Options()
options.headless = True  # Run in headless mode

driver = webdriver.Firefox(options=options)

# --- Scrape homepage ---
home_soup = scrape_page(driver, url, url)

# --- Save raw HTML and text content from homepage ---
with open("html/home.html", "w", encoding="utf-8") as f:
    f.write(home_soup.prettify())
headings = [h.get_text(strip=True) for h in home_soup.find_all(['h1', 'h2', 'h3'])]
paragraphs = [p.get_text(strip=True) for p in home_soup.find_all('p')]
with open("content/home_content.txt", "w", encoding="utf-8") as f:
    f.write("== Headings ==\n")
    f.write("\n".join(headings) + "\n\n")
    f.write("== Paragraphs ==\n")
    f.write("\n".join(paragraphs))

# --- Extract all internal links from homepage ---
links = set()
for a in home_soup.find_all('a', href=True):
    link = urljoin(url, a['href'])
    if is_internal(link, url):
        links.add(link)

# --- Scrape each internal link one level deep ---
visited = set([url])
for link in links:
    if link not in visited:
        safe_name = re.sub(r'[^a-zA-Z0-9]', '_', urlparse(link).path.strip('/')) or 'index'
        html_path = f"html/{safe_name}.html"
        txt_path = f"content/{safe_name}.txt"
        if os.path.exists(html_path) and os.path.exists(txt_path):
            print(f"Page already scraped, skipping: {link}")
            visited.add(link)
            continue
        print(f"\n--- Scraping: {link} ---")
        try:
            page_soup = scrape_page(driver, link, url)
            # Optionally, save HTML/text for each page
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(page_soup.prettify())
            headings = [h.get_text(strip=True) for h in page_soup.find_all(['h1', 'h2', 'h3'])]
            paragraphs = [p.get_text(strip=True) for p in page_soup.find_all('p')]
            with open(txt_path, "w", encoding="utf-8") as f:
                f.write("== Headings ==\n")
                f.write("\n".join(headings) + "\n\n")
                f.write("== Paragraphs ==\n")
                f.write("\n".join(paragraphs))
        except Exception as e:
            print(f"Error scraping {link}: {e}")
        visited.add(link)

print("\nDone scraping homepage and all directly linked internal pages.")
driver.quit()