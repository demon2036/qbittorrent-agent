import asyncio
import sys
import re
import json
from playwright.async_api import async_playwright

CACHE_FILE = "/tmp/nyaa_search_cache.json"

async def search_keyword(keyword):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(f"https://nyaa.si/?q={keyword}")
        await page.wait_for_selector(".torrent-list", timeout=60000)

        # Extract search results
        results = await page.query_selector_all(".torrent-list tbody tr")

        cache_data = {}
        print(f"\n【Nyaa】搜索结果：'{keyword}' (共 {len(results)} 条)")
        print(f"缓存文件: {CACHE_FILE}")
        print("="*80)

        for idx, result in enumerate(results, start=1):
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

            # Save to cache
            cache_data[str(idx)] = {
                "name": name.strip(),
                "category": category,
                "details_link": details_link,
                "download_link": download_link,
                "magnet": magnet,
                "size": size.strip(),
                "date": date.strip(),
                "seeders": seeders.strip(),
                "leechers": leechers.strip(),
                "completed": completed.strip()
            }

            # Print formatted result
            print(f"[Nyaa-{idx}] {name.strip()}")
            print(f"    分类: {category} | 大小: {size.strip()} | 发布: {date.strip()}")
            print(f"    做种: {seeders.strip()} | 下载: {leechers.strip()} | 完成: {completed.strip()}")
            print(f"    详情: {details_link}")
            print()

        # Save cache to file
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)

        print("="*80)
        print(f"✓ 已保存 {len(cache_data)} 条 Nyaa 搜索结果到缓存")
        print(f"提示: 使用 'python scripts/nyaa_scraper.py <编号>' 提取 Nyaa 资源的 hash")
        print(f"示例: python scripts/nyaa_scraper.py 1")
        print()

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
        print("Usage:")
        print("  搜索: python nyaa_scraper.py <keyword>")
        print("  提取hash (URL): python nyaa_scraper.py <URL>")
        print("  提取hash (编号): python nyaa_scraper.py <number>")
        return

    arg = sys.argv[1]

    # Check if input is a number (index)
    if arg.isdigit():
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                cache_data = json.load(f)

            if arg not in cache_data:
                print(f"错误: 编号 {arg} 不存在。请先执行搜索。")
                print(f"可用编号: 1-{len(cache_data)}")
                return

            entry = cache_data[arg]
            url = entry["details_link"]
            print(f"\n【从 Nyaa 缓存提取】")
            print(f"[Nyaa-{arg}] {entry['name']}")
            print(f"大小: {entry['size']} | 做种: {entry['seeders']}")
            print(f"正在提取 hash...\n")
            await extract_hash(url)

        except FileNotFoundError:
            print(f"错误: 未找到缓存文件。请先执行搜索操作。")
            print(f"示例: python {sys.argv[0]} 'One Piece'")
        except json.JSONDecodeError:
            print("错误: 缓存文件格式错误。")

    # Check if input is a URL
    elif arg.startswith("http"):
        await extract_hash(arg)

    # Otherwise treat as keyword search
    else:
        await search_keyword(arg)

if __name__ == "__main__":
    asyncio.run(main())
