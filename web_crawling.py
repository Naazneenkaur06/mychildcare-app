import requests
import re
import urllib.request
from bs4 import BeautifulSoup
from collections import deque
from html.parser import HTMLParser
from urllib.parse import urlparse
import pandas as pd
import os

# Regex pattern to match a URL
HTTP_URL_PATTERN = r'^http[s]*://.+'

# array of urls
urls = ["https://www.verywellfamily.com/"]

# iterate through the array and get the full_url and domain
for url in urls:
    full_url = url
    domain = urlparse(url).netloc

# Create a class to parse the HTML and get the hyperlinks


class HyperlinkParser(HTMLParser):
    def __init__(self):
        super().__init__()

        # Create a list to store the hyperlinks
        self.hyperlinks = []

    # Override the HTMLParser's handle_starttag method to get the hyperlinks
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        # If the tag is an anchor tag and it has an href attribute, add the href attribute to the list of hyperlinks
        if tag == "a" and "href" in attrs:
            self.hyperlinks.append(attrs["href"])


# Function to get the hyperlinks from a URL
def get_hyperlinks(url):

    # Try to open the URL and read the HTML
    try:

        # Open the URL and read the HTML
        with urllib.request.urlopen(url) as response:

            # If the response is not HTML, return an empty list
            if not response.info().get('Content-Type').startswith("text/html"):
                return []

            # Decode the HTML
            html = response.read().decode('utf-8')
    except Exception as e:
        print(e)
        return []

    # Create the HTML Parser and then Parse the HTML to get hyperlinks
    parser = HyperlinkParser()
    parser.feed(html)
    return parser.hyperlinks

# Function to get the hyperlinks from a URL that are within the same domain


def get_domain_hyperlinks(local_domain, url):
    clean_links = []
    for link in set(get_hyperlinks(url)):
        clean_link = None

        # If the link is a URL, check if it is within the same domain
        if re.search(HTTP_URL_PATTERN, link):

            # Parse the URL and check if the domain is the same
            url_obj = urlparse(link)
            if url_obj.netloc == local_domain:
                clean_link = link

        # If the link is not a URL, check if it is a relative link
        else:
            if link.startswith("/"):
                link = link[1:]
            elif link.startswith("#") or link.startswith("mailto:"):
                continue
            clean_link = "https://" + local_domain + "/" + link
        if clean_link is not None:
            if clean_link.endswith("/"):
                clean_link = clean_link[:-1]
            clean_links.append(clean_link)

    # Return the list of hyperlinks that are within the same domain
    return list(set(clean_links))


def crawl(url):

    # Parse the URL and get the domain
    local_domain = urlparse(url).netloc

    # Create a queue to store the URLs to crawl
    queue = deque([url])

    # Create a set to store the URLs that have already been seen (no duplicates)
    seen = set([url])

    # Create a list to store the crawled URLs
    crawled_urls = []

    # Create a directory to store the text files
    if not os.path.exists("data/"):
        os.mkdir("data/")
    if not os.path.exists("data/raw/"):
        os.mkdir("data/raw/")

    # Define the limit
    n = 10

    # Limit the number of URLs to crawl
    url_count = 0

    # While the queue is not empty, continue crawling
    while queue:

        # Get the next URL from the queue
        url = queue.pop()
        print(url)

        # Increase the count
        url_count += 1

        # Exit if the number of URLs exceeds the limit
        if url_count > n:
            break

        # Save text from the url to a <url>.txt file
        file_name = re.sub('[^0-9a-zA-Z]+', '_', url[8:].replace('/', '_') + '.txt')
        with open(f"data/raw/{file_name}", "w", encoding="UTF-8") as f:

            # Get the text from the URL using BeautifulSoup
            soup = BeautifulSoup(requests.get(url).text, "html.parser")

            # Get the text but remove the tags
            text = soup.get_text()

            # Otherwise, write the text to the file in the text directory
            f.write(text.replace('\n'," "))

        # Add the crawled URL to the list of crawled URLs
        crawled_urls.append(url)

        # Get the hyperlinks from the URL and add them to the queue
        for link in get_domain_hyperlinks(local_domain, url):
            if link not in seen:
                queue.append(link)
                seen.add(link)

    # Create a Pandas DataFrame from the list of crawled URLs
    df = pd.DataFrame({"url": crawled_urls})

    # Write the DataFrame to a CSV file
    df.to_csv("data/urls.csv", index=False)

# Iterate through the array and crawl each URL
for url in urls:
    crawl(url)
