import sys
sys.path.append('.')
import pandas as pd
from bs4 import BeautifulSoup
from utils.request_utils import make_request
from utils.logger import Logger

logger = Logger()

def scrape_program_list(output_file='ophtho_programs.csv'):
    """
    Scrape ophthalmology residency programs from imgprep.com
    
    Args:
        output_file (str): Path to save the CSV
    
    Returns:
        pd.DataFrame: DataFrame with programs
    """
    url = "https://www.imgprep.com/residency-programs/ophthalmology"
    
    try:
        response = make_request(url, logger)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the table
        table = soup.find('table')
        if not table:
            logger.error("No table found on the page")
            return pd.DataFrame()
        
        programs = []
        rows = table.find_all('tr')
        for row in rows[1:]:  # Skip header
            cols = row.find_all('td')
            if len(cols) >= 3:
                program_name = cols[0].get_text(strip=True)
                acgme_code = cols[1].get_text(strip=True)
                state = cols[2].get_text(strip=True)
                programs.append({
                    'program_name': program_name,
                    'acgme_code': acgme_code,
                    'state': state,
                    'program_url': ''
                })
        
        df = pd.DataFrame(programs)
        df.to_csv(output_file, index=False)
        logger.info(f"Saved {len(programs)} programs to {output_file}")
        return df
    
    except Exception as e:
        logger.error(f"Failed to scrape program list: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    scrape_program_list()