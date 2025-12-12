import sys
sys.path.append('.')
import pandas as pd
from bs4 import BeautifulSoup
from utils.request_utils import make_request
from utils.parsers import extract_emails, clean_text
from utils.logger import Logger
import re
import requests
from urllib.parse import urljoin
import io

logger = Logger()

def find_resident_url(base_url):
    """
    Try to find the resident list page from a base program URL.
    
    Args:
        base_url (str): The program's main residency page URL
    
    Returns:
        str: URL of the resident list page, or None if not found
    """
    if not base_url:
        return None
    
    # Common paths for resident pages
    paths = [
        '/residents',
        '/current-residents',
        '/resident-roster',
        '/our-residents',
        '/meet-our-residents',
        '/residents-and-fellows',
        '/faculty-and-residents',
        '/people/residents',
        '/education/residents',
        '/ophthalmology/residents'
    ]
    
    for path in paths:
        url = base_url.rstrip('/') + path
        try:
            response = make_request(url, logger)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                text = soup.get_text().lower()
                # Check if it contains resident-related keywords
                if any(keyword in text for keyword in ['pgy', 'resident', 'fellow', 'year', 'class']):
                    return url
        except:
            continue
    
    # If no subpage found, return the base URL
    return base_url

def parse_residents_from_html(soup, program_name):
    """
    Parse resident information from HTML.
    
    Args:
        soup: BeautifulSoup object of the page
        program_name (str): Name of the program
    
    Returns:
        list: List of resident dictionaries
    """
    residents = []
    
    # Find sections by year/class
    headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
    
    current_year = None
    for heading in headings:
        text = heading.get_text(strip=True).lower()
        # Match patterns like PGY-1, PGY 1, Year 1, Class of 2025, etc.
        year_match = re.search(r'(pgy[-\s]?(\d+)|year[-\s]?(\d+)|class.*(\d{4}))', text, re.IGNORECASE)
        if year_match:
            if year_match.group(2):
                current_year = f"PGY-{year_match.group(2)}"
            elif year_match.group(3):
                current_year = f"Year {year_match.group(3)}"
            elif year_match.group(4):
                current_year = f"Class of {year_match.group(4)}"
        
        # If we have a current year, look for residents in the next elements
        if current_year:
            sibling = heading.find_next_sibling()
            while sibling and sibling.name not in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                if sibling.name in ['ul', 'ol']:
                    for li in sibling.find_all('li'):
                        name, email = extract_resident_info(li.get_text())
                        if name:
                            residents.append({
                                'program_name': program_name,
                                'year': current_year,
                                'name': name,
                                'email': email
                            })
                elif sibling.name == 'p':
                    text = sibling.get_text()
                    names_emails = extract_multiple_residents(text)
                    for name, email in names_emails:
                        residents.append({
                            'program_name': program_name,
                            'year': current_year,
                            'name': name,
                            'email': email
                        })
                sibling = sibling.find_next_sibling()
    
    return residents

def parse_residents_from_pdf(url, program_name):
    """
    Parse resident information from a PDF URL.
    
    Args:
        url (str): PDF URL
        program_name (str): Name of the program
    
    Returns:
        list: List of resident dictionaries
    """
    try:
        import pdfplumber
    except ImportError:
        logger.warning("pdfplumber not installed, skipping PDF parsing")
        return []
    
    residents = []
    try:
        response = requests.get(url)
        with pdfplumber.open(io.BytesIO(response.content)) as pdf:
            text = ""
            for page in pdf.pages:
                text += page.extract_text() + "\n"
            
            # Parse the text similar to HTML
            lines = text.split('\n')
            current_year = None
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Check for year headers
                year_match = re.search(r'(pgy[-\s]?(\d+)|year[-\s]?(\d+)|class.*(\d{4}))', line, re.IGNORECASE)
                if year_match:
                    if year_match.group(2):
                        current_year = f"PGY-{year_match.group(2)}"
                    elif year_match.group(3):
                        current_year = f"Year {year_match.group(3)}"
                    elif year_match.group(4):
                        current_year = f"Class of {year_match.group(4)}"
                elif current_year:
                    # Try to extract resident info
                    name, email = extract_resident_info(line)
                    if name:
                        residents.append({
                            'program_name': program_name,
                            'year': current_year,
                            'name': name,
                            'email': email
                        })
    except Exception as e:
        logger.error(f"Failed to parse PDF {url}: {e}")
    
    return residents

def parse_residents(soup, program_name, base_url):
    """
    Parse resident information from a BeautifulSoup object or PDF links.
    
    Args:
        soup: BeautifulSoup object of the page
        program_name (str): Name of the program
        base_url (str): Base URL for resolving relative links
    
    Returns:
        list: List of resident dictionaries
    """
    residents = parse_residents_from_html(soup, program_name)
    
    # Also check for PDF links
    for a in soup.find_all('a', href=True):
        href = a['href']
        if href.lower().endswith('.pdf') and 'resident' in href.lower():
            pdf_url = urljoin(base_url, href)
            pdf_residents = parse_residents_from_pdf(pdf_url, program_name)
            residents.extend(pdf_residents)
    
    return residents

def extract_resident_info(text):
    """
    Extract name and email from a text snippet.
    
    Args:
        text (str): Text containing resident info
    
    Returns:
        tuple: (name, email)
    """
    emails = extract_emails(text)
    email = emails[0] if emails else None
    
    # Remove email from text to get name
    name_text = re.sub(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', '', text)
    name = clean_text(name_text).strip()
    
    return name, email

def extract_multiple_residents(text):
    """
    Extract multiple residents from a block of text.
    
    Args:
        text (str): Text block
    
    Returns:
        list: List of (name, email) tuples
    """
    lines = text.split('\n')
    residents = []
    for line in lines:
        line = line.strip()
        if line:
            name, email = extract_resident_info(line)
            if name:
                residents.append((name, email))
    return residents

def scrape_residents(input_file='ophtho_programs.csv', output_file='residents.csv'):
    """
    Scrape resident information from program URLs.
    
    Args:
        input_file (str): CSV with program URLs
        output_file (str): Output CSV for residents
    """
    df = pd.read_csv(input_file)
    all_residents = []
    
    for _, row in df.iterrows():
        program_name = row['program_name']
        program_url = row['program_url']
        
        if not program_url or pd.isna(program_url):
            logger.warning(f"No URL for {program_name}, skipping")
            continue
        
        try:
            # Find resident page
            resident_url = find_resident_url(program_url)
            if not resident_url:
                logger.warning(f"No resident page found for {program_name}")
                continue
            
            response = make_request(resident_url, logger)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            residents = parse_residents(soup, program_name, resident_url)
            all_residents.extend(residents)
            
            logger.info(f"Found {len(residents)} residents for {program_name}")
            
        except Exception as e:
            logger.error(f"Failed to scrape residents for {program_name}: {e}")
    
    residents_df = pd.DataFrame(all_residents)
    residents_df.to_csv(output_file, index=False)
    logger.info(f"Saved {len(all_residents)} residents to {output_file}")
    return residents_df

def get_resident_counts(residents_file='residents.csv'):
    """
    Get counts of residents per year per program.
    
    Args:
        residents_file (str): CSV with resident data
    
    Returns:
        pd.DataFrame: Counts by program and year
    """
    df = pd.read_csv(residents_file)
    counts = df.groupby(['program_name', 'year']).size().reset_index(name='count')
    return counts

if __name__ == "__main__":
    scrape_residents()
    counts = get_resident_counts()
    print(counts)