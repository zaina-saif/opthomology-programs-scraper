import sys
sys.path.append('.')
import pandas as pd
from bs4 import BeautifulSoup
from utils.request_utils import make_request
from utils.parsers import extract_emails, get_context, clean_text
from utils.logger import Logger

logger = Logger()

def scrape_contacts(input_file='ophtho_programs.csv', output_file='ophtho_contacts.csv'):
    """
    Scrape contact emails from program URLs
    
    Args:
        input_file (str): CSV with program URLs
        output_file (str): Output CSV for contacts
    """
    df = pd.read_csv(input_file)
    contacts = []
    
    for _, row in df.iterrows():
        program_name = row['program_name']
        program_url = row['program_url']
        
        if not program_url or pd.isna(program_url):
            logger.warning(f"No URL for {program_name}, skipping")
            continue
        
        try:
            response = make_request(program_url, logger)
            soup = BeautifulSoup(response.content, 'html.parser')
            text = soup.get_text()
            
            # Extract from mailto links
            for a in soup.find_all('a', href=True):
                if a['href'].startswith('mailto:'):
                    email = a['href'][7:].split('?')[0]  # remove params
                    label = clean_text(a.get_text() or get_context(text, text.find(email)))
                    contacts.append({
                        'program_name': program_name,
                        'program_url': program_url,
                        'email': email,
                        'label': label,
                        'source': 'mailto'
                    })
            
            # Extract from body text
            for email in extract_emails(text):
                # Find position
                pos = text.find(email)
                if pos != -1:
                    label = get_context(text, pos)
                    contacts.append({
                        'program_name': program_name,
                        'program_url': program_url,
                        'email': email,
                        'label': label,
                        'source': 'body'
                    })
        
        except Exception as e:
            logger.error(f"Failed to scrape {program_url}: {e}")
    
    contacts_df = pd.DataFrame(contacts)
    contacts_df.to_csv(output_file, index=False)
    logger.info(f"Saved {len(contacts)} contacts to {output_file}")
    return contacts_df

if __name__ == "__main__":
    scrape_contacts()