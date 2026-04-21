import os
import sys
import logging
import uuid
import shutil

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("main")


def run_script(script_name, task_dir):
    logger.info(f"Запуск скрипта: {script_name}...")
    exit_code = os.system(f"{sys.executable} {script_name} {task_dir}")
    if exit_code != 0:
        logger.error(f"Скрипт {script_name} завершился с ошибкой (код {exit_code}).")
        sys.exit(1)
    logger.info(f"Скрипт {script_name} успешно завершен.")


if __name__ == "__main__":
    logger.info("=== ЗАПУСК ГЕНЕРАЦИИ МЕМА ===")
    task_id = str(uuid.uuid4())
    task_dir = f"temp_{task_id}"
    os.makedirs(task_dir, exist_ok=True)
    try:
        run_script("generate_background_photo.py", task_dir)
        run_script("RenderVideo.py", task_dir)
        run_script("make_video.py", task_dir)
        logger.info(f"=== ГОТОВО! Финальное видео: {task_dir}/final_meme.mp4 ===")
    finally:
        pass

