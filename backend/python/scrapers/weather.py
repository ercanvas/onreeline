"""
Hava Durumu Web Scraping Modülü
wttr.in API kullanarak hava durumu verilerini çeker
"""
import requests
from typing import Dict, Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import WEATHER_API_URL, REQUEST_TIMEOUT, USER_AGENT, DEFAULT_CITY


def get_weather_data(city: str = DEFAULT_CITY) -> Dict:
    """
    Belirtilen şehir için hava durumu bilgilerini çeker
    
    Args:
        city: Şehir adı (varsayılan: Istanbul)
    
    Returns:
        Hava durumu bilgilerini içeren dictionary:
        {
            'city': str,
            'temperature': int,
            'feels_like': int,
            'humidity': int,
            'condition': str,
            'wind_speed': int
        }
    """
    try:
        # URL hazırlama
        url = WEATHER_API_URL.format(city=city)
        
        # HTTP isteği
        headers = {'User-Agent': USER_AGENT}
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        
        # JSON parse
        data = response.json()
        
        # Mevcut hava durumu bilgileri
        current = data['current_condition'][0]
        
        # Veriyi yapılandırma
        weather_info = {
            'city': city.title(),
            'temperature': int(current['temp_C']),
            'feels_like': int(current['FeelsLikeC']),
            'humidity': int(current['humidity']),
            'condition': current['weatherDesc'][0]['value'],
            'wind_speed': int(current['windspeedKmph']),
            'description': f"{current['weatherDesc'][0]['value']}, Sıcaklık: {current['temp_C']}°C"
        }
        
        print(f"✓ Hava durumu verisi çekildi: {city} - {weather_info['temperature']}°C")
        return weather_info
        
    except requests.exceptions.RequestException as e:
        print(f"✗ Hava durumu verisi çekilemedi: {e}")
        # Hata durumunda varsayılan veri
        return {
            'city': city.title(),
            'temperature': 20,
            'feels_like': 18,
            'humidity': 65,
            'condition': 'Partly Cloudy',
            'wind_speed': 15,
            'description': 'Hava durumu bilgisi alınamadı',
            'error': str(e)
        }
    except (KeyError, ValueError, IndexError) as e:
        print(f"✗ Hava durumu verisi parse edilemedi: {e}")
        return {
            'city': city.title(),
            'temperature': 20,
            'feels_like': 18,
            'humidity': 65,
            'condition': 'Unknown',
            'wind_speed': 0,
            'description': 'Veri formatı hatalı',
            'error': str(e)
        }


if __name__ == '__main__':
    # Test
    print("Hava Durumu Scraper Test\n")
    
    # İstanbul için test
    result = get_weather_data('Istanbul')
    print(f"\nSonuç: {result}")
    
    # Ankara için test
    result = get_weather_data('Ankara')
    print(f"\nSonuç: {result}")
