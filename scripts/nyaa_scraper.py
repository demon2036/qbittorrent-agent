import asyncio
import sys
import re
from playwright.async_api import async_playwright

async def search_keyword(keyword):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(f"https://nyaa.si/?q={keyword}")
        await page.wait_for_selector(".torrent-list", timeout=60000)
        
        # Extract search results
        results = await page.query_selector_all(".torrent-list tbody tr")
        
        print("Category,Name,Details Link,Download Link,Magnet,Size,Date,Seeders,Leechers,Completed")

        for result in results:
            category_element = await result.query_selector("td:nth-child(1) a")
            category = await category_element.get_attribute("title") if category_element else ""

            name_element = await result.query_selector("td:nth-child(2) a:not([class*='comments'])")
            name = await name_element.inner_text() if name_element else ""
            details_link = await name_element.get_attribute("href") if name_element else ""
            details_link = f"https://nyaa.si{details_link}" if details_link else ""
            
            download_link_element = await result.query_selector("td:nth-child(3) a.fa-download")
            download_link = await download_link_element.get_attribute("href") if download_link_element else ""
            download_link = f"https://nyaa.si{download_link}" if download_link else ""

            magnet_element = await result.query_selector("td:nth-child(3) a.fa-magnet")
            magnet = await magnet_element.get_attribute("href") if magnet_element else ""

            size = await (await result.query_selector("td:nth-child(4)")).inner_text()
            date = await (await result.query_selector("td:nth-child(5)")).inner_text()
            seeders = await (await result.query_selector("td:nth-child(6)")).inner_text()
            leechers = await (await result.query_selector("td:nth-child(7)")).inner_text()
            completed = await (await result.query_selector("td:nth-child(8)")).inner_text()

            # Clean up the data
            name = name.replace(',', ';').strip()
            
            print(f'"{category}","{name}","{details_link}","{download_link}","{magnet}","{size}","{date}","{seeders}","{leechers}","{completed}"')

        await browser.close()

async def extract_hash(url):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(url)
        
        hash_element = await page.query_selector("div.panel-body kbd")
        if hash_element:
            hash_text = await hash_element.inner_text()
            print(f"Hash: {hash_text}")
        else:
            print("Hash not found.")
            
        await browser.close()

async def main():
    if len(sys.argv) < 2:
        print("Usage: python nyaa_scraper.py <keyword_to_search> or python nyaa_scraper.py <URL_to_extract_hash>")
        return

    arg = sys.argv[1]
    if arg.startswith("http"):
        await extract_hash(arg)
    else:
        await search_keyword(arg)

if __name__ == "__main__":
    asyncio.run(main())
