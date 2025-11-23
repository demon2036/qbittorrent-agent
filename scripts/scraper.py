import asyncio
import sys
import re
import json
from playwright.async_api import async_playwright

CACHE_FILE = "/tmp/miobt_search_cache.json"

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

        cache_data = {}
        print(f"\n【MioBT】搜索结果：'{keyword}' (共 {len(results)} 条)")
        print(f"缓存文件: {CACHE_FILE}")
        print("="*80)

        for idx, result in enumerate(results, start=1):
            publish_time = await (await result.query_selector("td:nth-child(1)")).inner_text()
            title_element = await result.query_selector("td:nth-child(3) a")
            title = await title_element.inner_text()
            link = await title_element.get_attribute("href")
            full_link = f"http://miobt.com/{link}" if link else ""

            size = await (await result.query_selector("td:nth-child(4)")).inner_text()
            uploader_element = await result.query_selector("td:nth-child(5) a")
            uploader = await uploader_element.inner_text() if uploader_element else ""

            # Save to cache
            cache_data[str(idx)] = {
                "title": title.strip(),
                "link": full_link,
                "size": size.strip(),
                "publish_time": publish_time.strip(),
                "uploader": uploader.strip()
            }

            # Print formatted result
            print(f"[MioBT-{idx}] {title.strip()}")
            print(f"    发布: {publish_time.strip()} | 大小: {size.strip()}")
            if uploader:
                print(f"    上传者: {uploader.strip()}")
            print(f"    链接: {full_link}")
            print()

        # Save cache to file
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)

        print("="*80)
        print(f"✓ 已保存 {len(cache_data)} 条 MioBT 搜索结果到缓存")
        print(f"提示: 使用 'python scripts/scraper.py <编号>' 提取 MioBT 资源的 hash")
        print(f"示例: python scripts/scraper.py 1")
        print()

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
        print("Usage:")
        print("  搜索: python scraper.py <keyword>")
        print("  提取hash (URL): python scraper.py <URL>")
        print("  提取hash (编号): python scraper.py <number>")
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
            url = entry["link"]
            print(f"\n【从 MioBT 缓存提取】")
            print(f"[MioBT-{arg}] {entry['title']}")
            print(f"大小: {entry['size']} | 发布: {entry['publish_time']}")
            print(f"正在提取 hash...\n")
            await extract_hash(url)

        except FileNotFoundError:
            print(f"错误: 未找到缓存文件。请先执行搜索操作。")
            print(f"示例: python {sys.argv[0]} '海贼王'")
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