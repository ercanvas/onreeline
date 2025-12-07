import os
import sys
import time

import logging

# Loglama Ayarları (twitter.log dosyasına yazar)
logging.basicConfig(
    filename='twitter.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8' # Türkçe karakterler için
)

# Tweepy kontrolü
try:
    import tweepy
except ImportError:
    tweepy = None
    logging.error("Tweepy module not found")

# Config erişimi için path ekle
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_SECRET, TWITTER_ENABLED

def upload_video_to_twitter(video_path: str, caption: str) -> bool:
    """
    Videoyu Twitter'a yükler ve tweet atar.
    
    Args:
        video_path: Video dosya yolu
        caption: Tweet metni
        
    Returns:
        Başarılı ise True
    """
    if not tweepy:
        print("⚠ Twitter upload için 'tweepy' kütüphanesi yüklü değil. (pip install tweepy)")
        return False
        
    if not TWITTER_ENABLED:
        # Config'de kapalıysa sessizce dön
        print("ℹ Twitter upload devre dışı (TWITTER_ENABLED=False)")
        return False
        
    if not all([TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_SECRET]):
        print("⚠ Twitter API anahtarları eksik (.env veya config kontrol edin).")
        return False

    if not os.path.exists(video_path):
        print(f"⚠ Video dosyası bulunamadı: {video_path}")
        return False

    try:
        print(f"🐦 Twitter bağlantısı kuruluyor...")
        
        # v1.1 Auth (Medya yükleme için zorunlu)
        auth = tweepy.OAuth1UserHandler(
            TWITTER_API_KEY, TWITTER_API_SECRET,
            TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_SECRET
        )
        api = tweepy.API(auth)
        
        # v2 Client (Tweet atmak için zorunlu - Free Tier)
        client = tweepy.Client(
            consumer_key=TWITTER_API_KEY,
            consumer_secret=TWITTER_API_SECRET,
            access_token=TWITTER_ACCESS_TOKEN,
            access_token_secret=TWITTER_ACCESS_SECRET
        )
        
        print(f"📤 Video yükleniyor: {os.path.basename(video_path)}")
        
        # Media Upload (v1.1)
        media = api.media_upload(
            filename=video_path,
            media_category='tweet_video',
            chunked=True
        )
        
        print(f"⏳ Video işleniyor (Media ID: {media.media_id})...")
        time.sleep(8) # Video process için süre tanı
        
        # Tweet At (v2)
        # update_status (v1.1) Free tier'da çalışmaz, create_tweet (v2) şart.
        response = client.create_tweet(text=caption, media_ids=[media.media_id])
        
        print(f"✅ Tweet başarıyla atıldı! ID: {response.data['id']}")
        logging.info(f"Tweet başarıyla atıldı! ID: {response.data['id']}")
        return True
        
    except Exception as e:
        print(f"✗ Twitter yükleme hatası: {e}")
        logging.error(f"Twitter yükleme hatası: {e}")
        if hasattr(e, 'response') and e.response:
             logging.error(f"API Response: {e.response.text}")
        return False
