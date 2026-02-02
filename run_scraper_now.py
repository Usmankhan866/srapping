"""
Quick Run Scraper - With default URLs pre-configured
Run this instead of main.py for faster testing
"""
import sys
sys.path.insert(0, '.')

from main import PadelScraperOrchestrator

# Default URLs to scrape
DEFAULT_URLS = [
    "https://www.thepadeldirectory.co.uk/find-padel-courts",
    "https://www.ltapadel.org.uk/find-a-padel-court",
]

print("\n" + "="*60)
print("QUICK RUN - PADEL VENUE SCRAPER")
print("="*60)
print(f"\nScraping {len(DEFAULT_URLS)} websites:")
for url in DEFAULT_URLS:
    print(f"  - {url}")
print("\nSettings: max_depth=2, max_pages=50")
print("="*60 + "\n")

# Create orchestrator with default URLs
orchestrator = PadelScraperOrchestrator(urls=DEFAULT_URLS)

# Run with reasonable limits
orchestrator.run(max_depth=2, max_pages=50)

print("\n" + "="*60)
print("✓ SCRAPING COMPLETE!")
print("="*60)
print("\nCheck the data/ folder for the CSV file")
print("Format: padel_venues_YYYYMMDD_HHMMSS.csv\n")
