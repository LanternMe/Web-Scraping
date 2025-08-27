# Web Scraping Project - Logistics Website Scraper

A Python-based web scraping tool for extracting content from logistics websites.

## Features

- **Single Page Scraping** (`single_page_scraper.py`): Scrapes homepage content and images
- **Multi-Page Scraping** (`multi_page_scraper.py`): Crawls entire website structure
- **Content Extraction**: Extracts headings, paragraphs, and images
- **Image Download**: Downloads all images found on pages
- **CSS Background Images**: Extracts images from CSS background-image properties

## Requirements

```bash
pip install selenium beautifulsoup4 requests
```

## Browser Driver

- **Firefox**: Download `geckodriver.exe` and place in project root
- **Chrome**: Download `chromedriver.exe` for Chrome support

## Usage

### Basic Scraping (Homepage Only)

```bash
python single_page_scraper.py
```

### Advanced Scraping (Full Website)

```bash
python multi_page_scraper.py
```

## Output

- `html/`: Raw HTML files for each scraped page
- `content/`: Extracted text content (headings and paragraphs)
- `images/`: Downloaded images from scraped pages

## Notes

- The scraper includes a 3-second delay between requests to be respectful to the server
- Images are automatically skipped if they already exist locally
- Internal links are filtered to prevent external crawling

## Configuration

Before running the scraper, update the `url` variable in the script files to point to your target website.

## Disclaimer

This tool is for educational purposes. Please respect the website's robots.txt and terms of service when scraping. Always ensure you have permission to scrape any website.
