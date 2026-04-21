import os
import re
import base64
import urllib.request
import concurrent.futures
import logging
from openai import OpenAI
from src.config import OPENROUTER_API_KEY

logger = logging.getLogger("melstroy_bot")


def _download_scene_image(scene: dict, task_dir: str, client: OpenAI) -> str | None:
    scene_num = scene.get("scene_number")
    prompt = f"{scene.get('background_prompt', '')}, vertical portrait format, 9:16 aspect ratio, mobile video format"

    try:
        img_response = client.chat.completions.create(
            model="black-forest-labs/flux.2-klein-4b",
            messages=[{"role": "user", "content": prompt}],
            extra_body={"modalities": ["image"]},
        )

        dump = img_response.model_dump()
        choices = dump.get("choices")

        if not choices:
            return None

        message_data = choices[0].get("message", {})
        img_data = None

        if message_data.get("images") and len(message_data["images"]) > 0:
            img_data = message_data["images"][0].get("image_url", {}).get("url")
        elif message_data.get("content"):
            urls = re.findall(r"(https?://[^\s\)]+)", message_data["content"])
            if urls:
                img_data = urls[0]

        if not img_data:
            return None

        filename = os.path.join(task_dir, f"scene_{scene_num}_bg.png")

        if img_data.startswith("data:image"):
            # Если картинка пришла в формате base64
            header, encoded = img_data.split(",", 1)
            with open(filename, "wb") as f:
                f.write(base64.b64decode(encoded))
        else:
            # Если это обычный URL
            req = urllib.request.Request(
                img_data, headers={"User-Agent": "Mozilla/5.0"}
            )
            with (
                urllib.request.urlopen(req) as response,
                open(filename, "wb") as out_file,
            ):
                out_file.write(response.read())

        return filename
    except Exception as e:
        logger.error(f"Ошибка загрузки изображения для сцены {scene_num}: {e}")
        return None


def generate_backgrounds(scene_plan: dict, task_dir: str) -> list[dict]:
    client = OpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1",
    )
    backgrounds = []
    scenes = scene_plan.get("scenes", [])

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = {
            executor.submit(_download_scene_image, scene, task_dir, client): scene
            for scene in scenes
        }
        for future in concurrent.futures.as_completed(futures):
            scene = futures[future]
            img_path = future.result()
            if img_path:
                backgrounds.append(
                    {"scene_number": scene.get("scene_number"), "filename": img_path}
                )

    # Возвращаем отсортированный по номеру сцен список, чтобы не сбить таймлайн
    return sorted(backgrounds, key=lambda x: x["scene_number"])

