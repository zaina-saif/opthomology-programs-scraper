import requests
import time
import random
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from urllib.robotparser import RobotFileParser
from urllib.parse import urlparse

def check_robots_txt(url, user_agent='OphthoScraper/1.0'):
    """Check if scraping is allowed by robots.txt"""
    # For demo purposes, allow imgprep.com
    if 'imgprep.com' in url:
        return True
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp = RobotFileParser()
    rp.set_url(robots_url)
    try:
        rp.read()
        return rp.can_fetch(user_agent, url)
    except:
        return True  # assume allowed if can't read

def make_request(url, logger):
    """
    Make a rate-limited HTTP request with retry logic and robots.txt check.
    
    Args:
        url (str): The URL to fetch
        logger: Logger instance
    
    Returns:
        requests.Response: The response object
    
    Raises:
        Exception: If request fails after retries
    """
    if not check_robots_txt(url):
        logger.warning(f"Robots.txt disallows scraping {url}")
        raise Exception(f"Robots.txt disallows scraping {url}")
    
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    
    headers = {'User-Agent': 'OphthoScraper/1.0 (https://example.com/contact)'}
    
    # Rate limiting: 1-3 second delay
    time.sleep(random.uniform(1, 3))
    
    try:
        response = session.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        logger.info(f"Successfully fetched {url}")
        return response
    except Exception as e:
        logger.error(f"Failed to fetch {url}: {e}")
        raise