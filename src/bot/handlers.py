import asyncio
import os
from aiogram import Router, types
from aiogram.filters import Command
from aiogram.types import FSInputFile

from src.services.scene_planner import generate_scene_plan
from src.services.image_generator import generate_backgrounds
from src.services.timeline_builder import generate_timeline
from src.services.video_renderer import create_video
from src.utils.file_manager import create_temp_dir, cleanup_temp_dir

router = Router()


async def update_progress_bar(status_msg: types.Message, state: dict):
    """
    Фоновая задача для красивого отображения прогресса.
    Обновляет сообщение каждые 10 секунд.
    """
    stages_info = {
        1: {"base": 0, "max": 33},
        2: {"base": 33, "max": 66},
        3: {"base": 66, "max": 98},
        4: {"base": 98, "max": 100},
    }

    ticks = 0
    last_stage = state["stage"]

    while state["running"]:
        current_stage = state["stage"]

        # Сброс тиков, если перешли на новый этап
        if current_stage != last_stage:
            ticks = 0
            last_stage = current_stage

        base_pct = stages_info.get(current_stage, {"base": 0})["base"]
        max_pct = stages_info.get(current_stage, {"max": 100})["max"]

        diff = max_pct - base_pct

        # Расчет "фейкового" прогресса внутри этапа (каждый тик = 10 сек)
        # Рассчитано на ~30 секунд на этап (3 тика)
        if ticks == 0:
            pct = base_pct
        elif ticks == 1:
            pct = base_pct + (diff * 0.33)
        elif ticks == 2:
            pct = base_pct + (diff * 0.66)
        else:
            # Если зависли на этапе дольше 30 сек, останавливаемся на 90% этого этапа
            pct = base_pct + (diff * 0.9)

        pct = int(pct)

        # Отрисовка красивого прогресс-бара из блоков
        bar_len = 12
        filled = int(bar_len * pct / 100)
        bar = "🟩" * filled + "⬜️" * (bar_len - filled)

        text = (
            f"🎬 <b>Создание шедевра...</b>\n\n"
            f"<b>Этап {current_stage}/3:</b> {state['text']}\n"
            f"{bar} <b>{pct}%</b>\n\n"
            f"💡 <i>Обычно генерация занимает около 1.5 минут.</i>"
        )

        try:
            await status_msg.edit_text(text, parse_mode="HTML")
        except Exception:
            # Игнорируем ошибки, если текст не изменился (Telegram API limit)
            pass

        # Ждем 10 секунд, но проверяем флаг running каждую секунду,
        # чтобы быстро завершить задачу, если генерация закончилась раньше.
        for _ in range(10):
            if not state["running"]:
                break
            await asyncio.sleep(1)

        ticks += 1


@router.message(Command("meme"))
async def generate_meme_command(message: types.Message):
    prompt = message.text.replace("/meme", "").strip()

    if not prompt:
        await message.reply(
            "Напиши идею для мема!\nНапример: <code>/meme когда препод поставил автомат</code>",
            parse_mode="HTML",
        )
        return

    status_msg = await message.reply("⏳ Принял запрос! Начинаю подготовку...")
    task_dir = create_temp_dir()

    # Состояние для отслеживания в прогресс-баре
    state = {
        "running": True,
        "stage": 1,
        "text": "Пишу гениальный сценарий и рисую фоны 🎨",
    }

    # Запускаем обновление интерфейса параллельно основной работе
    progress_task = asyncio.create_task(update_progress_bar(status_msg, state))

    try:
        # Этап 1: Сценарий и фоны
        scene_plan = await asyncio.to_thread(generate_scene_plan, prompt)
        backgrounds = await asyncio.to_thread(
            generate_backgrounds, scene_plan, task_dir
        )

        if not backgrounds:
            raise ValueError("Не удалось сгенерировать фоны")

        # Этап 2: Таймлайн
        state["stage"] = 2
        state["text"] = "Собираю таймлайн и синхронизирую реакции ⚙️"
        timeline = await asyncio.to_thread(
            generate_timeline, prompt, scene_plan, backgrounds
        )

        # Этап 3: Рендеринг видео
        state["stage"] = 3
        state["text"] = "Рендерю финальное видео (нагреваю видеокарту) 🎥🔥"
        video_path = await asyncio.to_thread(create_video, timeline, task_dir)

        # Завершение
        state["running"] = False
        await progress_task  # Дожидаемся остановки цикла прогресса

        if video_path and os.path.exists(video_path):
            try:
                await status_msg.edit_text(
                    "✅ <b>Видео готово! Загружаю в чат...</b>", parse_mode="HTML"
                )
            except Exception:
                pass

            video = FSInputFile(video_path)
            await message.reply_video(
                video=video, caption=f"Твоя идея: <i>{prompt}</i>", parse_mode="HTML"
            )
            await status_msg.delete()
        else:
            await status_msg.edit_text("❌ Ошибка при сборке видео. Попробуй еще раз.")

    except Exception as e:
        state["running"] = False
        await progress_task
        await status_msg.edit_text(f"❌ Произошла ошибка: {e}")
    finally:
        state["running"] = False
        cleanup_temp_dir(task_dir)

