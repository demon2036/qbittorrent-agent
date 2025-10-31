import asyncio
import sys
import re
from playwright.async_api import async_playwright

async def search_keyword(keyword):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto("http://miobt.com/")
        
        # Bypass captcha
        await page.click(".captcha-clickable")
        await page.wait_for_load_state("networkidle")
        
        # Perform search
        await page.fill("#topsearch", keyword)
        await page.click("a[onclick='doSearch();return false;']")
        await page.wait_for_load_state("networkidle")
        
        # Extract search results
        results = await page.query_selector_all("#data_list tr")
        
        print("Number,Publish Time,Title,Size,Uploader,Link")

        for i, result in enumerate(results):
            publish_time = await (await result.query_selector("td:nth-child(1)")).inner_text()
            title_element = await result.query_selector("td:nth-child(3) a")
            title = await title_element.inner_text()
            link = await title_element.get_attribute("href")
            
            size = await (await result.query_selector("td:nth-child(4)")).inner_text()
            uploader_element = await result.query_selector("td:nth-child(5) a")
            uploader = await uploader_element.inner_text() if uploader_element else ""
            
            # Clean up the data
            title = title.replace(',', ';')
            publish_time = publish_time.strip()

            print(f"{i+1},{publish_time},'{title}',{size},{uploader},http://miobt.com/{link}")
            
        await browser.close()

async def extract_hash(url):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(url)
        
        # Bypass captcha
        await page.click(".captcha-clickable")
        await page.wait_for_url("**/show-**")

        content = await page.content()
        match = re.search(r"Config\['hash_id'\] = \"([a-f0-9]{40})\";", content)
        if match:
            print(f"Hash: {match.group(1)}")
        else:
            print("Hash not found.")
            
        await browser.close()

async def main():
    if len(sys.argv) < 2:
        print("Usage: python scraper.py <keyword_to_search> or python scraper.py <URL_to_extract_hash>")
        return

    arg = sys.argv[1]
    if arg.startswith("http"):
        await extract_hash(arg)
    else:
        await search_keyword(arg)

if __name__ == "__main__":
    asyncio.run(main())