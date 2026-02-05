import csv
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

wait_time=10
# Selenium automatically finds ChromeDriver in PATH
chrome_binary_location = "C:\\Users\\PC\\Downloads\\soft\\chrome-win64\\chrome.exe"

def display_product_data(product_data):
    """
    Displays scraped product data in a readable format.
    """
    if not product_data:
        print("No product data available.")
        return

    print("\n" + "="*50)
    print("MILLENNIUM LIGHTING PRODUCT DATA")
    print("="*50)

    for key, value in product_data.items():
        if key == 'related_products':
            print(f"\nRelated Products:")
            for i, product in enumerate(value, 1):
                print(f"  {i}. {product}")
        elif key not in ['scraped_url', 'scraped_date', 'page_load_time']:
            display_key = key.replace('_', ' ').title()
            print(f"{display_key}: {value}")

    print(f"\nScraped from: {product_data.get('scraped_url')}")
    print(f"Scraped on: {product_data.get('scraped_date')}")
    print("="*50)

def save_to_csv(product_data, filename='millennium_product_selenium.csv'):
    """
    Saves scraped data to a CSV file.
    """
    if not product_data:
        print("No data to save.")
        return

    try:
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            # Flatten related_products list for CSV
            flat_data = product_data.copy()
            if 'related_products' in flat_data:
                flat_data['related_products'] = ', '.join(flat_data['related_products'])

            fieldnames = list(flat_data.keys())
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()
            writer.writerow(flat_data)

        print(f"\n✅ Data saved to {filename}")

    except Exception as e:
        print(f"Error saving to CSV: {e}")

options = Options()
options.binary_location = chrome_binary_location
options.add_argument("--headless")
driver = webdriver.Chrome(options=options)
driver.get('https://www.millenniumlighting.com/product/2262')
print(f"Loading page:.....")
wait = WebDriverWait(driver, wait_time)
wait.until(
    EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Product #:')]"))
)
print("Page loaded successfully.")

product_data = {}

# Get the page source and scrape data
page_text = driver.find_element(By.TAG_NAME, "body").text
lines = page_text.strip().split('\n')

# Parse product information from text lines
for line in lines:
    line = line.strip()
    if 'Product #:' in line:
        product_data['product_number'] = line.replace('Product #:', '').strip()
    elif 'Category:' in line:
        product_data['category'] = line.replace('Category:', '').strip()
    elif 'Width:' in line:
        product_data['width'] = line.replace('Width:', '').strip()
    elif 'Height:' in line:
        product_data['height'] = line.replace('Height:', '').strip()
    elif 'Wattage:' in line:
        product_data['wattage'] = line.replace('Wattage:', '').strip()
    elif 'Bulb(s):' in line:
        product_data['bulbs'] = line.replace('Bulb(s):', '').strip()
    elif 'Glass:' in line:
        product_data['glass'] = line.replace('Glass:', '').strip()
    elif 'Finish:' in line:
        product_data['finish'] = line.replace('Finish:', '').strip()
    elif 'Family:' in line:
        product_data['family'] = line.replace('Family:', '').strip()

# Find related products (codes like "1473-RBZ")
# Look for patterns that likely indicate product codes
related_products = []
for line in lines:
    line = line.strip()
    if '-' in line and len(line) < 20 and line != product_data.get('product_number'):
        # Very basic filter for product codes
        related_products.append(line)

# Filter out common non-product items seen in the sample
non_product_items = {'Download', 'Spec Sheet:', 'Related Lighting', 'Home', 'Categories'}
product_data['related_products'] = [p for p in related_products if p not in non_product_items]

product_data['scraped_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

if product_data:
    display_product_data(product_data)
    save_to_csv(product_data)
else:
    print("Failed to scrape product data.")

driver.quit()