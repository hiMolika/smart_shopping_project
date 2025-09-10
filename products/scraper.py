import asyncio
import aiohttp
from bs4 import BeautifulSoup
import re
from typing import List, Dict
import time

class ProductScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
    
    async def scrape_google_shopping(self, query: str, max_results: int = 10) -> List[Dict]:
        """
        Scrape Google Shopping results for a given product query
        """
        search_url = f"https://www.google.com/search?q={query}&tbm=shop"
        
        async with aiohttp.ClientSession(headers=self.headers) as session:
            try:
                async with session.get(search_url) as response:
                    if response.status == 200:
                        html = await response.text()
                        return self.parse_products(html, max_results)
                    else:
                        print(f"Failed to fetch data: {response.status}")
                        return []
            except Exception as e:
                print(f"Error scraping: {e}")
                return []
    
    def parse_products(self, html: str, max_results: int) -> List[Dict]:
        """
        Parse HTML content and extract product information
        """
        soup = BeautifulSoup(html, 'html.parser')
        products = []
        
        # Find product containers
        product_containers = soup.find_all('div', class_=['sh-dgr__content', 'KZmu8e'])
        
        for container in product_containers[:max_results]:
            try:
                product = self.extract_product_info(container)
                if product:
                    products.append(product)
            except Exception as e:
                print(f"Error parsing product: {e}")
                continue
        
        # If no products found, try alternative selectors
        if not products:
            products = self.try_alternative_parsing(soup, max_results)
        
        return products
    
    def extract_product_info(self, container) -> Dict:
        """
        Extract product information from a container element
        """
        product = {
            'name': '',
            'brand': '',
            'price': '',
            'weight': '',
            'image_url': '',
            'store': ''
        }
        
        # Extract product name
        name_elem = container.find('h3') or container.find('span', class_=['tAxDx', 'x3G5ab'])
        if name_elem:
            product['name'] = name_elem.get_text(strip=True)
        
        # Extract price
        price_elem = container.find('span', class_=['a8Pemb', 'OFFNJ']) or container.find('b')
        if price_elem:
            price_text = price_elem.get_text(strip=True)
            product['price'] = self.clean_price(price_text)
        
        # Extract brand (often part of the name)
        if product['name']:
            brand = self.extract_brand(product['name'])
            product['brand'] = brand
        
        # Extract weight/size information
        weight = self.extract_weight(product['name'])
        product['weight'] = weight
        
        # Extract store name
        store_elem = container.find('span', class_='aULzUe') or container.find('div', class_='sh-np__seller-container')
        if store_elem:
            product['store'] = store_elem.get_text(strip=True)
        
        # Extract image URL
        img_elem = container.find('img')
        if img_elem and img_elem.get('src'):
            product['image_url'] = img_elem.get('src')
        
        return product if product['name'] else None
    
    def try_alternative_parsing(self, soup, max_results: int) -> List[Dict]:
        """
        Try alternative parsing methods if main method fails
        """
        products = []
        
        # Try different selectors
        alternative_containers = soup.find_all('div', class_=['g', 'pla-unit'])
        
        for container in alternative_containers[:max_results]:
            try:
                name_elem = container.find(['h3', 'span'], text=True)
                price_elem = container.find('span', text=re.compile(r'\$|₹|\€|\£'))
                
                if name_elem and price_elem:
                    name = name_elem.get_text(strip=True)
                    price = self.clean_price(price_elem.get_text(strip=True))
                    
                    product = {
                        'name': name,
                        'brand': self.extract_brand(name),
                        'price': price,
                        'weight': self.extract_weight(name),
                        'image_url': '',
                        'store': ''
                    }
                    
                    products.append(product)
            except Exception as e:
                continue
        
        return products
    
    def clean_price(self, price_text: str) -> str:
        """
        Clean and format price text
        """
        if not price_text:
            return ''
        
        # Remove extra whitespace and extract price
        price_text = re.sub(r'\s+', ' ', price_text.strip())
        
        # Look for price patterns
        price_match = re.search(r'[\$₹€£¥]\s*[\d,]+\.?\d*', price_text)
        if price_match:
            return price_match.group(0)
        
        # If no currency symbol, look for numbers
        number_match = re.search(r'\d+\.?\d*', price_text)
        if number_match:
            return f"${number_match.group(0)}"
        
        return price_text
    
    def extract_brand(self, name: str) -> str:
        """
        Extract brand from product name
        """
        if not name:
            return ''
        
        # Common brand patterns
        words = name.split()
        if len(words) > 0:
            # Often the first word or two words are the brand
            potential_brand = words[0]
            
            # Check for common brand indicators
            if len(words) > 1 and any(keyword in words[1].lower() for keyword in ['organic', 'natural', 'premium']):
                potential_brand = f"{words[0]} {words[1]}"
            
            return potential_brand
        
        return ''
    
    def extract_weight(self, name: str) -> str:
        """
        Extract weight/size information from product name
        """
        if not name:
            return ''
        
        # Look for weight patterns
        weight_patterns = [
            r'\d+\.?\d*\s*(?:oz|lb|g|kg|ml|l|fl oz|pound|ounce|gram|kilogram|liter|milliliter)',
            r'\d+\.?\d*\s*(?:OZ|LB|G|KG|ML|L|FL OZ)',
        ]
        
        for pattern in weight_patterns:
            match = re.search(pattern, name, re.IGNORECASE)
            if match:
                return match.group(0).strip()
        
        return ''
    
    async def search_products(self, query: str, max_results: int = 10) -> List[Dict]:
        """
        Main method to search for products
        """
        start_time = time.time()
        
        # Use async scraping for better performance
        results = await self.scrape_google_shopping(query, max_results)
        
        # Add some sample data if scraping fails (for demo purposes)
        if not results:
            results = self.get_sample_data(query)
        
        end_time = time.time()
        print(f"Scraping completed in {end_time - start_time:.2f} seconds")
        
        return results
    
    def get_sample_data(self, query: str) -> List[Dict]:
        """
        Provide sample data when scraping fails (for demo purposes)
        """
        return [
            {
                'name': f'{query} - Organic Natural',
                'brand': query.split()[0] if query.split() else 'Generic',
                'price': '$12.99',
                'weight': '16 oz',
                'image_url': 'https://via.placeholder.com/200x200?text=Product',
                'store': 'Whole Foods'
            },
            {
                'name': f'{query} - Premium Quality',
                'brand': query.split()[0] if query.split() else 'Premium',
                'price': '$15.99',
                'weight': '18 oz',
                'image_url': 'https://via.placeholder.com/200x200?text=Product2',
                'store': 'Target'
            },
            {
                'name': f'{query} - Value Pack',
                'brand': query.split()[0] if query.split() else 'Value',
                'price': '$9.99',
                'weight': '12 oz',
                'image_url': 'https://via.placeholder.com/200x200?text=Product3',
                'store': 'Walmart'
            }
        ]