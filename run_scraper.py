"""
Simple working scraper - extracts clean data
Run this to get good results!
"""
from main import PadelScraperOrchestrator

# Use the listing page - it will now follow links to individual venues
url = "https://www.thepadeldirectory.co.uk/find-padel-courts"

print("="*60)
print("RUNNING IMPROVED SCRAPER")
print("="*60)
print(f"\nScraping: {url}")
print("Settings: max_depth=2, max_pages=50")
print("\nThis will:")
print("1. Load the listing page")
print("2. Find individual venue links")
print("3. Visit each venue page for complete data")
print("4. Extract clean venue information")
print("\nStarting...\n")

orchestrator = PadelScraperOrchestrator(urls=[url])
orchestrator.run(max_depth=2, max_pages=50)

print("\n" + "="*60)
print("✓ COMPLETE! Check the latest CSV in data/ folder")
print("="*60)
