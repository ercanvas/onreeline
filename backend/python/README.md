# Dikey Video İçerik Oluşturma Aracı - Backend

Bu backend Python tabanlı bir Flask API servisidir ve web scraping, medya işleme ve video oluşturma işlemlerini gerçekleştirir.

## Özellikler

- ✅ **Web Scraping**: Hava durumu, ürün fiyatları ve haberler için gerçek veri çekimi
- ✅ **Görsel İşleme**: Pillow ile 1080x1920 dikey format görseller
- ✅ **Video Üretimi**: FFmpeg ile profesyonel video oluşturma
- ✅ **REST API**: Flask tabanlı API servisi
- ✅ **Asenkron İşleme**: Thread-based background processing

## Kurulum

### 1. Gereksinimler

- Python 3.8 veya üzeri
- FFmpeg (sisteme kurulu olmalı)

### 2. FFmpeg Kurulumu

**Windows:**
```bash
# Chocolatey ile
choco install ffmpeg

# Manuel kurulum
# https://ffmpeg.org/download.html adresinden indirip PATH'e ekleyin
```

**Linux:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

### 3. Python Paketlerini Yükle

```bash
cd backend/python
pip install -r requirements.txt
```

## Kullanım

### API Sunucusunu Başlatma

```bash
python app.py
```

Server `http://localhost:5000` adresinde çalışacaktır.

### API Endpoints

#### 1. Health Check
```bash
GET /api/health
```

#### 2. Video Oluşturma
```bash
POST /api/create-video
Content-Type: application/json

{
    "city": "Istanbul",
    "product_query": "laptop",
    "news_index": 0
}

# Response
{
    "job_id": "a1b2c3d4",
    "status": "queued",
    "message": "Video oluşturma başlatıldı"
}
```

#### 3. Video Durumu Kontrolü
```bash
GET /api/video-status/<job_id>

# Response
{
    "job_id": "a1b2c3d4",
    "status": "completed",
    "message": "Video başarıyla oluşturuldu",
    "video_filename": "video_a1b2c3d4.mp4",
    "data": {
        "weather": {...},
        "product": {...},
        "news": {...}
    }
}
```

#### 4. Video İndirme
```bash
GET /api/video/<job_id>

# Video dosyasını indirir
```

#### 5. Scraping Testi
```bash
GET /api/test-scraping?city=Ankara&product=iphone&news_index=0

# Response: Çekilen verileri gösterir
```

## Test Etme

### Scraper Testleri

```bash
# Hava durumu
python scrapers/weather.py

# Ürün fiyatları
python scrapers/product.py

# Haberler
python scrapers/news.py
```

### Medya İşleme Testleri

```bash
# Arka plan oluşturma
python media/background.py

# Metin overlay
python media/text_overlay.py
```

### Video Oluşturma Testleri

```bash
# Sahne oluşturma
python video/scene_builder.py

# FFmpeg işleme
python video/ffmpeg_processor.py
```

## Proje Yapısı

```
backend/python/
├── app.py                    # Flask API
├── config.py                 # Konfigürasyon
├── requirements.txt          # Python bağımlılıkları
├── scrapers/                 # Web scraping modülleri
│   ├── weather.py           # Hava durumu (wttr.in)
│   ├── product.py           # Ürün fiyatları (Trendyol)
│   └── news.py              # Haberler (RSS feeds)
├── media/                    # Medya işleme
│   ├── background.py        # Arka plan oluşturma
│   └── text_overlay.py      # Metin yerleştirme
├── video/                    # Video üretimi
│   ├── scene_builder.py     # Sahne oluşturma
│   └── ffmpeg_processor.py  # FFmpeg entegrasyonu
├── assets/                   # Statik kaynaklar
│   ├── fonts/               # Fontlar
│   └── music/               # Fon müziği
├── temp/                     # Geçici dosyalar
└── output/                   # Üretilen videolar
```

## Veri Kaynakları

- **Hava Durumu**: [wttr.in](https://wttr.in) - Ücretsiz hava durumu API
- **Ürün Fiyatları**: Trendyol web scraping
- **Haberler**: NTV ve CNN Türk RSS feeds

## Video Çıktı Formatı

- **Çözünürlük**: 1080x1920 (9:16 dikey format)
- **FPS**: 30
- **Codec**: H.264 (libx264)
- **Ses**: AAC (varsa)
- **Sahne Süresi**: 4 saniye/sahne
- **Toplam Süre**: ~12 saniye (3 sahne)

## Müzik Ekleme (Opsiyonel)

Telifsiz müzik dosyalarını `assets/music/` klasörüne ekleyin (MP3 veya WAV format).

Önerilen kaynaklar:
- [YouTube Audio Library](https://www.youtube.com/audiolibrary)
- [Bensound](https://www.bensound.com)
- [Incompetech](https://incompetech.com)

## Sorun Giderme

### FFmpeg bulunamadı hatası

```bash
# Windows'ta FFmpeg yolunu kontrol edin
where ffmpeg

# config.py'de FFMPEG_PATH'i güncelleyin
FFMPEG_PATH = 'C:/path/to/ffmpeg.exe'
```

### Font hatası (Türkçe karakterler)

Windows'ta varsayılan olarak sistem fontları kullanılır. Sorun yaşarsanız:
- `assets/fonts/` klasörüne Türkçe destekli font ekleyin
- `media/text_overlay.py` içinde font yolunu güncelleyin

### Web scraping hatası

Bazı siteler bot koruması kullanabilir. Bu durumda:
- Farklı `USER_AGENT` deneyin
- Request timeout süresini artırın
- Fallback data kullanılacaktır

## Lisans

Bu proje eğitim amaçlıdır. Web scraping yaparken hedef sitelerin kullanım şartlarına uyun.
