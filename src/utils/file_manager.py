import os
import uuid
import shutil
import json
from moviepy.editor import VideoFileClip, AudioFileClip


def create_temp_dir() -> str:
    task_id = str(uuid.uuid4())
    task_dir = f"temp_{task_id}"
    os.makedirs(task_dir, exist_ok=True)
    return task_dir


def cleanup_temp_dir(task_dir: str) -> None:
    if os.path.exists(task_dir):
        shutil.rmtree(task_dir)


def get_sprites_with_dynamic_durations(json_path: str, sprites_dir: str) -> str:
    if not os.path.exists(json_path):
        return ""
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    for sprite in data.get("sprites", []):
        filename = sprite.get("filename")
        if filename:
            filepath = os.path.join(sprites_dir, filename)
            if os.path.exists(filepath):
                try:
                    clip = VideoFileClip(filepath)
                    sprite["duration"] = round(clip.duration, 1)
                    clip.close()
                except Exception:
                    pass
    return json.dumps(data, ensure_ascii=False)


def get_audio_with_dynamic_durations(json_path: str, audio_dir: str) -> str:
    if not os.path.exists(json_path):
        return ""
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    for audio in data.get("audios", []):
        filename = audio.get("filename")
        if filename:
            filepath = os.path.join(audio_dir, filename)
            if os.path.exists(filepath):
                try:
                    clip = AudioFileClip(filepath)
                    audio["duration"] = round(clip.duration, 1)
                    clip.close()
                except Exception:
                    pass
    return json.dumps(data, ensure_ascii=False)

