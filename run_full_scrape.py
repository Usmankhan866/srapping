"""
Run scraper to fetch ALL individual venue detail pages
This will visit every /padel-centres/ page to get complete data
"""
from main import PadelScraperOrchestrator

# The Padel Directory main listing page
urls = ["https://www.thepadeldirectory.co.uk/find-padel-courts"]

print("="*60)
print("PADEL VENUE SCRAPER - COMPREHENSIVE MODE")
print("="*60)
print("\nThis will scrape ALL individual venue pages")
print("Target:", urls[0])
print("\nConfiguration:")
print("- Max Depth: 2 (listing → individual venue pages)")
print("- Max Pages: 300 (optimized for speed)")
print("- Request Delay: 0.5 seconds (faster scraping)")
print("\nStarting comprehensive scrape...\n")

orchestrator = PadelScraperOrchestrator(urls=urls)

# Depth 2: Main listing page → Individual venue pages
# Max pages 300: Optimized for speed while getting all venues
orchestrator.run(max_depth=2, max_pages=300)

print("\n" + "="*60)
print("✓ SCRAPE COMPLETE!")
print("="*60)
print("\nCheck the data/ folder for your CSV file")
print("File format: padel_venues_YYYYMMDD_HHMMSS.csv")
