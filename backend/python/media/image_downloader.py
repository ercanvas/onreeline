"""
Görsel İndirme Modülü
URL'den görsel indirip yerel diske kaydeder
"""
import requests
import os
import uuid
from typing import Optional
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import TEMP_DIR, USER_AGENT, REQUEST_TIMEOUT


def download_image(url: str, output_dir: str = None) -> Optional[str]:
    """
    Verilen URL'den görseli indirir
    
    Args:
        url: Görsel URL'si
        output_dir: Kaydedilecek dizin (None ise temp)
    
    Returns:
        Kaydedilen dosya yolu veya başarısızsa None
    """
    if not url:
        return None
        
    try:
        if output_dir is None:
            output_dir = os.path.join(TEMP_DIR, 'downloads')
            
        os.makedirs(output_dir, exist_ok=True)
        
        # Dosya uzantısını tahmin et
        ext = '.jpg'
        if '.png' in url.lower():
            ext = '.png'
        elif '.webp' in url.lower():
            ext = '.webp'
            
        filename = f"{uuid.uuid4()}{ext}"
        output_path = os.path.join(output_dir, filename)
        
        # İndir
        headers = {'User-Agent': USER_AGENT}
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT, stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                
        print(f"✓ Görsel indirildi: {output_path}")
        return output_path
        
    except Exception as e:
        print(f"✗ Görsel indirilemedi ({url}): {e}")
        return None

if __name__ == '__main__':
    # Test
    url = "https://www.google.com/images/branding/googlelogo/1x/googlelogo_color_272x92dp.png"
    download_image(url)
