"""
Arka Plan Oluşturma Modülü
Pillow kullanarak dikey video formatında gradient arka planlar oluşturur
"""
from PIL import Image, ImageDraw
from typing import Tuple, List
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import VIDEO_WIDTH, VIDEO_HEIGHT


def create_gradient_background(
    colors: List[Tuple[int, int, int]],
    width: int = VIDEO_WIDTH,
    height: int = VIDEO_HEIGHT,
    direction: str = 'vertical'
) -> Image.Image:
    """
    Gradient (degrade) renkli arka plan oluşturur
    
    Args:
        colors: RGB renk listesi [(r1,g1,b1), (r2,g2,b2)]
        width: Görüntü genişliği (varsayılan: 1080)
        height: Görüntü yüksekliği (varsayılan: 1920)
        direction: Gradient yönü ('vertical' veya 'horizontal')
    
    Returns:
        PIL Image objesi
    """
    # Yeni görüntü oluştur
    image = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(image)
    
    # İki renk arası geçiş
    if len(colors) < 2:
        colors.append(colors[0])  # Tek renk varsa aynı renkle devam et
    
    color1, color2 = colors[0], colors[1]
    
    if direction == 'vertical':
        # Dikey gradient
        for i in range(height):
            # Renk geçiş oranı hesapla
            ratio = i / height
            
            # İki renk arası interpolasyon
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
            
            # Yatay çizgi çiz
            draw.line([(0, i), (width, i)], fill=(r, g, b))
    else:
        # Yatay gradient
        for i in range(width):
            ratio = i / width
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
            
            draw.line([(i, 0), (i, height)], fill=(r, g, b))
    
    return image


def create_solid_background(
    color: Tuple[int, int, int],
    width: int = VIDEO_WIDTH,
    height: int = VIDEO_HEIGHT
) -> Image.Image:
    """
    Düz renkli arka plan oluşturur
    
    Args:
        color: RGB renk tuple (r, g, b)
        width: Görüntü genişliği
        height: Görüntü yüksekliği
    
    Returns:
        PIL Image objesi
    """
    image = Image.new('RGB', (width, height), color)
    return image


def create_transparent_background(width: int = VIDEO_WIDTH, height: int = VIDEO_HEIGHT) -> Image.Image:
    """Tamamen şeffaf bir arka plan oluşturur"""
    return Image.new('RGBA', (width, height), (0, 0, 0, 0))


def create_transparent_background(width: int = VIDEO_WIDTH, height: int = VIDEO_HEIGHT) -> Image.Image:
    """Tamamen şeffaf bir arka plan oluşturur"""
    return Image.new('RGBA', (width, height), (0, 0, 0, 0))


if __name__ == '__main__':
    # Test
    print("Background Generator Test\n")
    
    # Gradient arka plan
    colors = [(41, 128, 185), (52, 152, 219)]  # Mavi tonları
    image = create_gradient_background(colors)
    print(f"✓ Gradient arka plan oluşturuldu: {image.size}")
    
    # Görüntüyü kaydet
    output_path = '../temp/test_background.png'
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    image.save(output_path)
    print(f"✓ Görüntü kaydedildi: {output_path}")
