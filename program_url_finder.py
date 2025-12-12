import sys
sys.path.append('.')
import pandas as pd
import os
from ddgs import DDGS
from dotenv import load_dotenv
from utils.logger import Logger

load_dotenv()
logger = Logger()

def find_program_urls(input_file='ophtho_programs.csv', output_file='ophtho_programs.csv'):
    """
    Find official residency URLs using DuckDuckGo Search
    
    Args:
        input_file (str): Input CSV with programs
        output_file (str): Output CSV to update
    
    Returns:
        pd.DataFrame: Updated DataFrame
    """
    df = pd.read_csv(input_file)
    
    for idx, row in df.iterrows():
        program_name = row['program_name']
        if pd.notna(row['program_url']) and row['program_url']:
            continue  # Already has URL
        
        query = f'"{program_name}" ophthalmology residency program'
        try:
            with DDGS() as ddgs:
                results = ddgs.text(query, max_results=5)
            url = None
            for r in results:
                href = r.get('href', '')
                # Accept .edu, .org, or .com with medical keywords
                if ('.edu' in href or 
                    ('.org' in href and ('hospital' in href.lower() or 'medical' in href.lower() or 'health' in href.lower())) or
                    ('.com' in href and ('hospital' in href.lower() or 'medical' in href.lower() or 'health' in href.lower()))):
                    url = href
                    break
            if url:
                df.at[idx, 'program_url'] = url
                logger.info(f"Found URL for {program_name}: {url}")
            else:
                logger.warning(f"No suitable URL found for {program_name}")
        except Exception as e:
            logger.error(f"Failed to search for {program_name}: {e}")
    
    df.to_csv(output_file, index=False)
    logger.info(f"Updated {output_file} with URLs")
    return df

if __name__ == "__main__":
    find_program_urls()