import requests
from bs4 import BeautifulSoup
from typing import Dict, Optional
import random

# eBay Arama URL'i
PRODUCT_SEARCH_URL = "https://www.ebay.com/sch/i.html?_nkw={query}&_sacat=0"

USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36'
]

def get_product_data(query: str = 'laptop') -> Dict:
    """
    eBay'den ürün verilerini çeker
    """
    try:
        url = PRODUCT_SEARCH_URL.format(query=query)
        headers = {
            'User-Agent': random.choice(USER_AGENTS),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
        }
        
        print(f"🔍 eBay'de aranıyor: {query}")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # eBay s-item listesi (div veya li olabilir)
        items = soup.select('.s-item')
        
        if not items:
            # Fallback: Belki yapı değişmiştir, s-item-container vb. ara
            items = soup.select('li[class*="s-item"]') or soup.select('div[class*="s-item"]')
            
        if not items:
            raise ValueError("Ürün listesi boş")
            
        # İlk mantıklı ürünü bul (eBay bazen ilk sıraya 'Shop on eBay' koyar)
        product_item = None
        for item in items:
            title_div = item.find('div', class_='s-item__title')
            if title_div and "Shop on eBay" not in title_div.text:
                product_item = item
                break
                
        if not product_item:
            raise ValueError("Geçerli ürün bulunamadı")
            
        # Ürün Adı
        title_elem = product_item.find('div', class_='s-item__title')
        product_name = title_elem.text.strip() if title_elem else query.title()
        
        # Fiyat
        price_elem = product_item.find('span', class_='s-item__price')
        price_text = price_elem.text.strip() if price_elem else "$0.00"
        
        # "$123.45" temizle
        import re
        price_match = re.search(r'[\d,]+\.\d+', price_text)
        current_price = float(price_match.group().replace(',', '')) if price_match else 0.0
        
        # Görsel
        image_url = None
        img_elem = product_item.find('img')
        if img_elem:
            # eBay lazy load kullanabilir
            image_url = img_elem.get('src')
            if 'gif' in str(image_url) or 'ir.ebaystatic.com' in str(image_url):  # placeholder ise
                image_url = img_elem.get('data-src') or image_url

        # İndirim simülasyonu (eBay her zaman vermez)
        original_price = current_price * 1.15
        discount_rate = 15
        
        product_info = {
            'product_name': product_name[:60],
            'original_price': original_price,
            'discounted_price': current_price,
            'discount_rate': discount_rate,
            'currency': 'USD',
            'image_url': image_url,
            'description': f"Deal: {price_text}"
        }
        
        print(f"✓ Ürün bulundu (eBay): {product_name[:30]}... ({price_text})")
        return product_info
        
    except Exception as e:
        print(f"✗ eBay çekilemedi: {e}")
        return _get_fallback_product_data(query)

def _get_fallback_product_data(query: str) -> Dict:
    return {
        'product_name': f'{query.title()} (Demo)',
        'original_price': 199.99,
        'discounted_price': 149.99,
        'discount_rate': 25,
        'currency': 'USD',
        'image_url': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=800',
        'description': 'Demo Data (Scraping Failed)',
        'error': 'True'
    }
