"""
Konfigürasyon dosyası - Video oluşturma aracı ayarları
"""
import os
from pathlib import Path

# Base Directories
BASE_DIR = Path(__file__).parent
ASSETS_DIR = BASE_DIR / 'assets'
FONTS_DIR = ASSETS_DIR / 'fonts'
MUSIC_DIR = ASSETS_DIR / 'music'
OUTPUT_DIR = BASE_DIR / 'output'
TEMP_DIR = BASE_DIR / 'temp'

# Video Settings
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30
SCENE_DURATION = 4  # Her sahne 4 saniye

# FFmpeg Settings
FFMPEG_PATH = 'ffmpeg'  # Sistem PATH'inde ise sadece 'ffmpeg'

# Font Settings
DEFAULT_FONT_SIZE_TITLE = 80
DEFAULT_FONT_SIZE_CONTENT = 60
DEFAULT_FONT_SIZE_DETAIL = 45
DEFAULT_FONT_COLOR = (255, 255, 255)  # Beyaz
SHADOW_COLOR = (0, 0, 0)  # Siyah

# Color Schemes (RGB)
COLOR_SCHEMES = {
    'weather': {
        'background': [(41, 128, 185), (52, 152, 219)],  # Mavi tonları
        'text': (255, 255, 255)
    },
    'product': {
        'background': [(231, 76, 60), (192, 57, 43)],  # Kırmızı tonları
        'text': (255, 255, 255)
    },
    'news': {
        'background': [(52, 73, 94), (44, 62, 80)],  # Koyu gri-mavi
        'text': (255, 255, 255)
    }
}

# Web Scraping Settings
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
REQUEST_TIMEOUT = 10  # saniye

# Hava Durumu Ayarları
WEATHER_API_URL = 'https://wttr.in/{city}?format=j1'
DEFAULT_CITY = 'Istanbul'

# Ürün Scraping Ayarları (Trendyol örneği)
PRODUCT_SEARCH_URL = 'https://www.trendyol.com/sr?q={query}'

# Haber RSS Ayarları (Legacy/Reference)
NEWS_RSS_URLS = [
    'http://feeds.bbci.co.uk/news/world/rss.xml',
    'http://feeds.bbci.co.uk/news/technology/rss.xml'
]

# Twitter API Settings
TWITTER_API_KEY = os.getenv('TWITTER_API_KEY')
TWITTER_API_SECRET = os.getenv('TWITTER_API_SECRET')
TWITTER_ACCESS_TOKEN = os.getenv('TWITTER_ACCESS_TOKEN')
TWITTER_ACCESS_SECRET = os.getenv('TWITTER_ACCESS_SECRET')
TWITTER_ENABLED = os.getenv('TWITTER_ENABLED', 'False').lower() == 'true'

# Klasörleri oluştur
for directory in [ASSETS_DIR, FONTS_DIR, MUSIC_DIR, OUTPUT_DIR, TEMP_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
