import requests
from bs4 import BeautifulSoup
from typing import Dict
import random

# BBC News RSS
RSS_URLS = [
    "http://feeds.bbci.co.uk/news/world/rss.xml",
    "http://feeds.bbci.co.uk/news/technology/rss.xml"
]

USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/91.0.4472.124 Safari/537.36',
]

def get_news_data(index: int = 0) -> Dict:
    """BBC RSS'den haber çeker"""
    try:
        url = RSS_URLS[index % len(RSS_URLS)]
        headers = {'User-Agent': random.choice(USER_AGENTS)}
        
        print(f"📰 RSS çekiliyor: {url}")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # XML parse et
        soup = BeautifulSoup(response.content, 'xml') # lxml-xml kurulu olmalı
        items = soup.find_all('item')
        
        if not items:
            raise ValueError("RSS boş")
            
        # Rastgele veya ilk haberi al
        item = items[0]
        
        title = item.title.text.strip()
        description = item.description.text.strip()
        link = item.link.text.strip()
        
        # Görsel bul (media:thumbnail veya media:content)
        image_url = None
        media = item.find('media:thumbnail')
        if not media:
            media = item.find('media:content')
            
        if media:
            image_url = media.get('url')
            
        # Fallback: Description içindeki img tag'i
        if not image_url and '<img' in description:
            desc_soup = BeautifulSoup(description, 'html.parser')
            img_tag = desc_soup.find('img')
            if img_tag:
                image_url = img_tag.get('src')
        
        # Temiz özet
        clean_desc = BeautifulSoup(description, 'html.parser').get_text().strip()
        
        news_info = {
            'title': title,
            'summary': clean_desc[:200],
            'source': 'BBC News',
            'link': link,
            'image_url': image_url,
            'description': f"BBC: {title}"
        }
        
        print(f"✓ Haber çekildi: {title[:30]}...")
        return news_info
        
    except Exception as e:
        print(f"✗ Haber çekilemedi: {e}")
        return _get_fallback_news()

def _get_fallback_news() -> Dict:
    return {
        'title': 'Global Tech News',
        'summary': 'Technology continues to advance at a rapid pace across the globe.',
        'source': 'BBC News (Demo)',
        'link': 'https://www.bbc.com',
        'image_url': 'https://images.unsplash.com/photo-1504711434969-e33886168f5c?w=800', # News background
        'description': 'Demo News'
    }
