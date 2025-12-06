"""
Web Scraping modülü - Hava durumu, ürün fiyatları ve haberler için veri çekme
"""
from .weather import get_weather_data
from .product import get_product_data
from .news import get_news_data

__all__ = ['get_weather_data', 'get_product_data', 'get_news_data']
