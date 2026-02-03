# Padel Venue Scraper

A universal web scraper designed to extract padel venue information from The Padel Directory and other padel venue listing websites.

## Features

- ✅ Universal scraping - works with any padel venue website
- ✅ Deep scraping - follows links to detail pages
- ✅ Extracts comprehensive venue data:
  - Venue names and locations
  - UK postcodes
  - Operating status
  - Court counts (Indoor/Outdoor/Covered)
  - Pricing information (when available)
  - Website URLs
- ✅ CSV export for easy data analysis
- ✅ Automatic deduplication
- ✅ Windows compatible

## Installation

1. Install Python 3.8 or higher

2. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

### Quick Start - Fast Scrape (Recommended) ⚡

**NEW!** For quick results with optimized speed:
```bash
python run_fast_scrape.py
```

This will:
- Scrape venues in **2-5 minutes** (vs 15-20 minutes)
- Use 0.5 second delays (4x faster)
- Smart filtering (venue pages only)
- Get 150-200+ venues
- Save results to `data/padel_venues_YYYYMMDD_HHMMSS.csv`

### Comprehensive Scrape (Maximum Coverage)

To scrape ALL individual venue detail pages for complete data:
```bash
python run_full_scrape.py
```

This will:
- Visit the main Padel Directory listing page
- **Follow ALL pagination links** to access every venue
- Follow links to every individual venue detail page
- Extract comprehensive venue data (up to 300 pages)
- Save results to `data/padel_venues_YYYYMMDD_HHMMSS.csv`
- **Fix character encoding issues** (£ symbols display correctly)
- Takes **5-10 minutes**

### Standard Run

Run the scraper with default settings:
```bash
python run_scraper.py
```

This will:
- Scrape The Padel Directory (https://www.thepadeldirectory.co.uk/find-padel-courts)
- Extract up to 100 pages
- Save results to `data/padel_venues_YYYYMMDD_HHMMSS.csv`

### Custom URLs

Edit `run_scraper.py` to scrape different websites:
```python
urls = [
    "https://www.thepadeldirectory.co.uk/find-padel-courts",
    "https://your-custom-padel-site.com"
]
```

### Advanced Options

```python
from main import PadelScraperOrchestrator

orchestrator = PadelScraperOrchestrator(urls=["your-url-here"])
orchestrator.run(
    max_depth=2,    # How deep to follow links (default: 2)
    max_pages=100   # Maximum pages to scrape (default: 100)
)
```

## Output Format

The scraper generates CSV files in the `data/` folder with the following columns:

| Column | Description | Example |
|--------|-------------|---------|
| venue_name | Name of the padel venue | Pure Padel Stockport |
| postcode | UK postcode | SK10 4NL |
| full_address | City, postcode, and region | Manchester, SK10 4NL |
| operating_status | Open, Opening Soon, or Closed | Open |
| number_of_courts | Court count and type | 5 Indoor |
| membership_pricing | Annual membership cost | Not Listed |
| pay_to_play_60min | 60-minute session price | Peak: ££ / Off-Peak: ££ |
| pay_to_play_90min | 90-minute session price | Peak: ££ / Off-Peak: ££ |
| website_url | Venue website or booking page | https://... |
| source | Source URL where data was found | https://... |
| last_updated | Scraping timestamp | 02/03/2026 04:13 |
| is_new_venue | Whether venue is newly discovered | FALSE |

### Data Notes

- **"Not Listed"** appears when pricing information is not publicly available on the website
- Most venues don't display pricing on directory listings
- Court counts show format like "5 Indoor + 2 Outdoor + 0 Covered"

## Project Structure

```
padel-scraper/
├── main.py                    # Main orchestrator
├── run_fast_scrape.py         # Fast mode (2-5 minutes) ⚡
├── run_full_scrape.py         # Full mode (5-10 minutes)
├── run_scraper.py             # Standard mode
├── cleanup.py                 # Cleanup script (removes test files)
├── requirements.txt           # Python dependencies
├── scrapers/
│   ├── __init__.py
│   └── universal_scraper.py   # Core scraping logic
├── utils/
│   ├── __init__.py
│   └── helpers.py             # Helper functions
└── data/                      # Output CSV files
```

## Maintenance

### Clean Up Test Files

To remove test files and cache:
```bash
python cleanup.py
```

This will delete:
- Test scripts
- `__pycache__` folders
- Old log files (optional)

## Requirements

- Python 3.8+
- requests
- beautifulsoup4
- lxml
- pandas

## Troubleshooting

**No data in CSV:**
- Check that websites are accessible
- Verify you have internet connection
- Some websites may have rate limiting

**Missing pricing data:**
- Most venues don't list pricing publicly
- These fields will show "Not Listed"
- Try visiting individual venue pages manually to confirm

**Slow scraping:**
- The scraper includes delays to be respectful to websites
- Default delay is 2 seconds between requests
- Large scrapes may take several minutes

## License

MIT License - Feel free to use and modify as needed.

## Contributing

Contributions welcome! Please ensure:
- Code follows existing style
- Test with sample data before committing
- Update documentation as needed
