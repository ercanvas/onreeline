"""
Text-to-Speech (TTS) Modülü
Metinleri ses dosyasına (MP3) dönüştürür
"""
from gtts import gTTS
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import TEMP_DIR

def create_tts_audio(text: str, filename: str, lang: str = 'tr') -> str:
    """
    Metni sese dönüştürür ve kaydeder
    
    Args:
        text: Seslendirilecek metin
        filename: Dosya adı (uzantısız)
        lang: Dil kodu ('tr', 'en' vb.)
        
    Returns:
        Oluşturulan ses dosyası yolu
    """
    try:
        if not text:
            return None
            
        output_dir = os.path.join(TEMP_DIR, 'tts')
        os.makedirs(output_dir, exist_ok=True)
        
        output_path = os.path.join(output_dir, f"{filename}.mp3")
        
        # TTS oluştur
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save(output_path)
        
        print(f"✓ TTS ses dosyası oluşturuldu: {output_path}")
        return output_path
        
    except Exception as e:
        print(f"✗ TTS oluşturulamadı: {e}")
        return None

if __name__ == '__main__':
    # Test
    text = "Merhaba! Bu bir test seslendirmesidir. Dikey video oluşturma aracı başarıyla çalışıyor."
    create_tts_audio(text, "test_tts")
