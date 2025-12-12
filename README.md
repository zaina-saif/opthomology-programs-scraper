# Ophthalmology Residency Scraper

A fully automated Python pipeline that scrapes U.S. ophthalmology residency programs, finds their official websites, and extracts publicly available resident/fellow emails.

## Features

- Scrapes program list from public sources
- Auto-discovers residency program URLs using DuckDuckGo Search (free)
- Extracts emails from websites with context labels
- Scrapes resident lists and counts residents per year
- Respects robots.txt and rate limits
- Modular, production-quality code with logging

## Project Structure

```
ophtho_scraper/
├── run_full_pipeline.py    # Main orchestrator script
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── scrapers/
│   ├── program_list_scraper.py
│   ├── program_url_finder.py
│   └── contact_scraper.py
└── utils/
    ├── request_utils.py
    ├── parsers.py
    └── logger.py
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables (Optional)

For automatic URL discovery, the script uses DuckDuckGo Search (free, no API key required).

Without URL discovery, URLs must be provided manually in the CSV.

## Usage

### Run Full Pipeline

```bash
python run_full_pipeline.py \
    --programs_out programs.csv \
    --contacts_out contacts.csv
```

### Skip Steps

```bash
# Skip program scraping if you have existing data
python run_full_pipeline.py --skip-programs

# Skip URL finding
python run_full_pipeline.py --skip-find-urls

# Skip contact scraping
python run_full_pipeline.py --skip-contacts
```

## Expected Outputs

### programs.csv
| program_name | acgme_code | state | program_url |
|-------------|------------|-------|-------------|
| University of Alabama Hospital Birmingham Program | 2400121015 | AL | https://www.uab.edu/medicine/ophthalmology/ |

### contacts.csv
| program_name | program_url | email | label | source |
|-------------|-------------|-------|--------|--------|
| University of Alabama Hospital Birmingham Program | https://www.uab.edu/medicine/ophthalmology/ | resident@ophthalmology.uab.edu | Current Residents | body |

## Limitations

- URL discovery uses DuckDuckGo (free); no API key required
- Email extraction is limited to public web content
- Some programs may not have publicly listed emails
- Rate limiting may slow down large-scale scraping

## Legal and Ethical Notes

- This tool is for research outreach purposes only
- Respect website terms of service and robots.txt
- Do not use for spam or unsolicited contact
- Ensure compliance with institutional email policies
- Consider privacy laws (e.g., GDPR, CCPA) when handling personal data

## Sample Outputs

See `sample_programs.csv` and `sample_contacts.csv` for example outputs from 5 programs.