"""
Universal Padel Venue Scraper
Takes any website URL as input and deep scrapes all venue details
Outputs data to CSV file only
"""

import logging
import sys
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd

# Add parent directory to path
sys.path.insert(0, '.')

from scrapers.universal_scraper import UniversalVenueScraper
from utils.helpers import normalize_venue_name

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class PadelScraperOrchestrator:
    """Orchestrates universal web scraping operations"""
    
    def __init__(self, urls: List[str] = None):
        """
        Initialize orchestrator with URLs to scrape
        
        Args:
            urls: List of website URLs to scrape. If None, will prompt user.
        """
        self.all_venues = []
        self.target_urls = urls or []
    
    def run(self, max_depth: int = 2, max_pages: int = 100):
        """
        Run universal scraper on all provided URLs
        
        Args:
            max_depth: How many levels deep to follow links (default: 2)
            max_pages: Maximum pages to scrape per URL (default: 100)
        """
        logger.info("="*50)
        logger.info("Starting Universal Padel Venue Scraper")
        logger.info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("="*50)
        
        # Get URLs if not provided
        if not self.target_urls:
            self._get_urls_from_user()
        
        # Run scrapers for each URL
        self._run_scrapers(max_depth=max_depth, max_pages=max_pages)
        
        # Deduplicate venues
        self._deduplicate_venues()
        
        # Save to CSV
        self._save_to_csv()
        
        # Print summary
        self._print_summary()
        
        logger.info("="*50)
        logger.info("Scraping completed successfully")
        logger.info("="*50)
    
    def _get_urls_from_user(self):
        """
        Prompt user for URLs to scrape
        """
        print("\n" + "="*50)
        print("UNIVERSAL PADEL VENUE SCRAPER")
        print("="*50)
        print("\nEnter the website URLs to scrape (one per line).")
        print("Press Enter twice when done.\n")
        
        urls = []
        while True:
            url = input("URL: ").strip()
            if not url:
                if urls:
                    break
                else:
                    print("Please enter at least one URL.")
                    continue
            urls.append(url)
        
        self.target_urls = urls
        logger.info(f"Will scrape {len(urls)} URL(s): {urls}")
    
    def _run_scrapers(self, max_depth: int = 2, max_pages: int = 100):
        """
        Run universal scraper for each URL
        
        Args:
            max_depth: How many levels deep to follow links
            max_pages: Maximum pages to scrape per URL
        """
        all_scraped_venues = []
        
        for url in self.target_urls:
            try:
                logger.info(f"\n{'='*50}")
                logger.info(f"Scraping: {url}")
                logger.info(f"{'='*50}")
                
                scraper = UniversalVenueScraper(url)
                venues = scraper.scrape(max_depth=max_depth, max_pages=max_pages)
                
                all_scraped_venues.extend(venues)
                logger.info(f"✓ Completed {url}: {len(venues)} venues found")
                
            except Exception as e:
                logger.error(f"✗ Failed to scrape {url}: {str(e)}")
                import traceback
                logger.error(traceback.format_exc())
                continue
        
        self.all_venues = all_scraped_venues
        logger.info(f"\nTotal venues scraped from all sources: {len(self.all_venues)}")
    
    def _deduplicate_venues(self):
        """
        Remove duplicate venues based on normalized venue name
        Keeps the most complete record for each venue
        """
        logger.info("Deduplicating venues...")
        
        if not self.all_venues:
            return
        
        # Create DataFrame for easier deduplication
        df = pd.DataFrame(self.all_venues)
        
        # Add normalized name for comparison
        df['normalized_name'] = df['venue_name'].apply(normalize_venue_name)
        
        # Count fields with data for each venue
        df['completeness'] = df.apply(
            lambda row: sum(1 for val in row.values if val and str(val).strip()),
            axis=1
        )
        
        # Sort by completeness (descending) and keep first occurrence
        df = df.sort_values('completeness', ascending=False)
        df = df.drop_duplicates(subset='normalized_name', keep='first')
        
        # Remove helper columns
        df = df.drop(columns=['normalized_name', 'completeness'])
        
        # Convert back to list of dicts
        self.all_venues = df.to_dict('records')
        
        logger.info(f"After deduplication: {len(self.all_venues)} unique venues")
    
    def _save_to_csv(self):
        """Save scraped data to local CSV file as backup"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'data/padel_venues_{timestamp}.csv'
            
            df = pd.DataFrame(self.all_venues)
            # Fix character encoding issue by explicitly setting UTF-8
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            
            logger.info(f"Data saved to {filename}")
        except Exception as e:
            logger.error(f"Failed to save CSV: {str(e)}")
    
    def _print_summary(self):
        """Print summary statistics"""
        if not self.all_venues:
            logger.warning("No venues found")
            return
        
        df = pd.DataFrame(self.all_venues)
        
        print("\n" + "="*50)
        print("SCRAPING SUMMARY")
        print("="*50)
        print(f"Total Venues: {len(df)}")
        print(f"New Venues: {len(df[df.get('is_new_venue', False) == True])}")
        print(f"\nBy Status:")
        print(df['operating_status'].value_counts().to_string())
        print(f"\nBy Source:")
        print(df['source'].value_counts().to_string())
        print(f"\nVenues with Pricing Data: {len(df[df['pay_to_play_60min'].notna() | df['membership_pricing'].notna()])}")
        print(f"Venues with Court Count: {len(df[df['number_of_courts'].notna()])}")
        print("="*50 + "\n")


def main():
    """Main entry point"""
    try:
        orchestrator = PadelScraperOrchestrator()
        orchestrator.run()
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
