import requests
from bs4 import BeautifulSoup
from pymongo import MongoClient
import logging

# Ensure required packages are installed
# Run the following commands in your terminal:
# pip install requests
# pip install beautifulsoup4
# pip install pymongo

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# MongoDB Connection
client = MongoClient("mongodb://localhost:27017/")
db = client["alignment_forum"]
collection = db["posts"]

# Scraping Function
def scrape_forum():
    url = "https://alignmentforum.org/"  # Replace with actual forum URL
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an HTTPError for bad responses
        logging.info(f"Successfully fetched the URL: {url}")
    except requests.exceptions.RequestException as e:
        logging.error(f"Request failed: {e}")
        return

    soup = BeautifulSoup(response.text, 'html.parser')

    posts = soup.find_all('h2')  # Adjust based on site HTML structure

    for post in posts:
        title = post.text.strip()
        link = post.a['href'] if post.a else "No Link"

        # Store data in MongoDB
        try:
            collection.insert_one({"title": title, "link": link})
            logging.info(f"Stored: {title}")
        except Exception as e:
            logging.error(f"Failed to store in MongoDB: {e}")

# Run the Scraper
if __name__ == "__main__":
    scrape_forum()
