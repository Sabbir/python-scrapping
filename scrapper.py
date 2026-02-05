import requests
from bs4 import BeautifulSoup
import csv
import json
from datetime import datetime

def scrape_millennium_product(url):
    """
    Scrape product data from Millennium Lighting product page
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        # Send GET request to the website
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Raise exception for bad status codes
        print(response)
        # Parse HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract product data
        product_data = {}
        
        # Extract product number - looking for "Product #: 1492-RBZ" pattern
        product_text = soup.get_text()
        print("text: "+product_text)
        
        # Parse key product information
        lines = product_text.strip().split('\n')
        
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
        
        # Extract related products - looking for patterns like "1473-RBZ"
        related_products = []
        for line in lines:
            line = line.strip()
            # Look for product codes (mix of numbers and letters/dashes)
            if '-' in line and any(char.isdigit() for char in line) and any(char.isalpha() for char in line):
                # Avoid capturing menu items or other non-product codes
                if line not in product_data.values() and len(line) < 20:
                    related_products.append(line)
        
        # Filter out common non-product items
        non_product_items = ['Download', 'Spec Sheet:', 'Related Lighting', 'Home', 'New Products', 
                           'Coming Soon', 'Categories', 'View All', 'Discontinued', 'Families',
                           'Photometric Testing', 'Catalogs', 'Company', 'About us', 'Careers', 'Contact']
        related_products = [item for item in related_products if item not in non_product_items]
        
        product_data['related_products'] = related_products
        
        # Add metadata
        product_data['scraped_url'] = url
        product_data['scraped_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        return product_data
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching the webpage: {e}")
        return None
    except Exception as e:
        print(f"Error parsing content: {e}")
        return None

def save_to_csv(product_data, filename='millennium_product.csv'):
    """Save scraped data to CSV file"""
    if not product_data:
        print("No data to save.")
        return
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            # Prepare flattened data for CSV
            flat_data = product_data.copy()
            if 'related_products' in flat_data:
                flat_data['related_products'] = ', '.join(flat_data['related_products'])
            
            fieldnames = list(flat_data.keys())
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            writer.writerow(flat_data)
        
        print(f"Data saved to {filename}")
        
    except Exception as e:
        print(f"Error saving to CSV: {e}")

def save_to_json(product_data, filename='millennium_product.json'):
    """Save scraped data to JSON file"""
    if not product_data:
        print("No data to save.")
        return
    
    try:
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(product_data, jsonfile, indent=4, ensure_ascii=False)
        
        print(f"Data saved to {filename}")
        
    except Exception as e:
        print(f"Error saving to JSON: {e}")

def display_product_data(product_data):
    """Display scraped product data in a readable format"""
    if not product_data:
        print("No product data available.")
        return
    
    print("\n" + "="*50)
    print("MILLENNIUM LIGHTING PRODUCT DATA")
    print("="*50)
    
    for key, value in product_data.items():
        if key == 'related_products':
            print(f"{key.replace('_', ' ').title()}:")
            for i, product in enumerate(value, 1):
                print(f"  {i}. {product}")
        elif key not in ['scraped_url', 'scraped_date']:
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    print(f"\nScraped from: {product_data.get('scraped_url')}")
    print(f"Scraped on: {product_data.get('scraped_date')}")
    print("="*50)

# Main execution
if __name__ == "__main__":
    # URL to scrape
    product_url = "https://www.millenniumlighting.com/product/2262"
    
    print(f"Scraping data from: {product_url}")
    print("-" * 50)
    
    # Scrape the product data
    product_data = scrape_millennium_product(product_url)
    
    if product_data:
        # Display the scraped data
        display_product_data(product_data)
        
        # Save to files
        save_to_csv(product_data)
        save_to_json(product_data)
        
        print("\n✅ Scraping completed successfully!")
    else:
        print("❌ Failed to scrape product data.")