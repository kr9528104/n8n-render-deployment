#!/usr/bin/env python3
"""Build one original 9:16 cartoon-story Short and optionally upload it to YouTube."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
QUEUE_PATH = ROOT / "automation" / "content_queue.json"
OUT_DIR = ROOT / "out"
WORK_DIR = ROOT / ".work"
W, H = 1080, 1920


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for item in candidates:
        if Path(item).exists():
            return ImageFont.truetype(item, size)
    return ImageFont.load_default()


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_robot(draw: ImageDraw.ImageDraw, cx: int, cy: int, scale: float = 1.0, glow: bool = False) -> None:
    def box(coords, radius, fill, outline=None, width=8):
        coords = tuple(int(v * scale) for v in coords)
        draw.rounded_rectangle(coords, radius=int(radius * scale), fill=fill, outline=outline, width=max(1, int(width * scale)))

    # Antenna and head
    draw.line((cx, cy - int(210 * scale), cx, cy - int(265 * scale)), fill="#D8E7FF", width=int(12 * scale))
    draw.ellipse((cx - int(23 * scale), cy - int(290 * scale), cx + int(23 * scale), cy - int(244 * scale)), fill="#FFE66D")
    box((cx - 145, cy - 210, cx + 145, cy + 65), 55, "#D9E8F7", "#526A86", 10)
    # Eyes
    eye_color = "#FFE66D" if glow else "#304A68"
    draw.ellipse((cx - int(85 * scale), cy - int(105 * scale), cx - int(35 * scale), cy - int(55 * scale)), fill=eye_color)
    draw.ellipse((cx + int(35 * scale), cy - int(105 * scale), cx + int(85 * scale), cy - int(55 * scale)), fill=eye_color)
    draw.arc((cx - int(55 * scale), cy - int(25 * scale), cx + int(55 * scale), cy + int(35 * scale)), 10, 170, fill="#526A86", width=int(9 * scale))
    # Body, arms and legs
    box((cx - 115, cy + 80, cx + 115, cy + 330), 45, "#8FC7E8", "#526A86", 10)
    draw.line((cx - int(115 * scale), cy + int(130 * scale), cx - int(205 * scale), cy + int(225 * scale)), fill="#D9E8F7", width=int(35 * scale))
    draw.line((cx + int(115 * scale), cy + int(130 * scale), cx + int(205 * scale), cy + int(225 * scale)), fill="#D9E8F7", width=int(35 * scale))
    draw.line((cx - int(60 * scale), cy + int(325 * scale), cx - int(90 * scale), cy + int(420 * scale)), fill="#D9E8F7", width=int(38 * scale))
    draw.line((cx + int(60 * scale), cy + int(325 * scale), cx + int(90 * scale), cy + int(420 * scale)), fill="#D9E8F7", width=int(38 * scale))
    draw.ellipse((cx - int(125 * scale), cy + int(400 * scale), cx - int(40 * scale), cy + int(445 * scale)), fill="#526A86")
    draw.ellipse((cx + int(40 * scale), cy + int(400 * scale), cx + int(125 * scale), cy + int(445 * scale)), fill="#526A86")
    draw.ellipse((cx - int(35 * scale), cy + int(160 * scale), cx + int(35 * scale), cy + int(230 * scale)), fill="#FFE66D" if glow else "#5B7C99")


def draw_star(draw: ImageDraw.ImageDraw, cx: int, cy: int, radius: int, fill: str) -> None:
    points = []
    for i in range(10):
        import math
        angle = -math.pi / 2 + i * math.pi / 5
        r = radius if i % 2 == 0 else radius * 0.42
        points.append((cx + int(math.cos(angle) * r), cy + int(math.sin(angle) * r)))
    draw.polygon(points, fill=fill)


def make_slide(item: dict, scene: dict, index: int, total: int, out_path: Path) -> None:
    img = Image.new("RGB", (W, H), "#101A3A")
    px = img.load()
    top = (13, 24, 58)
    bottom = (48, 33, 89)
    for y in range(H):
        t = y / H
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(W):
            px[x, y] = color
    d = ImageDraw.Draw(img, "RGBA")
    # Stars and moon
    for x, y, r in [(120, 180, 9), (900, 240, 7), (820, 610, 6), (210, 760, 6), (930, 930, 8), (160, 1100, 5)]:
        d.ellipse((x-r, y-r, x+r, y+r), fill=(255, 239, 170, 230))
    d.ellipse((790, 120, 950, 280), fill=(255, 236, 177, 245))
    d.ellipse((835, 95, 975, 245), fill=(29, 39, 83, 255))
    # Scene art
    if index in (0, 1, 2, 3, 4):
        draw_robot(d, 540, 850, 1.0, glow=(index == 3))
    if "star" in item["id"]:
        draw_star(d, 800 if index < 3 else 720, 1040 if index < 3 else 820, 100 if index < 3 else 120, "#FFE66D")
    else:
        # moonseed / rover scene: seed and sprout
        d.ellipse((760, 930, 900, 1070), fill="#7ED6A5", outline="#E4FFE9", width=8)
        d.line((830, 940, 830, 800), fill="#7ED6A5", width=18)
        d.ellipse((770, 820, 840, 870), fill="#7ED6A5")
        d.ellipse((820, 780, 900, 840), fill="#7ED6A5")
    # Top label
    d.rounded_rectangle((64, 70, 500, 145), radius=32, fill=(255, 255, 255, 28), outline=(255, 255, 255, 75), width=2)
    d.text((92, 88), "ORIGINAL MINI CARTOON", font=font(28, True), fill="#DDEBFF")
    d.text((64, 160), f"{index + 1:02d} / {total:02d}", font=font(26, True), fill="#FFE66D")
    # Text card
    d.rounded_rectangle((55, 1190, 1025, 1830), radius=54, fill=(8, 13, 34, 232), outline=(255, 255, 255, 50), width=3)
    heading = scene.get("heading", "")
    body = scene.get("body", "")
    d.text((105, 1260), heading, font=font(64, True), fill="#FFE66D")
    lines = wrap(d, body, font(46, True), 850)
    y = 1385
    for line in lines[:5]:
        d.text((105, y), line, font=font(46, True), fill="#FFFFFF")
        y += 70
    d.text((105, 1760), "MAX AI • SHORT STORY", font=font(24, True), fill="#9EB4D8")
    img.save(out_path, quality=95)


def get_audio_duration(path: Path) -> float:
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True)
    return max(1.0, float(result.strip()))


def build_video(item: dict) -> Path:
    OUT_DIR.mkdir(exist_ok=True)
    WORK_DIR.mkdir(exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", item["id"].lower()).strip("-")
    scene_dir = WORK_DIR / slug
    scene_dir.mkdir(parents=True, exist_ok=True)
    scenes = item["scenes"]
    narration = " ".join([item.get("hook", "")] + [s.get("narration", s.get("body", "")) for s in scenes] + [item.get("cta", "")]).strip()
    audio = scene_dir / "narration.wav"
    run(["espeak-ng", "-v", "en-us+f3", "-s", "155", "-w", str(audio), narration])
    duration = get_audio_duration(audio)
    list_file = scene_dir / "slides.txt"
    lines = []
    slide_paths = []
    for i, scene in enumerate(scenes):
        slide = scene_dir / f"slide-{i:02d}.png"
        make_slide(item, scene, i, len(scenes), slide)
        slide_paths.append(slide)
    per_slide = duration / len(slide_paths)
    for slide in slide_paths:
        lines.append(f"file '{slide.as_posix()}'")
        lines.append(f"duration {per_slide:.3f}")
    lines.append(f"file '{slide_paths[-1].as_posix()}'")
    list_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    output = OUT_DIR / f"{slug}.mp4"
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(list_file),
        "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
        "-vf", "scale=1080:1920,fps=30,format=yuv420p",
        "-t", f"{duration:.2f}", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "23", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", str(output)
    ])
    return output


def upload_video(item: dict, video: Path) -> str:
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    client_id = os.environ["YT_CLIENT_ID"]
    client_secret = os.environ["YT_CLIENT_SECRET"]
    refresh_token = os.environ["YT_REFRESH_TOKEN"]
    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    creds.refresh(Request())
    youtube = build("youtube", "v3", credentials=creds, cache_discovery=False)
    auto_publish = os.environ.get("YT_AUTO_PUBLISH", "false").lower() == "true"
    privacy = "public" if auto_publish else "private"
    body = {
        "snippet": {
            "title": item["title"][:100],
            "description": (item.get("description", "") + "\n\n" + item.get("cta", "") + "\n#Shorts")[:5000],
            "tags": item.get("tags", [])[:500],
            "categoryId": "24",
        },
        "status": {"privacyStatus": privacy},
    }
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=MediaFileUpload(str(video), mimetype="video/mp4", resumable=True),
    )
    response = request.execute()
    return response["id"]


def main() -> int:
    if not QUEUE_PATH.exists():
        print("Content queue not found.")
        return 1
    data = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    items = data.get("items", [])
    item = next((x for x in items if x.get("status") == "queued"), None)
    if not item:
        print("No queued content. Add an item with status='queued'.")
        return 0
    if len(item.get("scenes", [])) < 3:
        print("Each Short needs at least three scenes.")
        return 1
    video = build_video(item)
    print(f"VIDEO_READY={video}")
    required = ["YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"]
    if all(os.environ.get(k) for k in required):
        video_id = upload_video(item, video)
        auto_publish = os.environ.get("YT_AUTO_PUBLISH", "false").lower() == "true"
        item["status"] = "published" if auto_publish else "uploaded_private"
        item["youtube_video_id"] = video_id
        item["youtube_url"] = f"https://www.youtube.com/watch?v={video_id}"
        print(f"YOUTUBE_URL={item['youtube_url']}")
    else:
        item["status"] = "generated"
        print("YouTube OAuth secrets missing: video generated only; no upload attempted.")
    item["output_file"] = str(video.relative_to(ROOT))
    QUEUE_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
