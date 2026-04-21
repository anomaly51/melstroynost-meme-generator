import os
import logging
from moviepy.editor import (
    VideoFileClip,
    ImageClip,
    TextClip,
    CompositeVideoClip,
    AudioFileClip,
    CompositeAudioClip,
)
import moviepy.video.fx.all as vfx

logger = logging.getLogger("melstroy_bot")


def create_video(timeline: dict, task_dir: str) -> str:
    logger.info("Начинаю сборку видео...")
    W, H = 1080, 1920
    clips_to_render = []
    placed_items = []
    bg_audios = []

    try:
        for bg in timeline.get("backgrounds", []):
            bg_path = bg["filename"]
            if os.path.exists(bg_path):
                bg_clip = (
                    ImageClip(bg_path)
                    .set_start(bg["start_t"])
                    .set_end(bg["end_t"])
                    .resize(height=H, width=W)
                )
                clips_to_render.append(bg_clip)

        elements = timeline.get("timeline_elements", [])

        def get_z_index(el):
            z = el.get("transform", {}).get("z_index")
            if z is not None:
                return z
            el_type = el.get("type")
            if el_type == "text":
                return 99
            elif el_type == "item":
                return 10
            return 1

        elements.sort(key=get_z_index)

        for el in elements:
            el_type = el.get("type")
            start_t = el.get("start_t")
            end_t = el.get("end_t")
            transform = el.get("transform", {})

            x_pct = transform.get("x", 50) / 100.0
            y_pct = transform.get("y", 50) / 100.0
            scale_pct = transform.get("scale", 100) / 100.0

            if el_type == "sprite":
                sprite_path = os.path.join("assets/mell-pack", el["filename"])
                if os.path.exists(sprite_path):
                    raw_clip = VideoFileClip(sprite_path)
                    actual_duration = raw_clip.duration
                    requested_duration = end_t - start_t
                    if requested_duration > actual_duration:
                        end_t = start_t + actual_duration
                    clip = raw_clip.set_start(start_t).set_end(end_t)
                    clip_w, clip_h = clip.size
                    clip = clip.crop(
                        x1=int(clip_w * 0.15), y1=0, x2=int(clip_w * 0.85), y2=clip_h
                    )
                    clip = clip.fx(vfx.mask_color, color=[0, 255, 0], thr=120, s=15)
                    clip = clip.resize(width=W * scale_pct)
                    final_w, final_h = clip.size
                    clip = clip.set_position(
                        (W * x_pct - final_w / 2, H * y_pct - final_h / 2)
                    )
                    clips_to_render.append(clip)

            elif el_type == "item":
                item_path = os.path.join("assets/items-pack", el["filename"])
                if os.path.exists(item_path):
                    scale_pct = max(0.15, min(scale_pct, 0.30))
                    conflict = True
                    while conflict:
                        conflict = False
                        for p_start, p_end, px, py in placed_items:
                            if start_t < p_end and end_t > p_start:
                                if abs(x_pct - px) < 0.20 and abs(y_pct - py) < 0.20:
                                    x_pct += 0.20
                                    if x_pct > 0.85:
                                        x_pct = 0.15
                                        y_pct += 0.15
                                    conflict = True
                                    break
                    placed_items.append((start_t, end_t, x_pct, y_pct))
                    clip = (
                        ImageClip(item_path)
                        .set_start(start_t)
                        .set_end(end_t)
                        .resize(width=W * scale_pct)
                    )
                    final_w, final_h = clip.size
                    clip = clip.set_position(
                        (W * x_pct - final_w / 2, H * y_pct - final_h / 2)
                    )
                    clips_to_render.append(clip)

            elif el_type == "text":
                style = el.get("style", {})
                font_size = style.get("font_size", 70)
                text_color = style.get("color", "white")

                txt_bg = (
                    TextClip(
                        el["content"],
                        fontsize=font_size,
                        color="black",
                        font="Impact",
                        stroke_color="black",
                        stroke_width=6,
                        method="caption",
                        size=(W - 100, None),
                        align="center",
                    )
                    .set_start(start_t)
                    .set_end(end_t)
                )

                txt_fg = (
                    TextClip(
                        el["content"],
                        fontsize=font_size,
                        color=text_color,
                        font="Impact",
                        method="caption",
                        size=(W - 100, None),
                        align="center",
                    )
                    .set_start(start_t)
                    .set_end(end_t)
                )

                if transform.get("y"):
                    final_w, final_h = txt_bg.size
                    pos = (W * x_pct - final_w / 2, H * y_pct - final_h / 2)
                else:
                    pos = ("center", 150)

                txt_bg = txt_bg.set_position(pos)
                txt_fg = txt_fg.set_position(pos)

                clips_to_render.append(txt_bg)
                clips_to_render.append(txt_fg)

        for audio_el in timeline.get("audio_elements", []):
            audio_path = os.path.join("assets/audio-pack", audio_el["filename"])
            if os.path.exists(audio_path):
                start_t = audio_el.get("start_t", 0.0)
                end_t = audio_el.get("end_t")
                vol = audio_el.get("volume", 0.3)
                bgm = AudioFileClip(audio_path)
                req_duration = end_t - start_t
                if req_duration < bgm.duration:
                    bgm = bgm.subclip(0, req_duration)
                elif req_duration > bgm.duration:
                    end_t = start_t + bgm.duration
                bgm = bgm.set_start(start_t).set_end(end_t).volumex(vol)
                bg_audios.append(bgm)

        if clips_to_render:
            final_video = CompositeVideoClip(clips_to_render, size=(W, H))
            if bg_audios:
                all_audios = bg_audios
                if final_video.audio is not None:
                    all_audios.insert(0, final_video.audio)
                final_audio = CompositeAudioClip(all_audios)
                final_video = final_video.set_audio(final_audio)

            output_path = os.path.join(task_dir, "final_meme.mp4")
            final_video.write_videofile(
                output_path,
                fps=24,
                codec="libx264",
                audio_codec="aac",
                threads=4,
                logger=None,
            )
            return output_path

    except Exception as e:
        logger.error(f"Ошибка при рендере видео: {e}")
        return None

    return None

