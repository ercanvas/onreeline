"""
Flask API - Video Oluşturma Servisi
Web scraping + Medya işleme + Video üretimi
"""
from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from dotenv import load_dotenv
load_dotenv() # .env dosyasını yükle

import os
import uuid
import threading
from datetime import datetime
from typing import Dict
import traceback
import gc
import threading

# Global limit for concurrent video processing to prevent OOM
# 512MB RAM is tight, so we only allow 1 heavy video job at a time.
processing_lock = threading.Semaphore(1)

# Modüller
from scrapers import get_weather_data, get_product_data, get_news_data
from video.scene_builder import create_all_scenes
from video.ffmpeg_processor import create_video_with_animation_and_tts
from media.tts import create_tts_audio
from media.video_finder import get_stock_video
from media.image_downloader import download_image
from config import OUTPUT_DIR, TEMP_DIR, TWITTER_ENABLED
from social.twitter_uploader import upload_video_to_twitter

# Flask app
app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    return render_template('index.html')

# Video oluşturma durumları
video_jobs = {}
processing_lock = threading.RLock()


def create_video_async(job_id: str, params: Dict):
    processing_lock.acquire()
    try:
        # Wait for slot
        with processing_lock:
            video_jobs[job_id]['status'] = 'processing'
            video_jobs[job_id]['message'] = 'Fetching data (English sources)...'
        
        print(f"\n[{job_id}] Processing started")
        
        city = params.get('city', 'London')
        product_query = params.get('product_query', 'iphone')
        news_index = params.get('news_index', 0)
        
        # 1. Scraping
        weather_data = get_weather_data(city)
        product_data = get_product_data(product_query)
        news_data = get_news_data(news_index)
        
        video_jobs[job_id]['data'] = {'weather': weather_data, 'product': product_data, 'news': news_data}
        
        # 2. Stock Media (Video/Image)
        video_jobs[job_id]['message'] = 'Finding background media...'
        
        # Weather: Stock Video
        weather_condition = weather_data.get('condition', 'sunny')
        weather_bg_query = f"{weather_condition} weather sky vertical"
        weather_bg_video = get_stock_video(weather_bg_query)
        
        # Product: Stock Video (Randomized for variety)
        import random
        product_bg_options = [
            "abstract technology background vertical blue",
            "modern product showcase background vertical",
            "abstract futuristic background vertical",
            "soft elegant vertical background loop",
            "dynamic geometric background vertical"
        ]
        product_bg_query = random.choice(product_bg_options)
        product_bg_video = get_stock_video(product_bg_query)
        
        # News: Real News Image (Background)
        news_bg_image = None
        if news_data.get('image_url'):
            news_bg_image = download_image(news_data['image_url'])
            
        # 3. Transparent Overlays
        video_jobs[job_id]['message'] = 'Creating visual overlays...'
        scene_dir = os.path.join(TEMP_DIR, job_id)
        os.makedirs(scene_dir, exist_ok=True)
        
        scene_paths = create_all_scenes(
            weather_data,
            product_data,
            news_data,
            output_dir=scene_dir,
            transparent_bg=True
        )
        
        # 4. TTS (English)
        video_jobs[job_id]['message'] = 'Generating voiceover...'
        
        weather_text = f"Weather report for {weather_data['city']}. Current temperature is {weather_data['temperature']} degrees with {weather_data['condition']} skies."
        product_text = f"Check out this deal! {product_data['product_name']}. Price is {product_data['discounted_price']} {product_data['currency']}."
        news_text = f"Breaking News. {news_data['title']}. {news_data['summary'][:120]}."
        
        weather_audio = create_tts_audio(weather_text, f"{job_id}_weather", lang='en')
        product_audio = create_tts_audio(product_text, f"{job_id}_product", lang='en')
        news_audio = create_tts_audio(news_text, f"{job_id}_news", lang='en')
        
        # 5. Assemble Video
        # News sahnesinde bg_video yerine image kullanıyoruz
        scenes = [
            {'bg_video': weather_bg_video, 'overlay': scene_paths[0], 'audio': weather_audio},
            {'bg_video': product_bg_video, 'overlay': scene_paths[1], 'audio': product_audio},
            {'image': news_bg_image,       'overlay': scene_paths[2], 'audio': news_audio} # News: Image Bg + Overlay
        ]
        
        video_jobs[job_id]['message'] = 'Rendering video (FFmpeg)...'
        output_filename = f"video_{job_id}.mp4"
        output_path = os.path.join(OUTPUT_DIR, output_filename)
        
        create_video_with_animation_and_tts(scenes, output_path)
        
        # 6. Auto-Post (Twitter)
        if TWITTER_ENABLED:
            video_jobs[job_id]['message'] = 'Posting to Twitter...'
            print(f"[{job_id}] Twitter'a yükleniyor...")
            
            weather_desc = f"{weather_data['temperature']}C {weather_data['condition']}"
            prod_name = product_data['product_name'][:30]
            news_title = news_data['title'][:50]
            
            caption = (
                f"Daily AI Video 🌍\n\n"
                f"📍 {city}: {weather_desc}\n"
                f"🔥 Deal: {prod_name}...\n"
                f"📰 News: {news_title}...\n\n"
                f"#AI #Python #Automation"
            )
            upload_video_to_twitter(output_path, caption)

        # Finish
        video_jobs[job_id]['status'] = 'completed'
        video_jobs[job_id]['message'] = 'Video ready!'
        video_jobs[job_id]['video_path'] = output_path
        video_jobs[job_id]['video_filename'] = output_filename
        video_jobs[job_id]['completed_at'] = datetime.now().isoformat()
        
    except Exception as e:
        print(f"[{job_id}] Error: {e}")
        import traceback
        traceback.print_exc()
        video_jobs[job_id]['status'] = 'failed'
        video_jobs[job_id]['message'] = f"Error: {str(e)}"
    
    finally:
        # Memory Cleanup
        print(f"[{job_id}] Cleaning up memory...")
        gc.collect()
        try:
            processing_lock.release()
        except RuntimeError:
            pass


@app.route('/api/health', methods=['GET'])
def health_check():
    """Sağlık kontrolü endpoint'i"""
    return jsonify({
        'status': 'ok',
        'message': 'Video API çalışıyor',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/create-video', methods=['POST'])
def create_video():
    """
    Video oluşturma isteği
    
    Body:
        {
            "city": "Istanbul",
            "product_query": "laptop",
            "news_index": 0
        }
    
    Response:
        {
            "job_id": "uuid",
            "status": "queued",
            "message": "Video oluşturma başlatıldı"
        }
    """
    try:
        data = request.get_json() or {}
        
        # İş ID'si oluştur
        job_id = str(uuid.uuid4())[:8]
        
        # Parametreleri al
        params = {
            'city': data.get('city', 'Istanbul'),
            'product_query': data.get('product_query', 'laptop'),
            'news_index': int(data.get('news_index', 0))
        }
        
        # İş kaydı oluştur
        video_jobs[job_id] = {
            'job_id': job_id,
            'status': 'queued',
            'message': 'İşlem sıraya alındı',
            'params': params,
            'created_at': datetime.now().isoformat(),
            'data': {}
        }
        
        # Asenkron video oluşturma başlat
        thread = threading.Thread(
            target=create_video_async,
            args=(job_id, params)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'job_id': job_id,
            'status': 'queued',
            'message': 'Video oluşturma başlatıldı',
            'params': params
        }), 202
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': 'Video oluşturma başlatılamadı'
        }), 500


@app.route('/api/video-status/<job_id>', methods=['GET'])
def get_video_status(job_id):
    """
    Video oluşturma durumu
    
    Response:
        {
            "job_id": "uuid",
            "status": "processing|completed|failed",
            "message": "...",
            "data": {...},
            "video_filename": "..."  // eğer completed ise
        }
    """
    if job_id not in video_jobs:
        return jsonify({
            'error': 'İş bulunamadı',
            'job_id': job_id
        }), 404
    
    job = video_jobs[job_id]
    
    response = {
        'job_id': job['job_id'],
        'status': job['status'],
        'message': job['message'],
        'created_at': job['created_at']
    }
    
    # Veri varsa ekle
    if 'data' in job and job['data']:
        response['data'] = job['data']
    
    # Video tamamlandıysa bilgileri ekle
    if job['status'] == 'completed':
        response['video_filename'] = job.get('video_filename')
        response['completed_at'] = job.get('completed_at')
    
    # Hata varsa ekle
    if job['status'] == 'failed':
        response['error'] = job.get('error')
    
    return jsonify(response)


@app.route('/api/video/<job_id>', methods=['GET'])
def download_video(job_id):
    """
    Video indirme endpoint'i
    """
    if job_id not in video_jobs:
        return jsonify({'error': 'İş bulunamadı'}), 404
    
    job = video_jobs[job_id]
    
    if job['status'] != 'completed':
        return jsonify({
            'error': 'Video henüz hazır değil',
            'status': job['status']
        }), 400
    
    video_path = job.get('video_path')
    
    if not video_path or not os.path.exists(video_path):
        return jsonify({'error': 'Video dosyası bulunamadı'}), 404
    
    return send_file(
        video_path,
        mimetype='video/mp4',
        as_attachment=True,
        download_name=f'vertical_video_{job_id}.mp4'
    )


@app.route('/api/jobs', methods=['GET'])
def list_jobs():
    """Tüm işleri listele (debug amaçlı)"""
    jobs_list = []
    
    for job_id, job in video_jobs.items():
        jobs_list.append({
            'job_id': job['job_id'],
            'status': job['status'],
            'message': job['message'],
            'created_at': job['created_at'],
            'params': job['params']
        })
    
    return jsonify({
        'total': len(jobs_list),
        'jobs': jobs_list
    })


@app.route('/api/test-scraping', methods=['GET'])
def test_scraping():
    """
    Web scraping test endpoint'i
    
    Query params:
        - city: Şehir adı
        - product: Ürün sorgusu
        - news_index: Haber kaynağı indeksi
    """
    try:
        city = request.args.get('city', 'Istanbul')
        product_query = request.args.get('product', 'laptop')
        news_index = int(request.args.get('news_index', 0))
        
        # Verileri çek
        weather_data = get_weather_data(city)
        product_data = get_product_data(product_query)
        news_data = get_news_data(news_index)
        
        return jsonify({
            'weather': weather_data,
            'product': product_data,
            'news': news_data,
            'message': 'Veriler başarıyla çekildi'
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': 'Veri çekme hatası'
        }), 500


if __name__ == '__main__':
    print("=" * 60)
    print("🎬 Video İçerik Oluşturma API Başlatılıyor")
    print("=" * 60)
    print(f"\n📁 Output Directory: {OUTPUT_DIR}")
    print(f"📁 Temp Directory: {TEMP_DIR}")
    print(f"\n🌐 Server: http://localhost:5000")
    print(f"📝 API Endpoints:")
    print(f"   - POST /api/create-video")
    print(f"   - GET  /api/video-status/<job_id>")
    print(f"   - GET  /api/video/<job_id>")
    print(f"   - GET  /api/test-scraping")
    print(f"   - GET  /api/health")
    print("=" * 60)
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
