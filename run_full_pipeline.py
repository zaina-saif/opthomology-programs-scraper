#!/usr/bin/env python3
"""
Full pipeline orchestrator for ophthalmology residency scraper.
"""

import argparse
from scrapers.program_list_scraper import scrape_program_list
from scrapers.program_url_finder import find_program_urls
from scrapers.contact_scraper import scrape_contacts
from scrapers.resident_scraper import scrape_residents, get_resident_counts
from utils.logger import Logger

logger = Logger()

def main():
    parser = argparse.ArgumentParser(description="Scrape ophthalmology residency programs and contacts")
    parser.add_argument('--programs_out', default='ophtho_programs.csv', help='Output file for programs')
    parser.add_argument('--contacts_out', default='contacts.csv', help='Output file for contacts')
    parser.add_argument('--residents_out', default='residents.csv', help='Output file for residents')
    parser.add_argument('--counts_out', default='resident_counts.csv', help='Output file for resident counts')
    parser.add_argument('--skip-programs', action='store_true', help='Skip scraping program list')
    parser.add_argument('--skip-find-urls', action='store_true', help='Skip finding program URLs')
    parser.add_argument('--skip-contacts', action='store_true', help='Skip scraping contacts')
    parser.add_argument('--skip-residents', action='store_true', help='Skip scraping residents')
    
    args = parser.parse_args()
    
    logger.info("Starting ophthalmology scraper pipeline")
    
    programs_file = args.programs_out
    
    if not args.skip_programs:
        logger.info("Step 1: Scraping program list")
        scrape_program_list(programs_file)
    
    if not args.skip_find_urls:
        logger.info("Step 2: Finding program URLs")
        find_program_urls(programs_file, programs_file)
    
    if not args.skip_contacts:
        logger.info("Step 3: Scraping contacts")
        scrape_contacts(programs_file, args.contacts_out)
    
    if not args.skip_residents:
        logger.info("Step 4: Scraping residents")
        scrape_residents(programs_file, args.residents_out)
        counts = get_resident_counts(args.residents_out)
        counts.to_csv(args.counts_out, index=False)
        logger.info(f"Saved resident counts to {args.counts_out}")
    
    logger.info("Pipeline completed")

if __name__ == "__main__":
    main()