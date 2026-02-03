"""
FAST MODE - Quick scraper with optimized settings
Use this when you want results quickly
"""
from main import PadelScraperOrchestrator

# The Padel Directory main listing page
urls = ["https://www.thepadeldirectory.co.uk/find-padel-courts"]

print("="*60)
print("PADEL VENUE SCRAPER - FAST MODE ⚡")
print("="*60)
print("\nThis will scrape venues QUICKLY with:")
print("Target:", urls[0])
print("\nOptimizations:")
print("- Max Depth: 2 (listing → venue pages)")
print("- Max Pages: 200 (enough for most venues)")
print("- Request Delay: 0.5 seconds (4x faster)")
print("- Smart link filtering (venues only)")
print("\nEstimated time: 2-5 minutes")
print("\nStarting FAST scrape...\n")

orchestrator = PadelScraperOrchestrator(urls=urls)

# Optimized settings for speed
orchestrator.run(max_depth=2, max_pages=200)

print("\n" + "="*60)
print("✓ FAST SCRAPE COMPLETE!")
print("="*60)
print("\nCheck the data/ folder for your CSV file")
print("File format: padel_venues_YYYYMMDD_HHMMSS.csv")
