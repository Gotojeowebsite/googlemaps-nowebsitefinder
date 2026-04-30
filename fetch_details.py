import asyncio
import json
from playwright.async_api import async_playwright

async def scrape_maps():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        print("Navigating to URL...")
        await page.goto("https://www.google.com/maps/place/B%26V+fence+company/@31.0607941,-105.3649468,6z/data=!4m6!3m5!1s0x8640dd55b2574ea5:0x60da41406d544ab1!8m2!3d31.1689103!4d-100.0768425!16s%2Fg%2F11r12sj4df")
        
        try:
            await page.wait_for_selector('button:has-text("See photos")', timeout=10000)
            await page.click('button:has-text("See photos")')
            await asyncio.sleep(4)
        except: pass
        
        print("\n--- IMAGES ---")
        # Scroll the photo pane to load more images
        try:
            pane = page.locator('.m6QErb.DxyBCb.kA9KIf.dS8AEf.ecceSd').first
            for _ in range(5):
                await pane.evaluate('node => node.scrollBy(0, 1000)')
                await asyncio.sleep(1)
        except: pass

        images = await page.locator('.U39Pmb').all()
        urls = []
        for img in images:
            style = await img.get_attribute('style')
            if style and 'background-image' in style:
                url = style.split('url("')[1].split('")')[0]
                urls.append(url)
                
        # Also look for regular img tags if background images fail
        if not urls:
            imgs = await page.locator('img').all()
            for img in imgs:
                src = await img.get_attribute('src')
                if src and 'googleusercontent.com' in src:
                    urls.append(src)

        print(json.dumps(urls, indent=2))
        await browser.close()

if __name__ == "__main__":
    asyncio.run(scrape_maps())
