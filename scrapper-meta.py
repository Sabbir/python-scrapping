import asyncio
from pyppeteer import launch

async def scrape_product(url):
    # Launch a headless browser
    browser = await launch(headless=True)
    page = await browser.newPage()

    # Navigate to the product page
    await page.goto(url)

    # Wait for the page to load
    await page.waitForSelector(".product-name")

    # Extract the product data
    product_name = await page.querySelectorEval(".product-name", "el => el.textContent")
    product_price = await page.querySelectorEval(".price", "el => el.textContent")

    print("Product Name:", product_name)
    print("Product Price:", product_price)

    # Close the browser
    await browser.close()

# Run the scraper
url = "https://www.millenniumlighting.com/product/2262"
asyncio.get_event_loop().run_until_complete(scrape_product(url))