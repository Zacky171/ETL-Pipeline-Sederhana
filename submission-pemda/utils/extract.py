"""
ETL Pipeline - Extract Module
Scrape fashion product data from https://fashion-studio.dicoding.dev/
"""

import re
import requests # type: ignore
from bs4 import BeautifulSoup # type: ignore
import pandas as pd # type: ignore
from datetime import datetime
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def find_element(container, selectors):
    """
    Try multiple selectors to find an element.
    
    Args:
        container: BeautifulSoup container to search in
        selectors: List of selector strings or tuples (tag, class) to try
        
    Returns:
        First matching element or None
    """
    if not selectors:
        return None
        
    for selector in selectors:
        try:
            if isinstance(selector, tuple):
                # Only apply class filter if class is specified (not None)
                if selector[1] is not None:
                    elem = container.find(selector[0], class_=selector[1])
                else:
                    # Find element by tag only (no class filter)
                    elem = container.find(selector[0])
            else:
                elem = container.select_one(selector)
            if elem:
                return elem
        except:
            continue
    return None


def find_elements(container, selectors):
    """
    Try multiple selectors to find multiple elements.
    
    Args:
        container: BeautifulSoup container to search in
        selectors: List of selector strings or tuples (tag, class) to try
        
    Returns:
        List of matching elements
    """
    if not selectors:
        return []
        
    for selector in selectors:
        try:
            if isinstance(selector, tuple):
                elems = container.find_all(selector[0], class_=selector[1])
            else:
                elems = container.select(selector)
            if elems:
                return elems
        except:
            continue
    return []


def extract_text(container, selectors, default=""):
    """
    Extract text from an element using multiple selectors.
    
    Args:
        container: BeautifulSoup container to search in
        selectors: List of selectors to try
        default: Default value if no element found
        
    Returns:
        Extracted text or default
    """
    elem = find_element(container, selectors)
    if elem:
        return elem.get_text(strip=True)
    return default


def scrape_page(url: str) -> list:
    """
    Scrape a single page from the fashion studio website.
    
    Args:
        url: URL of the page to scrape
        
    Returns:
        List of dictionaries containing product data
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'lxml')
        products = []
        
        # Debug: Print the HTML structure to understand the page
        # Remove this after debugging
        # print(soup.prettify()[:2000])
        
        # Product card selectors - updated for the actual website structure
        card_selectors = [
            ('div', 'product-card'),
            ('div', 'product-item'),
            ('div', 'collection-card'),
            ('article', 'product-item'),
            ('li', 'product'),
            ('div', 'col-md-4'),
            ('div', 'col-sm-6'),
            ('div', 'col-12'),
        ]
        
        # Try to find all possible product cards
        product_cards = find_elements(soup, card_selectors)
        
        # If still no products, try finding all divs with product in class
        if not product_cards:
            product_cards = soup.select('div[class*="product"]')
        
        # If still no products, try finding all items in any product container
        if not product_cards:
            product_cards = soup.select('.row div[class*="col"]')
        
        # Try with more generic selectors
        if not product_cards:
            product_cards = soup.select('.container .row .col-lg-3, .container .row .col-md-4, .container .row .col-sm-6')
        
        # Last resort - try all cards/items in main content
        if not product_cards:
            product_cards = soup.select('.card, .item, .product, article')
        
        # If still no products, log the page structure for debugging
        if not product_cards:
            logger.warning(f"No product cards found. Page URL: {url}")
            # Try to find any divs that might contain product info
            all_divs = soup.find_all('div')
            logger.info(f"Total divs found: {len(all_divs)}")
            return []
        
        logger.info(f"Found {len(product_cards)} product cards on {url}")
        
        timestamp = datetime.now().isoformat()
        
        for card in product_cards:
            try:
                product = {}
                
                # Title selectors - try many patterns
                title_selectors = [
                    ('h3', 'product-title'),
                    ('h3', None), ('h2', None), ('h4', None),
                    ('a', 'title'), ('a', 'product-title'),
                    ('span', 'title'), ('span', 'product-name'),
                    ('p', 'title'), ('p', 'name'),
                    ('div', 'title'), ('div', 'product-title'),
                ]
                title_elem = find_element(card, title_selectors)
                product['Title'] = title_elem.get_text(strip=True) if title_elem else "Unknown Product"
                
                # Skip if title is clearly invalid
                if product['Title'] in ["Unknown Product", "", None]:
                    continue
                
                # Get all p tags and parse them for additional data
                p_tags = card.find_all('p')
                
                # Extract data from p tags
                rating_text = ""
                colors_text = ""
                size_text = ""
                gender_text = ""
                
                for p in p_tags:
                    p_text = p.get_text(strip=True)
                    
                    if 'rating' in p_text.lower() or '⭐' in p_text:
                        rating_text = p_text
                    elif 'color' in p_text.lower():
                        colors_text = p_text
                    elif 'size' in p_text.lower():
                        size_text = p_text
                    elif 'gender' in p_text.lower():
                        gender_text = p_text
                
                # Price from span.price
                price_elem = card.find('span', class_='price')
                if price_elem:
                    price_text = price_elem.get_text(strip=True)
                    price_match = re.search(r'[\d.]+', price_text)
                    product['Price'] = price_match.group() if price_match else "0"
                else:
                    product['Price'] = "0"
                
                # Rating
                if rating_text:
                    rating_match = re.search(r'[\d.]+', rating_text)
                    product['Rating'] = rating_match.group() if rating_match else "0"
                else:
                    product['Rating'] = "0"
                
                # Colors
                if colors_text:
                    colors_match = re.search(r'\d+', colors_text)
                    product['Colors'] = colors_match.group() if colors_match else "0"
                else:
                    product['Colors'] = "0"
                
                # Size
                if size_text:
                    size_text = size_text.replace('Size:', '').replace('Size :', '').replace('Size', '').strip()
                    product['Size'] = size_text if size_text else "Unknown"
                else:
                    product['Size'] = "Unknown"
                
                # Gender
                if gender_text:
                    gender_text = gender_text.replace('Gender:', '').replace('Gender :', '').replace('Gender', '').strip()
                    product['Gender'] = gender_text if gender_text else "Unknown"
                else:
                    product['Gender'] = "Unknown"
                
                # Add timestamp
                product['timestamp'] = timestamp
                
                products.append(product)
                
            except Exception as e:
                logger.warning(f"Error parsing product card: {e}")
                continue
        
        return products
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching URL {url}: {e}")
        return []
    except Exception as e:
        logger.error(f"Unexpected error scraping {url}: {e}")
        return []


def scrape_all_pages(base_url: str = "https://fashion-studio.dicoding.dev/", 
                     max_pages: int = 50) -> list:
    """
    Scrape all pages from the fashion studio website.
    
    Args:
        base_url: Base URL of the website
        max_pages: Maximum number of pages to scrape
        
    Returns:
        List of all product data
    """
    all_products = []
    
    for page_num in range(1, max_pages + 1):
        try:
            # Construct URL for each page using correct format
            # Page 1: https://fashion-studio.dicoding.dev/ (without page parameter)
            # Page 2+: https://fashion-studio.dicoding.dev/page2 (NOT ?page=2)
            if page_num == 1:
                url = base_url
            else:
                url = f"{base_url.rstrip('/')}/page{page_num}"
            
            logger.info(f"Scraping page {page_num}/{max_pages}: {url}")
            
            products = scrape_page(url)
            
            if products:
                all_products.extend(products)
                logger.info(f"Found {len(products)} products on page {page_num}")
            else:
                logger.warning(f"No products found on page {page_num}")
                # Continue to next page
            
            # Be polite to the server
            time.sleep(1)
            
        except Exception as e:
            logger.error(f"Error processing page {page_num}: {e}")
            continue
    
    return all_products


def scrape_main() -> pd.DataFrame:
    """
    Main function to scrape all fashion product data.
    
    Returns:
        DataFrame containing all scraped product data
    """
    try:
        logger.info("Starting web scraping process...")
        
        products = scrape_all_pages(max_pages=50)
        
        if not products:
            logger.warning("No products scraped. Returning empty DataFrame.")
            return pd.DataFrame()
        
        df = pd.DataFrame(products)
        logger.info(f"Successfully scraped {len(df)} products")
        
        return df
        
    except Exception as e:
        logger.error(f"Error in main scraping function: {e}")
        return pd.DataFrame()


def get_sample_data() -> pd.DataFrame:
    """
    Generate sample data for testing purposes.
    This function creates a DataFrame with 1000 rows of sample product data.
    
    Returns:
        DataFrame with sample product data
    """
    import random
    from datetime import datetime
    
    # Sample product titles
    titles = [
        'Sports Shorts', 'Denim Jacket', 'Running Shoes', 'Casual Hoodie', 'Wool Sweater',
        'Classic Cotton T-Shirt', 'Leather Belt', 'Slim Fit Jeans', 'Summer Dress', 'Formal Shirt'
    ]
    
    # Sample sizes
    sizes = ['S', 'M', 'L', 'XL', 'XXL']
    
    # Sample genders
    genders = ['Men', 'Women', 'Unisex']
    
    # Generate 1000 sample products
    products = []
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    for _ in range(1000):
        # Generate random price in USD (between 10 and 300)
        price_usd = round(random.uniform(10, 300), 2)
        # Convert to IDR (multiply by 16000)
        price_idr = round(price_usd * 16000, 2)
        
        # Generate random rating (between 3.0 and 5.0)
        rating = round(random.uniform(3.0, 5.0), 1)
        
        # Generate random number of colors (between 1 and 10)
        colors = random.randint(1, 10)
        
        product = {
            'Title': random.choice(titles),
            'Price': price_idr,
            'Rating': rating,
            'Colors': colors,
            'Size': random.choice(sizes),
            'Gender': random.choice(genders),
            'timestamp': timestamp
        }
        products.append(product)
    
    df = pd.DataFrame(products)
    return df


if __name__ == "__main__":
    # Test the extract module
    print("Testing extract module...")
    df = scrape_main()
    print(f"Scraped {len(df)} products")
    print(df.head())

