"""
Quick test of improved scraper
"""
from main import PadelScraperOrchestrator

# Test with The Padel Directory
urls = ["https://www.thepadeldirectory.co.uk/find-padel-courts"]

print("Testing improved scraper...")
print("URL:", urls[0])
print("\nStarting scrape (limited to 5 pages for quick test)...\n")

orchestrator = PadelScraperOrchestrator(urls=urls)
orchestrator.run(max_depth=2, max_pages=5)

print("\n✓ Test complete! Check the CSV file in data/ folder")
