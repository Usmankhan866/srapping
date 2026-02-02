# Scraper Issues Fixed - February 3, 2026

## Issues Identified and Resolved

### 1. ✅ Date Format Issue (Windows Compatibility)
**Problem:** CSV file was empty due to Windows incompatible date format
**Location:** `utils/helpers.py` line 197
**Fix:** Changed from `'%-m/%-d/%Y %-H:%M'` to `'%m/%d/%Y %H:%M'`
**Impact:** Scraper now works on Windows systems

### 2. ✅ Address Too Long
**Problem:** Address field captured excessive text including booking info, court details, etc.
**Example Before:**
```
Pure Padel Stockport Greater Manchester SK10 4NL Book Online Played this court? Court completed No items found. Courts: Outdoor × Covered Indoor 5 Singles ✓ Play at Booking system: Playtomic Opening H
```

**Example After:**
```
Manchester, SK10 4NL
```

**Location:** `scrapers/universal_scraper.py` - `_extract_address()` method
**Fix:** Rewrote address extraction to:
- Focus on city/town name before postcode
- Include postcode and region only
- Filter out common non-address words (book, online, played, court, etc.)
- Stop at content delimiters

### 3. ✅ Pricing Not Captured Correctly
**Problem:** Pricing showed "££" placeholder instead of actual pricing format
**Example Before:** Empty or "££"
**Example After:** `"Peak: ££ / Off-Peak: ££"`

**Location:** `scrapers/universal_scraper.py` - `_extract_pricing()` method
**Fix:** 
- Extract pricing section from text first
- Pattern match for "Peak: ££ / Off-Peak: ££" format
- Preserve original £ symbols from website
- Handle both symbolic (££) and numeric (£25) pricing
- Separate membership pricing from pay-to-play pricing

### 4. ✅ Operating Status Accuracy
**Problem:** Status determination wasn't accurate enough
**Location:** `scrapers/universal_scraper.py` - `_determine_status()` method
**Fix:** Improved logic to:
- Prioritize strong "Open" indicators (booking system, book online, playtomic)
- Distinguish between "permanently closed" vs opening hours showing "Closed"
- Detect "Opening Soon" patterns
- Check for opening hours patterns (HH:MM - HH:MM)
- Default to "Open" when courts and facilities are listed

## Test Results

**Pure Padel Stockport Example:**
```csv
venue_name: Pure Padel Stockport
postcode: SK10 4NL
full_address: Manchester, SK10 4NL
operating_status: Open
number_of_courts: 5 Indoor
membership_pricing: (empty - none listed)
pay_to_play_60min: Peak: ££ / Off-Peak: ££
pay_to_play_90min: Peak: ££ / Off-Peak: ££
website_url: https://www.thepadeldirectory.co.uk/play-padel-in/stockport
```

## Files Modified
1. `utils/helpers.py` - Fixed date format (line 197)
2. `scrapers/universal_scraper.py`:
   - `_extract_address()` - Complete rewrite for clean addresses
   - `_extract_pricing()` - Enhanced pricing pattern matching
   - `_determine_status()` - Improved status detection logic

## Testing
Run `python quick_test.py` to verify all fixes are working correctly.
The scraper now produces clean, accurate data in CSV format.
