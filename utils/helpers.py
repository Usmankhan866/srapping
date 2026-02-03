"""
Utility functions for web scraping and data processing
"""

import time
import logging
import re
from typing import Optional, Dict, Any
import requests
from bs4 import BeautifulSoup

# Configuration
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
REQUEST_DELAY = 0.5  # Reduced from 2 to 0.5 seconds for faster scraping

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_soup(url: str, delay: int = REQUEST_DELAY) -> Optional[BeautifulSoup]:
    """
    Fetch a URL and return BeautifulSoup object
    
    Args:
        url: URL to fetch
        delay: Delay before request in seconds
        
    Returns:
        BeautifulSoup object or None if failed
    """
    try:
        time.sleep(delay)
        headers = {'User-Agent': USER_AGENT}
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        return BeautifulSoup(response.content, 'lxml')
    except Exception as e:
        logger.error(f"Error fetching {url}: {str(e)}")
        return None


def clean_text(text: str) -> str:
    """Clean and normalize text"""
    if not text:
        return ""
    return ' '.join(text.strip().split())


def extract_postcode(address: str) -> Optional[str]:
    """
    Extract UK postcode from address string
    
    UK postcode format: AA9A 9AA, A9A 9AA, A9 9AA, A99 9AA, AA9 9AA, AA99 9AA
    """
    if not address:
        return None
    
    # UK postcode regex pattern
    postcode_pattern = r'\b[A-Z]{1,2}\d{1,2}\s?\d[A-Z]{2}\b'
    match = re.search(postcode_pattern, address.upper())
    return match.group(0) if match else None


def extract_price(text: str) -> Optional[str]:
    """
    Extract price from text (£XX or £XX.XX format)
    """
    if not text:
        return None
    
    # Match £ followed by numbers and optional decimals
    price_pattern = r'£\s*(\d+(?:\.\d{2})?)'
    match = re.search(price_pattern, text)
    return f"£{match.group(1)}" if match else None


def normalize_venue_name(name: str) -> str:
    """
    Normalize venue name for comparison
    Remove common suffixes like Ltd, Limited, etc.
    """
    if not name:
        return ""
    
    name = clean_text(name)
    # Remove common business suffixes
    suffixes = ['Ltd', 'Limited', 'LLP', 'Ltd.', 'Limited.']
    for suffix in suffixes:
        name = re.sub(rf'\b{suffix}\b', '', name, flags=re.IGNORECASE)
    
    return clean_text(name)


def is_venue_open(status_text: str) -> str:
    """
    Determine if venue is open or opening soon
    
    Returns: 'Open', 'Opening Soon', or 'Unknown'
    """
    if not status_text:
        return "Unknown"
    
    status_lower = status_text.lower()
    
    if any(word in status_lower for word in ['open', 'operating', 'live', 'active']):
        if any(word in status_lower for word in ['soon', 'coming', 'opening']):
            return "Opening Soon"
        return "Open"
    elif any(word in status_lower for word in ['soon', 'coming', 'planned']):
        return "Opening Soon"
    
    return "Unknown"


def parse_court_count(text: str) -> str:
    """
    Extract number and type of courts from text
    Returns formatted string like "3 Outdoor" or "11 Indoor + 2 Outdoor + 0 Covered"
    """
    if not text:
        return ""
    
    text_lower = text.lower()
    
    # Initialize court counts
    indoor_count = None
    outdoor_count = None
    covered_count = None
    
    # Pattern 1: "11 Indoor" or "11 indoor courts" (number before type)
    indoor_match = re.search(r'(\d+)\s*indoor(?:\s+courts?)?', text_lower)
    if indoor_match:
        indoor_count = int(indoor_match.group(1))
    
    # Pattern 2: "Indoor: 11" or "Indoor 11" (type before number) - only if not found yet
    if indoor_count is None:
        indoor_match = re.search(r'indoor[:\s]+(\d+)', text_lower)
        if indoor_match:
            indoor_count = int(indoor_match.group(1))
    
    # Pattern 1: "2 Outdoor" or "2 outdoor courts" (number before type)
    outdoor_match = re.search(r'(\d+)\s*outdoor(?:\s+courts?)?', text_lower)
    if outdoor_match:
        outdoor_count = int(outdoor_match.group(1))
    
    # Pattern 2: "Outdoor: 2" or "Outdoor 2" (type before number) - only if not found yet
    if outdoor_count is None:
        outdoor_match = re.search(r'outdoor[:\s]+(\d+)', text_lower)
        if outdoor_match:
            outdoor_count = int(outdoor_match.group(1))
    
    # Pattern 1: "3 Covered" or "3 covered courts" (number before type)
    covered_match = re.search(r'(\d+)\s*covered(?:\s+courts?)?', text_lower)
    if covered_match:
        covered_count = int(covered_match.group(1))
    
    # Pattern 2: "Covered: 3" or "Covered 3" (type before number) - only if not found yet
    if covered_count is None:
        covered_match = re.search(r'covered[:\s]+(\d+)', text_lower)
        if covered_match:
            covered_count = int(covered_match.group(1))
    
    # Special case: Handle "Indoor: X Outdoor: Y" format more carefully
    # This prevents "Indoor: 5 Outdoor: 3" from being parsed as "5 Indoor + 5 Outdoor"
    if 'indoor:' in text_lower and 'outdoor:' in text_lower:
        # Re-extract with more specific patterns
        indoor_match = re.search(r'indoor:\s*(\d+)', text_lower)
        outdoor_match = re.search(r'outdoor:\s*(\d+)', text_lower)
        if indoor_match:
            indoor_count = int(indoor_match.group(1))
        if outdoor_match:
            outdoor_count = int(outdoor_match.group(1))
    
    # Build result string
    results = []
    
    if indoor_count is not None:
        results.append(f"{indoor_count} Indoor")
    if outdoor_count is not None:
        results.append(f"{outdoor_count} Outdoor")
    if covered_count is not None:
        results.append(f"{covered_count} Covered")
    
    if results:
        return " + ".join(results)
    
    # Fallback: look for just numbers with "courts"
    simple_pattern = r'(\d+)\s*(?:padel\s*)?courts?'
    match = re.search(simple_pattern, text_lower)
    if match:
        return match.group(1)
    
    return ""


def create_venue_dict(
    venue_name: str,
    postcode: str = "",
    full_address: str = "",
    operating_status: str = "Unknown",
    number_of_courts: str = "",
    membership_pricing: str = "",
    pay_to_play_60min: str = "",
    pay_to_play_90min: str = "",
    website_url: str = "",
    source: str = "",
    is_new: bool = False
) -> Dict[str, Any]:
    """
    Create standardized venue dictionary
    """
    from datetime import datetime
    
    # Use "Not Listed" for empty pricing fields to make it clear data was checked but not found
    membership_pricing = membership_pricing if membership_pricing else "Not Listed"
    pay_to_play_60min = pay_to_play_60min if pay_to_play_60min else "Not Listed"
    pay_to_play_90min = pay_to_play_90min if pay_to_play_90min else "Not Listed"
    
    return {
        'venue_name': clean_text(venue_name),
        'postcode': postcode,
        'full_address': clean_text(full_address),
        'operating_status': operating_status,
        'number_of_courts': number_of_courts,
        'membership_pricing': membership_pricing,
        'pay_to_play_60min': pay_to_play_60min,
        'pay_to_play_90min': pay_to_play_90min,
        'website_url': website_url,
        'source': source,
        'last_updated': datetime.now().strftime('%m/%d/%Y %H:%M'),
        'is_new_venue': is_new
    }


def rate_limit_handler(func):
    """
    Decorator to handle rate limiting
    """
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                logger.warning("Rate limited. Waiting 60 seconds...")
                time.sleep(60)
                return func(*args, **kwargs)
            raise
    return wrapper
