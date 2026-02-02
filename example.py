"""
Example script showing how to use the Universal Padel Venue Scraper
All results are saved to CSV files in the data/ folder
"""

from main import PadelScraperOrchestrator

# Example 1: Interactive mode (prompts for URLs)
def example_interactive():
    """Run scraper in interactive mode"""
    orchestrator = PadelScraperOrchestrator()
    orchestrator.run()


# Example 2: Pre-defined URLs
def example_predefined_urls():
    """Run scraper with pre-defined URLs"""
    urls = [
        "https://www.thepadeldirectory.co.uk/find-padel-courts",
        "https://www.ltapadel.org.uk/play/find-a-padel-court/",
    ]
    
    orchestrator = PadelScraperOrchestrator(urls=urls)
    orchestrator.run(max_depth=2, max_pages=100)


# Example 3: Single URL with deep scraping
def example_deep_scrape():
    """Run deep scrape on a single URL"""
    orchestrator = PadelScraperOrchestrator(
        urls=["https://www.thepadeldirectory.co.uk/find-padel-courts"]
    )
    orchestrator.run(
        max_depth=3,    # Go 3 levels deep
        max_pages=200   # Scrape up to 200 pages
    )


# Example 4: Multiple URLs
def example_multiple_urls():
    """Scrape multiple websites"""
    urls = [
        "https://www.thepadeldirectory.co.uk/find-padel-courts",
        "https://www.ltapadel.org.uk/play/find-a-padel-court/",
        "https://www.trustpadel.co.uk/venues",
    ]
    
    orchestrator = PadelScraperOrchestrator(urls=urls)
    orchestrator.run()


# Example 5: Quick scrape (shallow, limited pages)
def example_quick_scrape():
    """Quick scrape with limited depth and pages"""
    orchestrator = PadelScraperOrchestrator(
        urls=["https://www.thepadeldirectory.co.uk/find-padel-courts"]
    )
    orchestrator.run(
        max_depth=1,    # Only scrape main page + immediate links
        max_pages=20    # Limit to 20 pages
    )


if __name__ == "__main__":
    print("\nUniversal Padel Venue Scraper - Examples\n")
    print("1. Interactive mode (prompts for URLs)")
    print("2. Pre-defined URLs")
    print("3. Deep scrape (single URL)")
    print("4. Multiple URLs")
    print("5. Quick scrape (shallow)")
    
    choice = input("\nSelect example (1-5): ").strip()
    
    examples = {
        "1": example_interactive,
        "2": example_predefined_urls,
        "3": example_deep_scrape,
        "4": example_multiple_urls,
        "5": example_quick_scrape,
    }
    
    if choice in examples:
        examples[choice]()
    else:
        print("Invalid choice. Running interactive mode...")
        example_interactive()
