"""
FFmpeg Video İşleme Modülü (Gelişmiş - Overlay ve Video Arkaplan)
"""
import subprocess
import os
from typing import List, Optional, Dict
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import (
    FFMPEG_PATH, VIDEO_FPS, VIDEO_WIDTH, VIDEO_HEIGHT, MUSIC_DIR, SCENE_DURATION
)

def get_audio_duration(audio_path: str) -> float:
    """Ses dosyasının süresini (saniye) döndürür"""
    cmd = [
        'ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', audio_path
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(result.stdout.strip())
    except:
        return SCENE_DURATION

def create_scene_video(
    scene_data: Dict, 
    output_path: str
) -> str:
    """
    Tek bir sahne videosu oluşturur.
    Desteklenen Modlar:
      1. Video Arkaplan + Overlay + Ses
      2. Resim Arkaplan (ZoomPan) + Overlay + Ses
      3. Sadece Resim (ZoomPan) + Ses
    """
    bg_video_path = scene_data.get('bg_video')
    image_path = scene_data.get('image') # Bg Image (varsa)
    overlay_path = scene_data.get('overlay') # Transparent Overlay
    audio_path = scene_data.get('audio')
    
    # input check
    has_video_bg = bool(bg_video_path and os.path.exists(bg_video_path))
    has_image_bg = bool(image_path and os.path.exists(image_path))
    has_overlay = bool(overlay_path and os.path.exists(overlay_path))
    
    # Hiç görsel yoksa fallback (Overlay varsa onu bg yap)
    if not has_video_bg and not has_image_bg:
        if has_overlay:
            image_path = overlay_path
            has_image_bg = True
            has_overlay = False # Artık bg oldu
        else:
            print("⚠ Görsel bulunamadı")
            return None

    # Süre
    if audio_path and os.path.exists(audio_path):
        duration = get_audio_duration(audio_path) + 1.0 # +1 sn buffer
    else:
        duration = SCENE_DURATION
        
    cmd = [FFMPEG_PATH, '-y']
    
    # Input 0: Arka Plan (Video veya Resim)
    if has_video_bg:
        cmd.extend(['-stream_loop', '-1', '-i', bg_video_path])
    else:
        cmd.extend(['-loop', '1', '-i', image_path])
        
    # Input 1: Overlay (Varsa)
    if has_overlay:
        cmd.extend(['-loop', '1', '-i', overlay_path])
        
    # Input N: Ses (Varsa)
    if audio_path:
        cmd.extend(['-i', audio_path])
        
    # Filtreler
    filter_complex = []
    
    # 1. Video Stream Hazırlığı -> [bg]
    if has_video_bg:
        filter_complex.append(f"[0:v]scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}:force_original_aspect_ratio=increase,crop={VIDEO_WIDTH}:{VIDEO_HEIGHT},setsar=1[bg]")
    else:
        # ZoomPan
        frames = int(duration * VIDEO_FPS)
        zoom_filter = (
            f"zoompan=z='min(zoom+0.0010,1.2)':d={frames+50}:"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={VIDEO_WIDTH}x{VIDEO_HEIGHT},"
            f"scale={VIDEO_WIDTH}:{VIDEO_HEIGHT},setsar=1"
        )
        filter_complex.append(f"[0:v]{zoom_filter}[bg]")
        
    # 2. Overlay Birleştirme -> [v]
    if has_overlay:
        # Overlay input index 1
        filter_complex.append(f"[bg][1:v]overlay=0:0[v]")
        map_v = "[v]"
    else:
        map_v = "[bg]"
        
    # 3. Ses Gecikmesi -> [a]
    map_a = None
    if audio_path:
        # Audio input index: Overlay varsa 2, yoksa 1
        a_idx = 2 if has_overlay else 1
        filter_complex.append(f"[{a_idx}:a]adelay=500|500[a]")
        map_a = "[a]"
        
    cmd.extend(['-filter_complex', ';'.join(filter_complex)])
    
    # Mapping
    cmd.extend(['-map', map_v])
    if map_a:
        cmd.extend(['-map', map_a])
        cmd.extend(['-c:a', 'aac'])
    
    cmd.extend([
        '-c:v', 'libx264',
        '-preset', 'superfast',
        '-pix_fmt', 'yuv420p',
        '-t', str(duration),
        output_path
    ])
    
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        return output_path
    except subprocess.CalledProcessError as e:
        print(f"✗ Sahne hatası: {e.stderr}")
        return None

def merge_video_parts(video_paths: List[str], output_path: str) -> str:
    """Video parçalarını birleştirir"""
    if not video_paths: return None
    list_path = output_path.replace('.mp4', '_list.txt')
    with open(list_path, 'w', encoding='utf-8') as f:
        for path in video_paths:
            f.write(f"file '{os.path.abspath(path)}'\n")
    cmd = [FFMPEG_PATH, '-f', 'concat', '-safe', '0', '-i', list_path, '-c', 'copy', '-y', output_path]
    subprocess.run(cmd, check=True, capture_output=True)
    os.remove(list_path)
    return output_path

def add_background_music(video_path: str, music_path: str, output_path: str):
    """Müzik ekle (Ducking)"""
    cmd = [
        FFMPEG_PATH, '-i', video_path, '-stream_loop', '-1', '-i', music_path,
        '-filter_complex', '[1:a]volume=0.15[m];[0:a][m]amix=inputs=2:duration=first[a]',
        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-shortest', '-y', output_path
    ]
    subprocess.run(cmd, check=True, capture_output=True)

def create_video_with_animation_and_tts(scenes: List[dict], output_path: str, music_file: str = None) -> str:
    """
    scenes: List of dict {'bg_video': path, 'overlay': path, 'audio': path, 'image': path}
      - bg_video varsa overlay ile modunda çalışır.
      - bg_video yoksa image ile zoom modunda çalışır.
    """
    temp_parts = []
    for i, scene in enumerate(scenes):
        part_path = output_path.replace('.mp4', f'_part_{i:03d}.mp4')
        if create_scene_video(scene, part_path):
            temp_parts.append(part_path)
            
    if not temp_parts: raise ValueError("Sahne yok")
    
    merged_path = output_path.replace('.mp4', '_merged.mp4')
    merge_video_parts(temp_parts, merged_path)
    
    if music_file is None and os.path.exists(MUSIC_DIR):
        files = [f for f in os.listdir(MUSIC_DIR) if f.endswith('mp3')]
        if files: music_file = os.path.join(MUSIC_DIR, files[0])
        
    if music_file:
        add_background_music(merged_path, music_file, output_path)
    else:
        import shutil
        shutil.move(merged_path, output_path)
        
    # Cleanup
    for p in temp_parts:
        if os.path.exists(p): os.remove(p)
    if os.path.exists(merged_path) and merged_path != output_path:
        os.remove(merged_path)
        
    print(f"✓ Video hazır: {output_path}")
    return output_path
