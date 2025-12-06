"""
Stok Video İndirici (yt-dlp)
"""
import yt_dlp
import os
import hashlib
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import TEMP_DIR

STOCK_DIR = os.path.join(TEMP_DIR, 'stock_videos')
os.makedirs(STOCK_DIR, exist_ok=True)

def get_stock_video(query: str, duration_limit: int = 15) -> str:
    """
    Verilen sorguya uygun dikey bir stok video indirir.
    Cache mekanizması vardır, aynı sorgu için tekrar indirmez.
    
    Args:
        query: Arama terimi (örn: "rainy weather vertical")
        duration_limit: Maksimum video süresi (saniye)
        
    Returns:
        Video dosya yolu
    """
    # Sorgu için hash oluştur (dosya adı olarak kullan)
    query_hash = hashlib.md5(query.encode()).hexdigest()
    output_filename = f"{query_hash}.mp4"
    output_path = os.path.join(STOCK_DIR, output_filename)
    
    # Cache kontrolü
    if os.path.exists(output_path):
        print(f"✓ Stok video cache'den alındı: {output_path}")
        return output_path
        
    print(f"🔍 Stok video aranıyor: '{query}'")
    
    # Arama terimini optimize et
    search_query = f"{query} vertical stock video no text 4k"
    
    ydl_opts = {
        'format': 'bestvideo[ext=mp4][height<=1920][width<=1080]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': output_path,
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        # Sadece kısa videolar (Shorts benzeri)
        'match_filter': yt_dlp.utils.match_filter_func("duration < 60"),
    }
    
    try:
        # Arama yap (ilk sonucu al)
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # ytsearch1: 1 sonuç döndür
            ydl.download([f"ytsearch1:{search_query}"])
            
        if os.path.exists(output_path):
            print(f"✓ Stok video indirildi: {output_path}")
            return output_path
        else:
            print("⚠ Video indirilemedi.")
            return None
            
    except Exception as e:
        print(f"✗ yt-dlp hatası: {e}")
        return None

if __name__ == '__main__':
    # Test
    video = get_stock_video("rainy forest")
