
import sys
import os

print("Importing scrapers...")
try:
    from scrapers import get_weather_data, get_product_data, get_news_data
except Exception as e:
    print(f"Error importing scrapers: {e}")

print("Importing video...")
try:
    from video.scene_builder import create_all_scenes
    from video.ffmpeg_processor import create_video_with_animation_and_tts
except Exception as e:
    print(f"Error importing video: {e}")

print("Importing media...")
try:
    from media.tts import create_tts_audio
    from media.video_finder import get_stock_video
except Exception as e:
    print(f"Error importing media: {e}")

print("Importing config...")
try:
    from config import OUTPUT_DIR, TEMP_DIR
except Exception as e:
    print(f"Error importing config: {e}")

print("Importing flask...")
try:
    from flask import Flask
except Exception as e:
    print(f"Error importing flask: {e}")

print("Done.")
