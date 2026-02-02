"""
Universal Web Scraper for Padel Venue Data
Deep scrapes any website URL for venue information
"""

import logging
import re
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse
from datetime import datetime
from bs4 import BeautifulSoup
from utils.helpers import get_soup, create_venue_dict, clean_text, extract_postcode, parse_court_count

logger = logging.getLogger(__name__)


class UniversalVenueScraper:
    """Universal scraper that can extract venue data from any website"""
    
    def __init__(self, base_url: str):
        """
        Initialize universal scraper
        
        Args:
            base_url: The main URL to scrape
        """
        self.base_url = base_url
        self.domain = urlparse(base_url).netloc
        self.venues = []
        self.visited_urls = set()
        
    def scrape(self, max_depth: int = 2, max_pages: int = 100) -> List[Dict[str, Any]]:
        """
        Deep scrape the website for venue data
        
        Args:
            max_depth: How many levels deep to follow links
            max_pages: Maximum number of pages to scrape
            
        Returns:
            List of venue dictionaries
        """
        logger.info(f"Starting universal scraper for {self.base_url}")
        logger.info(f"Max depth: {max_depth}, Max pages: {max_pages}")
        
        # Start with the base URL
        self._scrape_page(self.base_url, depth=0, max_depth=max_depth, max_pages=max_pages)
        
        logger.info(f"Found {len(self.venues)} venues from {self.base_url}")
        return self.venues
    
    def _scrape_page(self, url: str, depth: int, max_depth: int, max_pages: int):
        """
        Recursively scrape a page and follow relevant links
        
        Args:
            url: URL to scrape
            depth: Current depth level
            max_depth: Maximum depth to recurse
            max_pages: Maximum pages to visit
        """
        # Stop conditions
        if len(self.visited_urls) >= max_pages:
            logger.info(f"Reached maximum page limit ({max_pages})")
            return
        
        if depth > max_depth:
            return
        
        if url in self.visited_urls:
            return
        
        self.visited_urls.add(url)
        
        logger.info(f"Scraping (depth {depth}): {url}")
        
        # Get page content
        soup = get_soup(url)
        if not soup:
            logger.warning(f"Failed to fetch: {url}")
            return
        
        # Extract venues from this page
        page_venues = self._extract_venues_from_page(soup, url)
        if page_venues:
            self.venues.extend(page_venues)
            logger.info(f"  → Found {len(page_venues)} venues on this page")
        
        # Find and follow relevant links if we haven't reached max depth
        if depth < max_depth:
            links = self._find_relevant_links(soup, url)
            logger.info(f"  → Found {len(links)} relevant links to follow")
            
            for link in links[:20]:  # Limit links per page
                if len(self.visited_urls) >= max_pages:
                    break
                self._scrape_page(link, depth + 1, max_depth, max_pages)
    
    def _extract_venues_from_page(self, soup: BeautifulSoup, source_url: str) -> List[Dict[str, Any]]:
        """
        Extract venue information from a single page using intelligent pattern matching
        
        Args:
            soup: BeautifulSoup object of the page
            source_url: URL of the page being scraped
            
        Returns:
            List of venue dictionaries
        """
        venues = []
        
        # Strategy 1: Look for structured venue listings
        venue_candidates = self._find_venue_elements(soup)
        logger.debug(f"  Found {len(venue_candidates)} venue candidates")
        
        valid_count = 0
        rejected_count = 0
        for element in venue_candidates:
            venue_data = self._extract_venue_details(element, source_url)
            if venue_data:
                if self._is_valid_venue(venue_data):
                    venues.append(venue_data)
                    valid_count += 1
                else:
                    rejected_count += 1
                    logger.debug(f"  ❌ Rejected venue: {venue_data.get('venue_name', 'Unknown')}")
        
        logger.debug(f"  Strategy 1: {valid_count} valid, {rejected_count} rejected")
        
        # Strategy 2: Look for table-based layouts
        if not venues:
            table_venues = self._extract_from_tables(soup, source_url)
            logger.debug(f"  Strategy 2 (tables): Found {len(table_venues)} venues")
            venues.extend(table_venues)
        
        # Strategy 3: Look for list-based layouts
        if not venues:
            list_venues = self._extract_from_lists(soup, source_url)
            logger.debug(f"  Strategy 3 (lists): Found {len(list_venues)} venues")
            venues.extend(list_venues)
        
        return venues
    
    def _find_venue_elements(self, soup: BeautifulSoup) -> List:
        """
        Find HTML elements that likely contain venue information
        """
        candidates = []
        
        # Common patterns for venue containers
        patterns = [
            {'class': lambda x: x and any(term in str(x).lower() for term in ['venue', 'court', 'club', 'location', 'facility', 'centre-card', 'listing'])},
            {'class': lambda x: x and 'card' in str(x).lower() and 'nav' not in str(x).lower()},
            {'itemtype': lambda x: x and 'schema.org' in str(x).lower()},
            {'data-venue': True},
            {'data-location': True},
        ]
        
        for pattern in patterns:
            elements = soup.find_all(['div', 'article', 'section', 'li'], pattern)
            # Filter out navigation and header elements
            elements = [el for el in elements if el.find_parent(['nav', 'header', 'footer']) is None]
            candidates.extend(elements)
        
        # Also look for links that contain venue/court in URL (but not in navigation)
        links = soup.find_all('a', href=lambda x: x and any(term in x.lower() for term in ['venue', 'court', 'club', 'location', 'centre', 'center', 'padel-centres']))
        
        for link in links:
            # Skip if link is in navigation
            if link.find_parent(['nav', 'header', 'footer']):
                continue
            
            parent = link.find_parent(['div', 'article', 'section', 'li'])
            if parent and parent not in candidates:
                # Make sure it's not a huge container (like whole body)
                if len(parent.get_text()) < 5000:
                    candidates.append(parent)
        
        return candidates
    
    def _extract_venue_details(self, element, source_url: str) -> Optional[Dict[str, Any]]:
        """
        Extract detailed information from a venue element
        
        Args:
            element: BeautifulSoup element containing venue info
            source_url: Source URL for this data
            
        Returns:
            Dictionary with venue details or None
        """
        try:
            # Extract all text from the element
            text = element.get_text(' ', strip=True)
            
            # Find venue name - prioritize h1-h3 tags
            venue_name = None
            
            # Try h1-h3 first (most likely to be the main title)
            for tag_name in ['h1', 'h2', 'h3']:
                tag = element.find(tag_name)
                if tag:
                    name_text = clean_text(tag.get_text())
                    if name_text and len(name_text) > 3 and len(name_text) < 100:
                        # Skip if it contains common non-name words
                        if not any(word in name_text.lower() for word in ['facilities', 'courts:', 'outdoor', 'indoor', 'play at']):
                            venue_name = name_text
                            break
            
            # If no heading, try strong tags or first link
            if not venue_name:
                for tag in element.find_all(['strong', 'a', 'h4', 'h5']):
                    name_text = clean_text(tag.get_text())
                    if name_text and len(name_text) > 3 and len(name_text) < 100:
                        if not any(word in name_text.lower() for word in ['facilities', 'courts:', 'outdoor', 'indoor', 'booking', 'opening hours']):
                            venue_name = name_text
                            break
            
            if not venue_name:
                return None
            
            # Extract postcode using regex
            postcode = extract_postcode(text)
            
            # Extract address
            full_address = self._extract_address(element, text, postcode)
            
            # Extract court count
            court_info = parse_court_count(text)
            
            # Extract pricing information
            membership = self._extract_pricing(text, 'membership')
            pay_60 = self._extract_pricing(text, '60')
            pay_90 = self._extract_pricing(text, '90')
            
            # Find venue-specific URL
            venue_url = None
            link = element.find('a', href=True)
            if link:
                venue_url = urljoin(self.base_url, link['href'])
            
            # Determine operating status
            operating_status = self._determine_status(text)
            
            # Create venue dictionary
            venue = create_venue_dict(
                venue_name=venue_name,
                postcode=postcode or "",
                full_address=full_address,
                operating_status=operating_status,
                number_of_courts=court_info,
                membership_pricing=membership,
                pay_to_play_60min=pay_60,
                pay_to_play_90min=pay_90,
                website_url=venue_url or source_url,
                source=source_url
            )
            
            return venue
            
        except Exception as e:
            logger.debug(f"Error extracting venue details: {e}")
            return None
    
    def _determine_status(self, text: str) -> str:
        """
        Determine venue operating status from text
        """
        text_lower = text.lower()
        
        # Check for explicit status
        if 'closed' in text_lower:
            # Check if it's about opening hours vs venue being closed
            if 'opening hours' not in text_lower:
                return "Closed"
        
        if any(word in text_lower for word in ['coming soon', 'opening soon', 'under construction']):
            return "Opening Soon"
        
        # Look for positive indicators
        if any(word in text_lower for word in ['open', 'book now', 'booking system', 'opening hours:']):
            return "Open"
        
        # Default to Open if courts are mentioned
        return "Open"
    
    def _extract_from_tables(self, soup: BeautifulSoup, source_url: str) -> List[Dict[str, Any]]:
        """
        Extract venues from table-based layouts
        """
        venues = []
        tables = soup.find_all('table')
        
        for table in tables:
            rows = table.find_all('tr')
            
            # Skip header row
            for row in rows[1:]:
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 2:
                    text = ' '.join([cell.get_text(' ', strip=True) for cell in cells])
                    
                    # Look for venue indicators
                    if any(keyword in text.lower() for keyword in ['court', 'venue', 'club', 'padel']):
                        venue = self._extract_venue_from_text(text, source_url)
                        if venue:
                            venues.append(venue)
        
        return venues
    
    def _extract_from_lists(self, soup: BeautifulSoup, source_url: str) -> List[Dict[str, Any]]:
        """
        Extract venues from list-based layouts (ul, ol)
        """
        venues = []
        lists = soup.find_all(['ul', 'ol'])
        
        for lst in lists:
            items = lst.find_all('li', recursive=False)
            
            for item in items:
                text = item.get_text(' ', strip=True)
                
                # Check if this looks like a venue listing
                if any(keyword in text.lower() for keyword in ['court', 'venue', 'club', 'padel']) or extract_postcode(text):
                    venue = self._extract_venue_from_text(text, source_url, item)
                    if venue:
                        venues.append(venue)
        
        return venues
    
    def _extract_venue_from_text(self, text: str, source_url: str, element=None) -> Optional[Dict[str, Any]]:
        """
        Extract venue information from raw text
        """
        # Extract key information
        postcode = extract_postcode(text)
        if not postcode:
            return None
        
        # Try to find a name (usually at the start)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        venue_name = lines[0] if lines else "Unknown Venue"
        
        # Clean up name
        venue_name = clean_text(venue_name)
        if not venue_name or len(venue_name) < 3:
            return None
        
        # Extract other details
        court_info = parse_court_count(text)
        membership = self._extract_pricing(text, 'membership')
        pay_60 = self._extract_pricing(text, '60')
        pay_90 = self._extract_pricing(text, '90')
        
        # Get venue URL if available
        venue_url = source_url
        if element:
            link = element.find('a', href=True)
            if link:
                venue_url = urljoin(self.base_url, link['href'])
        
        operating_status = self._determine_status(text)
        
        venue = create_venue_dict(
            venue_name=venue_name,
            postcode=postcode,
            full_address=self._extract_address(element, text, postcode) if element else text[:200],
            operating_status=operating_status,
            number_of_courts=court_info,
            membership_pricing=membership,
            pay_to_play_60min=pay_60,
            pay_to_play_90min=pay_90,
            website_url=venue_url,
            source=source_url
        )
        
        return venue
    
    def _extract_address(self, element, text: str, postcode: Optional[str]) -> str:
        """
        Extract full address from element or text
        """
        # Look for address elements
        if element:
            # Try finding address tag or span with address class
            address_elem = element.find(['address', 'span', 'div', 'p'], class_=lambda x: x and 'address' in str(x).lower())
            if address_elem:
                addr_text = clean_text(address_elem.get_text(' ', strip=True))
                if addr_text and len(addr_text) > 10:
                    return addr_text
        
        # Extract from text - look for location pattern: "City, Postcode Region Area"
        if postcode:
            # Find text around postcode
            lines = text.split('\n')
            address_lines = []
            
            for i, line in enumerate(lines):
                line = line.strip()
                if postcode in line.upper():
                    # Get this line and surrounding lines
                    start = max(0, i - 2)
                    end = min(len(lines), i + 3)
                    address_lines = [l.strip() for l in lines[start:end] if l.strip()]
                    break
            
            if address_lines:
                # Clean and join
                address = ' '.join(address_lines)
                # Remove duplicates and clean
                parts = []
                seen = set()
                for part in address.split():
                    if part.upper() not in seen:
                        parts.append(part)
                        seen.add(part.upper())
                return clean_text(' '.join(parts)[:200])
        
        # Try to find city, region pattern
        regions = ['Greater Manchester', 'Greater London', 'West Midlands', 'South Yorkshire', 
                   'West Yorkshire', 'Merseyside', 'Tyne and Wear',
                   'Cheshire', 'Lancashire', 'Yorkshire', 'Kent', 'Essex', 'Sussex', 
                   'Hampshire', 'Berkshire', 'Buckinghamshire', 'Hertfordshire',
                   'North West', 'North East', 'South East', 'South West', 'East Midlands', 'West Midlands',
                   'East of England', 'London', 'Yorkshire and the Humber']
        
        for region in regions:
            if region in text:
                # Find context around region
                idx = text.find(region)
                start = max(0, idx - 100)
                end = min(len(text), idx + len(region) + 50)
                context = text[start:end]
                
                # Clean up
                context = clean_text(context)
                if postcode and postcode in context:
                    return context[:200]
        
        # Fallback: return first 200 chars with postcode
        if postcode and postcode in text:
            idx = text.index(postcode)
            start = max(0, idx - 50)
            end = min(len(text), idx + 100)
            return clean_text(text[start:end])
        
        # Last resort: return beginning of text
        return clean_text(text[:200])
    
    def _extract_pricing(self, text: str, price_type: str) -> str:
        """
        Extract pricing information from text
        """
        text_lower = text.lower()
        
        if price_type == 'membership':
            # Look for membership prices
            patterns = [
                r'membership[:\s]+£?(\d+)',
                r'member[:\s]+£?(\d+)',
                r'annual[:\s]+£?(\d+)',
            ]
        elif price_type == '60':
            patterns = [
                r'60\s*min[utes]*[:\s]+£?(\d+)',
                r'1\s*hour[:\s]+£?(\d+)',
                r'hourly[:\s]+£?(\d+)',
            ]
        else:  # 90 min
            patterns = [
                r'90\s*min[utes]*[:\s]+£?(\d+)',
                r'1\.5\s*hour[s]*[:\s]+£?(\d+)',
            ]
        
        for pattern in patterns:
            match = re.search(pattern, text_lower)
            if match:
                return f"£{match.group(1)}"
        
        # Look for generic price indicators
        if 'peak' in text_lower and '£' in text:
            peak_match = re.search(r'peak[:\s]+([£\d\s]+)', text_lower)
            if peak_match:
                return clean_text(peak_match.group(1))
        
        return ""
    
    def _is_valid_venue(self, venue_data: Dict[str, Any]) -> bool:
        """
        Check if extracted venue data is valid and complete enough
        """
        if not venue_data:
            return False
        
        venue_name = venue_data.get('venue_name', '')
        
        # Must have a name
        if not venue_name or venue_name == 'Unknown Venue':
            return False
        
        # Name should be reasonable length
        name_len = len(venue_name)
        if name_len < 3 or name_len > 200:
            return False
        
        # Skip EXACT navigation menu items (not substrings)
        skip_exact = [
            'court finder', 
            'join tpd', 
            'view dashboard', 
            'edit profile',
            'login',
            'sign up',
            'my account'
        ]
        name_lower = venue_name.lower()
        if name_lower in skip_exact:
            return False
        
        # Accept any venue with reasonable name length
        # No need for strict postcode/keyword requirements since we're using pattern matching
        return True
    
    def _find_relevant_links(self, soup: BeautifulSoup, current_url: str) -> List[str]:
        """
        Find links on the page that are likely to contain more venue information
        PRIORITIZE individual venue detail pages over listing pages
        """
        relevant_links = []
        detail_page_links = []  # Higher priority
        listing_page_links = []  # Lower priority
        
        # Keywords that indicate venue-related pages
        detail_keywords = ['padel-centres/', '/venue/', '/club/', '/location/', '/centre/', '/center/']
        listing_keywords = ['find', 'search', 'directory', 'courts', 'venues']
        
        all_links = soup.find_all('a', href=True)
        
        for link in all_links:
            href = link['href']
            full_url = urljoin(current_url, href)
            
            # Must be same domain
            if urlparse(full_url).netloc != self.domain:
                continue
            
            # Skip common non-venue pages
            if any(skip in full_url.lower() for skip in ['login', 'register', 'cart', 'checkout', 'account', 'privacy', 'terms', 'cookie', 'sign-up', 'business']):
                continue
            
            # Skip if already visited
            if full_url in self.visited_urls:
                continue
            
            link_text = link.get_text().lower()
            url_lower = full_url.lower()
            
            # PRIORITY 1: Individual venue detail pages (e.g., /padel-centres/venue-name)
            if any(keyword in url_lower for keyword in detail_keywords):
                detail_page_links.append(full_url)
            
            # PRIORITY 2: Listing/directory pages
            elif any(keyword in url_lower or keyword in link_text for keyword in listing_keywords):
                listing_page_links.append(full_url)
        
        # Return detail pages first, then listing pages
        return detail_page_links + listing_page_links
