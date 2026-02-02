"""
Debug scraper to see what's happening
"""
import logging
logging.basicConfig(level=logging.DEBUG)

from scrapers.universal_scraper import UniversalVenueScraper

url = "https://www.thepadeldirectory.co.uk/padel-centres/padel-club-frodsham"
print(f"Testing URL: {url}\n")

scraper = UniversalVenueScraper(url)
venues = scraper.scrape(max_depth=0, max_pages=1)

print(f"\n{'='*60}")
print(f"RESULTS: Found {len(venues)} venues")
print(f"{'='*60}")

if venues:
    for i, venue in enumerate(venues, 1):
        print(f"\nVenue {i}:")
        for key, value in venue.items():
            if value:
                print(f"  {key}: {value}")
else:
    print("NO VENUES FOUND!")
    print("\nThis means the scraper couldn't extract data from the page.")
    print("Possible reasons:")
    print("1. Page structure changed")
    print("2. Validation rules too strict")
    print("3. Extraction patterns don't match")
