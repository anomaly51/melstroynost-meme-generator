import os
import logging
from dotenv import load_dotenv

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] | %(filename)s:%(lineno)d | %(funcName)s | %(message)s",
    handlers=[logging.StreamHandler()],
)

logging.getLogger("aiogram").setLevel(logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)

logger = logging.getLogger("melstroy_bot")

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

ITEMS_DIR = os.path.join(ASSETS_DIR, "items-pack")
SPRITES_DIR = os.path.join(ASSETS_DIR, "mell-pack")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio-pack")

ITEMS_FILE = os.path.join(ITEMS_DIR, "description.json")
SPRITES_FILE = os.path.join(SPRITES_DIR, "description.json")
AUDIO_FILE = os.path.join(AUDIO_DIR, "description.json")

JAIL_BREAK_FILE = os.path.join(ASSETS_DIR, "jail_break_prompt.txt")
SCENE_PLANNER_PROMPT_FILE = os.path.join(ASSETS_DIR, "scene_planner_promts.txt")
TIMELINE_BUILDER_PROMPT_FILE = os.path.join(ASSETS_DIR, "timeline_builder_promts.txt")

