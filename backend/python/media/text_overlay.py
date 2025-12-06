"""
Metin Overlay Modülü
Pillow kullanarak görüntü üzerine metin yerleştirir
"""
from PIL import Image, ImageDraw, ImageFont
from typing import Tuple, Optional
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import (
    DEFAULT_FONT_SIZE_TITLE,
    DEFAULT_FONT_SIZE_CONTENT,
    DEFAULT_FONT_SIZE_DETAIL,
    DEFAULT_FONT_COLOR,
    SHADOW_COLOR,
    VIDEO_WIDTH
)


# Font yolları ve ayarları
# Eğer sistemde yoksa indirilecek
# DM Sans Bold (Static)
FONT_URL = "https://github.com/google/fonts/blob/main/ofl/dmsans/static/DMSans-Bold.ttf?raw=true"
FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'fonts')
DEFAULT_FONT = os.path.join(FONT_DIR, 'DMSans-Bold.ttf')

def get_font(size: int) -> ImageFont.FreeTypeFont:
    """
    Belirtilen boyutta font nesnesi döndürür.
    Eğer font dosyası yoksa indirir.
    """
    if not os.path.exists(FONT_DIR):
        os.makedirs(FONT_DIR, exist_ok=True)
        
    if not os.path.exists(DEFAULT_FONT):
        print(f"⬇ Font indiriliyor: {DEFAULT_FONT}")
        try:
            import requests
            response = requests.get(FONT_URL, timeout=10)
            if response.status_code == 200:
                with open(DEFAULT_FONT, 'wb') as f:
                    f.write(response.content)
                print("✓ Font indirildi.")
            else:
                print(f"⚠ Font indirilemedi (Status: {response.status_code}), varsayılan font kullanılacak.")
        except Exception as e:
            print(f"⚠ Font hatası: {e}")

    try:
        return ImageFont.truetype(DEFAULT_FONT, size)
    except IOError:
        try:
            # Yedek: Arial (Windows) veya LiberationSans (Linux)
            return ImageFont.truetype("arial.ttf", size) # Windows için
        except IOError:
             return ImageFont.load_default()


def add_text_to_image(
    image: Image.Image,
    text: str,
    position: Tuple[int, int],
    font_size: int = DEFAULT_FONT_SIZE_CONTENT,
    color: Tuple[int, int, int] = DEFAULT_FONT_COLOR,
    align: str = 'center',
    shadow: bool = True,
    max_width: Optional[int] = None
) -> Image.Image:
    """
    Görüntü üzerine metin ekler
    
    Args:
        image: PIL Image objesi
        text: Eklenecek metin
        position: (x, y) koordinatları
        font_size: Font boyutu
        color: RGB renk tuple
        align: Hizalama ('left', 'center', 'right')
        shadow: Gölge efekti ekle
        max_width: Maksimum metin genişliği (satır kaydırma için)
    
    Returns:
        Metin eklenmiş PIL Image objesi
    """
    draw = ImageDraw.Draw(image)
    font = get_font(font_size)
    
    # Metni satırlara böl (max_width varsa)
    if max_width:
        lines = wrap_text(text, font, max_width, draw)
    else:
        lines = [text]
    
    # Her satırı çiz
    y_offset = position[1]
    
    for line in lines:
        # Metin boyutunu al
        bbox = draw.textbbox((0, 0), line, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Hizalama hesapla
        if align == 'center':
            x = position[0] - text_width // 2
        elif align == 'right':
            x = position[0] - text_width
        else:  # left
            x = position[0]
        
        # Gölge efekti
        if shadow:
            # Hafif offset ile gölge
            for offset in [(2, 2), (1, 1), (3, 3)]:
                draw.text(
                    (x + offset[0], y_offset + offset[1]),
                    line,
                    font=font,
                    fill=SHADOW_COLOR
                )
        
        # Ana metin
        draw.text((x, y_offset), line, font=font, fill=color)
        
        # Bir sonraki satır için y koordinatı
        y_offset += text_height + 10
    
    return image


def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int, draw: ImageDraw.Draw) -> list:
    """
    Metni belirtilen genişliğe göre satırlara böler
    
    Args:
        text: Bölünecek metin
        font: Font objesi
        max_width: Maksimum satır genişliği
        draw: ImageDraw objesi
    
    Returns:
        Satır listesi
    """
    words = text.split()
    lines = []
    current_line = []
    
    for word in words:
        # Mevcut satıra kelime ekle
        test_line = ' '.join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        width = bbox[2] - bbox[0]
        
        if width <= max_width:
            current_line.append(word)
        else:
            # Yeni satır başlat
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
    
    # Son satırı ekle
    if current_line:
        lines.append(' '.join(current_line))
    
    return lines


def add_title_subtitle(
    image: Image.Image,
    title: str,
    subtitle: str,
    y_position: int = 300
) -> Image.Image:
    """
    Başlık ve alt başlık ekler (önceden tanımlı stilde)
    
    Args:
        image: PIL Image objesi
        title: Başlık metni
        subtitle: Alt başlık metni
        y_position: Başlangıç y koordinatı
    
    Returns:
        Metin eklenmiş PIL Image objesi
    """
    center_x = image.width // 2
    
    # Başlık
    image = add_text_to_image(
        image,
        title,
        (center_x, y_position),
        font_size=DEFAULT_FONT_SIZE_TITLE,
        align='center',
        shadow=True,
        max_width=VIDEO_WIDTH - 100
    )
    
    # Alt başlık
    image = add_text_to_image(
        image,
        subtitle,
        (center_x, y_position + 120),
        font_size=DEFAULT_FONT_SIZE_CONTENT,
        align='center',
        shadow=True,
        max_width=VIDEO_WIDTH - 100
    )
    
    return image


if __name__ == '__main__':
    # Test
    print("Text Overlay Test\n")
    
    from background import create_gradient_background
    
    # Arka plan oluştur
    colors = [(41, 128, 185), (52, 152, 219)]
    image = create_gradient_background(colors)
    
    # Metin ekle
    image = add_title_subtitle(
        image,
        "HAVA DURUMU",
        "İstanbul: 22°C"
    )
    
    # Kaydet
    output_path = '../temp/test_text_overlay.png'
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    image.save(output_path)
    print(f"✓ Metin overlay test görüntüsü kaydedildi: {output_path}")
