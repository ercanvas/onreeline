"""
Sahne Oluşturma Modülü
Her veri türü için görsel sahneler oluşturur
"""
from PIL import Image, ImageEnhance
from typing import Dict, List, Optional
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import COLOR_SCHEMES, VIDEO_WIDTH, VIDEO_HEIGHT, TEMP_DIR
from media.background import create_gradient_background, create_transparent_background
from media.text_overlay import add_text_to_image, add_title_subtitle, get_font
from media.image_downloader import download_image

def _embed_image(canvas: Image.Image, image_url: str, y_offset: int = 500, max_height: int = 600) -> Image.Image:
    """
    URL'den görseli indirir ve sahneye yerleştirir
    """
    if not image_url:
        return canvas
        
    try:
        # İndir
        img_path = download_image(image_url)
        if not img_path:
            return canvas
            
        # PIL ile aç
        img = Image.open(img_path)
        
        # Boyutlandır (AspectRatio koruyarak)
        target_width = VIDEO_WIDTH - 100
        ratio = min(target_width / img.width, max_height / img.height)
        new_size = (int(img.width * ratio), int(img.height * ratio))
        img = img.resize(new_size, Image.Resampling.LANCZOS)
        
        # Ortala
        x_offset = (VIDEO_WIDTH - new_size[0]) // 2
        
        # Yapıştır
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # Eğer canvas transparent ise direk yapıştır (alpha compositing gerekebilir)
        # paste metodu alpha kullanır eğer mask verilirse
        canvas.paste(img, (x_offset, y_offset), img if img.mode == 'RGBA' else None)
        
        return canvas
    except Exception as e:
        print(f"⚠ Görsel eklenemedi: {e}")
        return canvas


def create_weather_scene(weather_data: Dict, output_path: str, transparent_bg: bool = False) -> str:
    """Hava durumu sahnesi oluşturur"""
    # Arka plan
    if transparent_bg:
        image = create_transparent_background()
    else:
        colors = COLOR_SCHEMES['weather']['background']
        image = create_gradient_background(colors)
    
    # Başlık ve şehir
    center_x = VIDEO_WIDTH // 2
    
    # "HAVA DURUMU" başlığı
    image = add_text_to_image(image, "🌤 WEATHER BROADCAST", (center_x, 200), font_size=90, align='center', shadow=True)
    image = add_text_to_image(image, weather_data['city'].upper(), (center_x, 400), font_size=100, align='center', shadow=True)
    
    # Sıcaklık (büyük)
    image = add_text_to_image(image, f"{weather_data['temperature']}°C", (center_x, 650), font_size=180, align='center', shadow=True)
    
    # Detaylar
    details_y = 950
    line_height = 80
    details = [
        f"FEELS LIKE: {weather_data['feels_like']}°C",
        f"HUMIDITY: {weather_data['humidity']}%",
        f"WIND SPEED: {weather_data['wind_speed']} km/s",
        f"CONDITION: {weather_data['condition']}"
    ]
    for detail in details:
        image = add_text_to_image(image, detail, (center_x, details_y), font_size=65, align='center', shadow=True)
        details_y += line_height
    
    image.save(output_path)
    print(f"✓ Hava durumu sahnesi oluşturuldu: {output_path}")
    return output_path


def create_product_scene(product_data: Dict, output_path: str, transparent_bg: bool = False) -> str:
    """Ürün fiyat sahnesi oluşturur (Görsel destekli)"""
    if transparent_bg:
        image = create_transparent_background()
    else:
        colors = COLOR_SCHEMES['product']['background']
        image = create_gradient_background(colors)
        
    center_x = VIDEO_WIDTH // 2
    
    image = add_text_to_image(image, "🔥 SPECIAL PRICE", (center_x, 150), font_size=90, align='center', shadow=True)
    image = add_text_to_image(image, product_data['product_name'], (center_x, 300), font_size=70, align='center', shadow=True, max_width=VIDEO_WIDTH-100)
    
    # Görseli yerleştir
    image_url = product_data.get('image_url')
    if image_url:
        image = _embed_image(image, image_url, y_offset=500, max_height=600)
        content_start_y = 1150 # Metinleri aşağı kaydır
    else:
        content_start_y = 700
    
    # İndirim oranı
    if product_data['discount_rate'] > 0:
        image = add_text_to_image(image, f"%{product_data['discount_rate']}", (center_x, content_start_y), font_size=180, align='center', shadow=True, color=(255, 255, 0))
        image = add_text_to_image(image, "DISCOUNT", (center_x, content_start_y+180), font_size=80, align='center', shadow=True)
        content_start_y += 300
    
    # Fiyat bilgileri
    price_y = content_start_y + 50
    
    # eBay verisi bazen discount vermez, kontrol edelim
    original = product_data.get('original_price', 0)
    discounted = product_data.get('discounted_price', 0)
    currency = product_data.get('currency', 'USD')
    
    if original > discounted:
        old_price = f"{original:.2f} {currency}"
        image = add_text_to_image(image, old_price, (center_x, price_y), font_size=60, align='center', shadow=False, color=(200, 200, 200))
        price_y += 80
    
    new_price = f"{discounted:.2f} {currency}"
    image = add_text_to_image(image, new_price, (center_x, price_y), font_size=120, align='center', shadow=True, color=(255, 255, 100))
    
    image.save(output_path)
    print(f"✓ Ürün fiyat sahnesi oluşturuldu: {output_path}")
    return output_path


def create_news_scene(news_data: Dict, output_path: str, transparent_bg: bool = False) -> str:
    """Haber sahnesi oluşturur (Overlay, Arka Plan Görseli FFmpeg'den gelecek)"""
    if transparent_bg:
        image = create_transparent_background()
    else:
        colors = COLOR_SCHEMES['news']['background']
        image = create_gradient_background(colors)
        
    center_x = VIDEO_WIDTH // 2
    
    # Haber Kaynağı (En üstte, küçük)
    image = add_text_to_image(image, news_data['source'].upper(), (center_x, 100), font_size=50, align='center', shadow=True, color=(255, 200, 0))
    
    # Başlık (Üstte, Büyük)
    # y=200'den başlasın
    image = add_text_to_image(image, news_data['title'], (center_x, 200), font_size=95, align='center', shadow=True, max_width=VIDEO_WIDTH-100)
    
    # Özet (En Altta)
    # y=1300 civarı
    image = add_text_to_image(image, news_data['summary'], (center_x, 1400), font_size=60, align='center', shadow=True, max_width=VIDEO_WIDTH-120, color=(240, 240, 240))
    
    image.save(output_path)
    print(f"✓ Haber sahnesi oluşturuldu: {output_path}")
    return output_path


def create_scene(scene_type: str, data: Dict, output_path: str, transparent_bg: bool = False) -> str:
    if scene_type == 'weather':
        return create_weather_scene(data, output_path, transparent_bg)
    elif scene_type == 'product':
        return create_product_scene(data, output_path, transparent_bg)
    elif scene_type == 'news':
        return create_news_scene(data, output_path, transparent_bg)
    else:
        raise ValueError(f"Geçersiz sahne türü: {scene_type}")


def create_all_scenes(
    weather_data: Dict,
    product_data: Dict,
    news_data: Dict,
    output_dir: str = None,
    transparent_bg: bool = False
) -> List[str]:
    """
    Tüm sahneleri oluşturur
    """
    if output_dir is None:
        output_dir = TEMP_DIR
    
    os.makedirs(output_dir, exist_ok=True)
    
    scene_paths = []
    
    # Hava durumu sahnesi
    weather_path = os.path.join(output_dir, 'scene_01_weather.png')
    create_weather_scene(weather_data, weather_path, transparent_bg)
    scene_paths.append(weather_path)
    
    # Ürün sahnesi
    product_path = os.path.join(output_dir, 'scene_02_product.png')
    create_product_scene(product_data, product_path, transparent_bg)
    scene_paths.append(product_path)
    
    # Haber sahnesi
    news_path = os.path.join(output_dir, 'scene_03_news.png')
    create_news_scene(news_data, news_path, transparent_bg)
    scene_paths.append(news_path)
    
    print(f"\n✓ Toplam {len(scene_paths)} sahne oluşturuldu")
    return scene_paths

if __name__ == '__main__':
    # Test (Standalone)
    pass
