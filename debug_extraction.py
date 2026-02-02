"""
DEBUG: Test venue extraction on a known venue page
"""
import sys
sys.path.insert(0, '.')

from scrapers.universal_scraper import UniversalVenueScraper
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG, format='%(levelname)s: %(message)s')

print("="*60)
print("DEBUGGING VENUE EXTRACTION")
print("="*60)

# Test with a specific venue page we know exists
url = "https://www.thepadeldirectory.co.uk/padel-centres/padel-club-frodsham"
print(f"\nTesting URL: {url}\n")

scraper = UniversalVenueScraper(url)

# Scrape with minimal depth
print("Starting scrape (max_depth=0, max_pages=1)...")
venues = scraper.scrape(max_depth=0, max_pages=1)

print(f"\n{'='*60}")
print(f"RESULTS: Found {len(venues)} venues")
print(f"{'='*60}\n")

if venues:
    for i, venue in enumerate(venues, 1):
        print(f"\nVenue {i}:")
        for key, value in venue.items():
            print(f"  {key}: {value}")
else:
    print("❌ NO VENUES EXTRACTED!")
    print("\nPossible issues:")
    print("1. Page structure doesn't match patterns")
    print("2. Validation is still rejecting venues")
    print("3. HTML parsing failed")
    print("\nCheck the DEBUG logs above for details.")
