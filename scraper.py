import asyncio
import random
import csv
import re
from playwright.async_api import async_playwright

# Configuration
NICHES = [
    "roofers", "electricians", "landscaping", "tree service", "painters",
    "hvac", "masonry", "fencing contractors", "cleaning services", "handyman",
    "pest control", "drywall contractors", "flooring contractors"
]
LOCATION = "Bellaire, Texas"
SEARCH_QUERY = f"{random.choice(NICHES)} near {LOCATION}"
BASE_URL = f"https://www.google.com/maps/search/{SEARCH_QUERY.replace(' ', '+')}"
OUTPUT_FILE = "results.csv"
TARGET_RESULTS = 10

async def scrape_google_maps():
    async with async_playwright() as p:
        # Launch browser - headless=False helps see it working, but set True for automation
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        print(f"Navigating to: {BASE_URL}")
        await page.goto(BASE_URL)
        
        # Wait for results to load
        try:
            await page.wait_for_selector('div[role="feed"]', timeout=10000)
        except:
            print("Could not find results sidebar. Google might have blocked the request or changed UI.")
            await browser.close()
            return

        data = []
        processed_listings = set()
        results_sidebar = page.locator('div[role="feed"]')
        last_height = await results_sidebar.evaluate("node => node.scrollHeight")
        
        print(f"Looking for {TARGET_RESULTS} businesses without websites...")
        
        while len(data) < TARGET_RESULTS:
            # Find all result cards currently loaded
            listings = await page.locator('div[role="feed"] > div > div[role="article"]').all()
            
            for listing in listings:
                if len(data) >= TARGET_RESULTS:
                    break
                    
                try:
                    # Use aria-label as a unique identifier for the listing
                    label = await listing.get_attribute("aria-label")
                    if not label or label in processed_listings:
                        continue
                        
                    processed_listings.add(label)
                    
                    # Human-like delay between clicking businesses
                    wait_time = random.uniform(3, 7)
                    print(f"\nChecking '{label}'... waiting {wait_time:.1f}s")
                    await asyncio.sleep(wait_time)

                    # Click the listing to open details
                    await listing.click()
                    
                    # Wait for detail pane to update
                    await asyncio.sleep(2.5)
                    
                    # Check for website
                    website_btn = page.locator('a[data-item-id="authority"]')
                    has_website = await website_btn.count() > 0
                    
                    if not has_website:
                        print(f"Found business without website! Extracting info...")
                        
                        # Extract Name
                        name = await page.locator('h1.DUwDvf').inner_text() or label
                        
                        # Extract Address
                        address = "N/A"
                        address_btn = page.locator('button[data-item-id^="address"]')
                        if await address_btn.count() > 0:
                            address = await address_btn.first.get_attribute("aria-label")
                            address = address.replace("Address: ", "") if address else "N/A"

                        # Extract Phone
                        phone = "N/A"
                        phone_btn = page.locator('button[data-item-id^="phone:tel"]')
                        if await phone_btn.count() > 0:
                            phone = await phone_btn.first.get_attribute("aria-label")
                            phone = phone.replace("Phone: ", "") if phone else "N/A"

                        # Extract Rating and Reviews
                        rating = "N/A"
                        reviews = "N/A"
                        try:
                            # Look for span containing 'stars' in aria-label
                            stars_el = page.locator('span[aria-label*="stars"]')
                            if await stars_el.count() > 0:
                                aria_label_stars = await stars_el.first.get_attribute("aria-label")
                                if aria_label_stars:
                                    # Example: "4.5 stars 12 Reviews"
                                    rating_match = re.search(r"([\d\.]+)\s*stars", aria_label_stars)
                                    if rating_match:
                                        rating = rating_match.group(1)
                                    review_match = re.search(r"([\d,]+)\s*Reviews?", aria_label_stars, re.IGNORECASE)
                                    if review_match:
                                        reviews = review_match.group(1)
                        except Exception:
                            pass

                        # Extract Photos Info (heuristic)
                        photo_buttons = page.locator('button[aria-label*="photo" i], button:has-text("Photos"), div[aria-label*="photo" i]')
                        has_photos = "Yes" if await photo_buttons.count() > 0 else "Unknown/No"

                        data.append({
                            "Name": name,
                            "Address": address,
                            "Phone": phone,
                            "Rating": rating,
                            "Reviews": reviews,
                            "Has Photos": has_photos
                        })
                        print(f"Saved: {name} | Rating: {rating} | Reviews: {reviews} | Photos: {has_photos}")
                        print(f"Progress: {len(data)} / {TARGET_RESULTS} collected.")
                    else:
                        print(f"Skipping (has website)")

                except Exception as e:
                    print(f"Error processing listing: {e}")
                    continue

            if len(data) >= TARGET_RESULTS:
                break
                
            # If we need more listings, scroll down to load more
            print("\nScrolling to load more results...")
            
            # Scroll the last listing into view if possible, then scroll the div more
            if len(listings) > 0:
                try:
                    await listings[-1].scroll_into_view_if_needed()
                except:
                    pass
            
            await results_sidebar.evaluate("node => node.scrollBy(0, 800)")
            await asyncio.sleep(random.uniform(2, 4))
            
            # Check if we've reached the bottom
            new_height = await results_sidebar.evaluate("node => node.scrollHeight")
            if new_height == last_height:
                print("Reached the end of the list or no more results loading.")
                break
            last_height = new_height

        # Save to CSV
        if data:
            keys = data[0].keys()
            with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
                dict_writer = csv.DictWriter(f, fieldnames=keys)
                dict_writer.writeheader()
                dict_writer.writerows(data)
            print(f"\nSuccessfully saved {len(data)} businesses to {OUTPUT_FILE}")
        else:
            print("\nNo businesses without websites found.")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(scrape_google_maps())
