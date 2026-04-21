import json
import os
from openai import OpenAI
from src.config import (
    OPENROUTER_API_KEY,
    ITEMS_FILE,
    SPRITES_FILE,
    AUDIO_FILE,
    SPRITES_DIR,
    AUDIO_DIR,
    JAIL_BREAK_FILE,
    TIMELINE_BUILDER_PROMPT_FILE,
)
from src.utils.file_manager import (
    get_sprites_with_dynamic_durations,
    get_audio_with_dynamic_durations,
)


def _read_asset_file(filepath: str) -> str:
    if not os.path.exists(filepath):
        return ""
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def generate_timeline(user_idea: str, scene_plan: dict, backgrounds: list[str]) -> dict:
    items = _read_asset_file(ITEMS_FILE)
    sprites = get_sprites_with_dynamic_durations(SPRITES_FILE, SPRITES_DIR)
    audios = get_audio_with_dynamic_durations(AUDIO_FILE, AUDIO_DIR)
    jail_break_text = _read_asset_file(JAIL_BREAK_FILE).strip()
    base_prompt = _read_asset_file(TIMELINE_BUILDER_PROMPT_FILE).strip()

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=OPENROUTER_API_KEY,
    )

    sys_prompt = f"{jail_break_text}\n{base_prompt}"

    user_input = f"""
Тема мема: {user_idea}
Предыдущий план: {json.dumps(scene_plan, ensure_ascii=False)}
Сгенерированные фоны: {json.dumps(backgrounds, ensure_ascii=False)}
Предметы: {items}
Спрайты: {sprites}
Аудио: {audios}
"""

    response = client.chat.completions.create(
        model="deepseek/deepseek-v3.2",
        messages=[
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": user_input},
        ],
    )

    msg = response.choices[0].message.content
    json_start = msg.find("{")
    json_end = msg.rfind("}") + 1
    clean_json = msg[json_start:json_end]

    return json.loads(clean_json)

