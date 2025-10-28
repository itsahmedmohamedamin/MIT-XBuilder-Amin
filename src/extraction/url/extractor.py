import random

import requests
import re
import time
from bs4 import BeautifulSoup
from urllib.parse import urlparse

from common.models import HTMLExtraction
from common.utils import proxies
from url.screenshot import get_screenshots_for_urls

product_url_pattern = re.compile(
    r'(?:http[s]?://)?[^/]+/(?:product[s]|item|goods|detail|shop|buy|solution[s]|service[s])[^"]*(?:\d+|[a-zA-Z0-9-]+)?/?'
)

pricing_url_pattern = re.compile(
    r'(?:http[s]?://)?[^/]+/(?:price|pricing|rates|cost|fees|plans)[^"]*'
)

team_url_pattern = re.compile(
    r'(?:http[s]?://)?[^/]+/(?:about|company|who-we-are|our-story|about-us|aboutus|mission|vision|history|team|staff|people|our-team|leadership|management|executive|founders|board)[^"]*/?'
)

headers_list = [
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    },
    {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15"
    },
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/91.0.864.59"
    },
    {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36"
    },
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; WOW64; rv:89.0) Gecko/20100101 Firefox/89.0"
    },
    {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 11.2; rv:89.0) Gecko/20100101 Firefox/89.0"
    },
    {
        "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:89.0) Gecko/20100101 Firefox/89.0"
    },
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0"
    },
    {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Mobile/15E148 Safari/604.1"
    },
    {
        "User-Agent": "Mozilla/5.0 (Linux; Android 11; Pixel 4a) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Mobile Safari/537.36"
    },
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36"
    },
    {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_14_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36"
    },
    {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.212 Safari/537.36"
    },
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.212 Safari/537.36"
    },
    {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:89.0) Gecko/20100101 Firefox/89.0"
    },
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 6.1; WOW64; rv:89.0) Gecko/20100101 Firefox/89.0"
    },
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0"
    },
    {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.93 Safari/537.36"
    },
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.93 Safari/537.36"
    },
    {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.93 Safari/537.36"
    },
]


def extract_html_from_url(company_url, full_analysis) -> HTMLExtraction | None:
    def extract_domain_with_scheme(url):
        parsed_url = urlparse(url)
        scheme = parsed_url.scheme
        domain = parsed_url.netloc
        return f"{scheme}://{domain}"

    def extract_text_from_url(url, retry_count=0, max_retries=3):
        try:
            print(f"Calling: {url}")
            response = requests.get(
                url, headers=random.choice(headers_list), timeout=240, proxies=proxies
            )
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")

            text = soup.get_text()
            return re.sub(r"\n+", "\n", text), soup.find_all("a", href=True), str(soup)

        except requests.exceptions.HTTPError as http_err:
            if http_err.response.status_code == 404:
                print(f"Could not extract text from the url {url} \n {http_err}")
                return "", [], ""

            if http_err.response.status_code == 408:
                print(
                    f"Time out! Could not extract text from the url {url} \n {http_err}"
                )
                return "", [], ""

            if http_err.response.status_code == 429:
                # Check for Retry-After header and use it if available
                retry_after = response.headers.get("Retry-After")
                if retry_after:
                    try:
                        # Try to parse Retry-After as a number of seconds
                        wait_time = int(retry_after)
                    except ValueError:
                        # If parsing fails, use a default wait time (e.g., 20 seconds)
                        wait_time = 20
                else:
                    # No Retry-After header, use a default wait time
                    wait_time = 20

                if retry_count < max_retries:
                    print(f"Waiting {wait_time}s before retrying...")
                    time.sleep(wait_time)
                    print("Retrying...")
                    return extract_text_from_url(url, retry_count + 1, max_retries)
                else:
                    print(f"Max retries reached for url {url}.")
                    return "", [], ""

        except Exception as e:
            if "web.archive.org" in str(
                e
            ):  # Check if error is related to Wayback Machine
                print(f"Error connecting to Wayback Machine for {url}. Skipping...")

            print(e)

            return "", [], ""

    def extract_text_from_urls(urls: set[str]):
        concat_text = ""
        base_url = extract_domain_with_scheme(company_url)

        for url in urls:
            if url.startswith("/web/") or url.startswith("/"):
                url = base_url + url

            try:
                text, _, _ = extract_text_from_url(url)
                concat_text = concat_text + text
            except Exception as e:
                print(e)

        return concat_text

    try:
        landing_page_text, found_links, html = extract_text_from_url(company_url)

        if landing_page_text == "":
            return None

        links = [a["href"] for a in found_links]

        product_urls = [url for url in links if product_url_pattern.search(url)]
        product_urls = set(product_urls)

        pricing_urls = [url for url in links if pricing_url_pattern.search(url)]
        pricing_urls = set(pricing_urls)

        team_urls = [url for url in links if team_url_pattern.search(url)]
        team_urls = set(team_urls)

        product_text = extract_text_from_urls(product_urls)
        pricing_text = extract_text_from_urls(pricing_urls)
        team_text = extract_text_from_urls(team_urls)

        urls_analyzed = pricing_urls.union(team_urls.union(product_urls))
        urls_analyzed.add(company_url)

        if full_analysis:
            # for now only look at the landing page
            screenshots, image_paths = get_screenshots_for_urls({company_url})
        else:
            screenshots = None
            image_paths = []

        return HTMLExtraction(
            landing_page_text,
            urls_analyzed,
            int(time.time()),
            company_url,
            product_text,
            pricing_text,
            team_text,
            html,
            screenshots,
            image_paths,
        )
    except requests.exceptions.RequestException as e:
        reason = f"An error occurred while extracting the html from url {company_url}. \n \n {e}"
        print(reason)

        return None
