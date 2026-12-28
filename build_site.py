#!/usr/bin/env python3
import json
import shutil
import zipfile
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

BASE_DIR = Path(__file__).resolve().parent
PHOTOS_DIR = BASE_DIR / "photos"
DIST_DIR = BASE_DIR / "dist"
PIXEL_DIR = DIST_DIR / "assets" / "pixel"
ORIG_DIR = DIST_DIR / "assets" / "orig"

# Pillow version compatibility (Ubuntu 22.04 / 24.04+)
RESAMPLE_LANCZOS = getattr(Image, "Resampling", Image).LANCZOS
RESAMPLE_NEAREST = getattr(Image, "Resampling", Image).NEAREST
QUANTIZE_MEDIANCUT = getattr(Image, "Quantize", Image).MEDIANCUT
DITHER_NONE = getattr(Image, "Dither", Image).NONE

PHOTO_META = {
    "Screenshot_2026-12-27-08-18-58-692_com.facebook.orca.jpg": {
        "title": "Swikriti & Maa — Purest Love",
        "category": "Maa & Swikriti",
        "date_label": "Featured Tribute",
        "caption": "म छु जस्तो लागेको दिन म तिमिलाई सम्झन्छु। A mother's warm kiss, a red scarf, and the brightest smile in the world.",
        "note": "Inspired by the story paired with Piku Theme — pure, unfiltered love.",
        "crop_story": True,
        "featured": True,
        "winter_strip": False,
    },
    "IMG_20260102_201053.jpg": {
        "title": "Cozy Winter Talks with Maa",
        "category": "Maa & Swikriti",
        "date_label": "Winter Evening · 1/3",
        "caption": "Pink beanie, warm sweaters, and Swikriti making the cutest playful expression right beside Mom.",
        "note": "The quiet evenings at home are always the ones remembered longest.",
        "crop_story": False,
        "featured": False,
        "winter_strip": True,
    },
    "IMG_20260102_201056.jpg": {
        "title": "Always Reaching for Maa's Hand",
        "category": "Maa & Swikriti",
        "date_label": "Winter Evening · 2/3",
        "caption": "No matter how grown up you get, resting a hand on Maa's arm brings instant comfort.",
        "note": "Gentle care flowing effortlessly between mother and daughter.",
        "crop_story": False,
        "featured": False,
        "winter_strip": True,
    },
    "IMG_20260102_201058.jpg": {
        "title": "Heart-to-Heart Beside Mom",
        "category": "Maa & Swikriti",
        "date_label": "Winter Evening · 3/3",
        "caption": "Home is never just a place—it's sitting right next to Maa.",
        "note": "Candid, warm, and deeply genuine.",
        "crop_story": False,
        "featured": False,
        "winter_strip": True,
    },
    "Messenger_creation_7043101412814410733.jpeg": {
        "title": "Maa in Red & Her Two Stars",
        "category": "Maa & Swikriti",
        "date_label": "Festive Celebration",
        "caption": "Radiant in a red-and-gold saree and green pote, standing proudly behind her two daughters.",
        "note": "Grace, tradition, and a mother's pride shining in one frame.",
        "crop_story": False,
        "featured": False,
        "winter_strip": False,
    },
    "DSC08357.jpg": {
        "title": "Tika, Laughter & Sibling Joy",
        "category": "Family & Festivals",
        "date_label": "Festival Day",
        "caption": "Red tika on every forehead, bright embroidered kurtas, and Swikriti's unstoppable laugh with her brother and sister.",
        "note": "The kind of happiness only siblings can create.",
        "crop_story": False,
        "featured": False,
        "winter_strip": False,
    },
    "Messenger_creation_7043101412815780380.jpeg": {
        "title": "Baba & His Little Girls",
        "category": "Childhood & Baba",
        "date_label": "Family Gathering",
        "caption": "Leaning lovingly over Baba's shoulders—his sharp suit, red tika, and two proud daughters.",
        "note": "Quiet strength and unconditional protection from Dad.",
        "crop_story": False,
        "featured": False,
        "winter_strip": False,
    },
    "smileee swiku.jpg": {
        "title": "Little Swikriti's Sunshine Smile",
        "category": "Childhood & Baba",
        "date_label": "Childhood Treasure",
        "caption": "Short bob hair, tiny tika, butterfly sweater, and that exact same eyes-closed happy smile.",
        "note": "Proof her sunshine spirit has been shining since day one.",
        "crop_story": False,
        "featured": False,
        "winter_strip": False,
    },
    "pol12.jpg": {
        "title": "Tiny Swikriti & Baba at Home",
        "category": "Childhood & Baba",
        "date_label": "At Home",
        "caption": "Hands on hips with full confidence while Baba chats on the phone right behind her.",
        "note": "Pure childhood charm that still makes everyone smile.",
        "crop_story": False,
        "featured": False,
        "winter_strip": False,
    },
    "IMG-20251213-WA0116.jpg": {
        "title": "Golden Hour Sister Squish",
        "category": "Sisters",
        "date_label": "Sunny Afternoon",
        "caption": "Warm brick walls, cozy knitwear, glasses, and cheek-to-cheek sister love.",
        "note": "A sister is your closest confidante and favorite photo partner.",
        "crop_story": False,
        "featured": False,
        "winter_strip": False,
    },
    "IMG-20251213-WA0317.jpg": {
        "title": "Best Friends for Life",
        "category": "Sisters",
        "date_label": "Sunny Afternoon",
        "caption": "Playful glances, warm sunlight, and an unbreakable sisterly bond.",
        "note": "Two hearts sharing the same childhood and endless laughter.",
        "crop_story": False,
        "featured": False,
        "winter_strip": False,
    },
}


def crop_story(img: Image.Image) -> Image.Image:
    w, h = img.size
    return img.crop((0, int(h * 0.25), w, int(h * 0.77)))


def make_hd_pixel_art(img: Image.Image, grid_w: int = 190, colors: int = 64) -> Image.Image:
    """High-clarity face-preserving pixel art without noisy dithering."""
    rgb = img.copy()
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=1.2, percent=115, threshold=2))
    rgb = ImageEnhance.Color(rgb).enhance(1.12)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.06)

    w, h = rgb.size
    target_w = min(900, max(540, w))
    gw = max(60, min(grid_w, target_w))
    gh = max(60, int(gw * (h / w)))

    small = rgb.resize((gw, gh), RESAMPLE_LANCZOS)
    quant = small.quantize(colors=colors, method=QUANTIZE_MEDIANCUT, dither=DITHER_NONE).convert("RGB")

    px_scale = max(2, round(target_w / gw))
    out_w = min(960, gw * px_scale)
    out_h = max(1, int(out_w * (gh / gw)))
    return quant.resize((out_w, out_h), RESAMPLE_NEAREST)


def resize_original(img: Image.Image, max_side: int = 960) -> Image.Image:
    w, h = img.size
    scale = min(max_side / max(w, h), 1.0)
    return img.resize((max(1, int(w * scale)), max(1, int(h * scale))), RESAMPLE_LANCZOS)


def build():
    PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    PIXEL_DIR.mkdir(parents=True, exist_ok=True)
    ORIG_DIR.mkdir(parents=True, exist_ok=True)

    exts = {".jpg", ".jpeg", ".png", ".webp"}
    files = [p for p in PHOTOS_DIR.iterdir() if p.is_file() and p.suffix.lower() in exts]
    if not files:
        print(f"No photos found in: {PHOTOS_DIR}")
        print("Copy your uploaded photos into that folder and run `python3 build_site.py` again.")
        return

    def sort_key(p: Path):
        m = PHOTO_META.get(p.name, {})
        if m.get("featured"):
            return (0, p.name)
        if m.get("category") == "Maa & Swikriti":
            return (1, p.name)
        if p.name in PHOTO_META:
            return (2, p.name)
        return (3, p.name)

    files.sort(key=sort_key)

    manifest = []
    zip_path = DIST_DIR / "assets" / "swikriti_maa_pixel_pack.zip"

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for idx, p in enumerate(files, start=1):
            img = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
            meta = PHOTO_META.get(
                p.name,
                {
                    "title": p.stem.replace("_", " ").replace("-", " ").title(),
                    "category": "Family & Festivals",
                    "date_label": "Cherished Memory",
                    "caption": "A special family moment crafted in crisp HD pixel art.",
                    "note": "Part of Swikriti & Maa's Pixel Memory Studio.",
                    "crop_story": False,
                    "featured": False,
                    "winter_strip": False,
                },
            )
            if meta.get("crop_story"):
                img = crop_story(img)

            slug = f"memory_{idx:02d}"
            pix_img = make_hd_pixel_art(img, grid_w=190, colors=64)
            orig_img = resize_original(img, max_side=960)

            pix_rel = f"assets/pixel/{slug}_pixel_hd.png"
            orig_rel = f"assets/orig/{slug}_orig.jpg"
            pix_out = DIST_DIR / pix_rel
            orig_out = DIST_DIR / orig_rel

            pix_img.save(pix_out, format="PNG", optimize=True)
            orig_img.save(orig_out, format="JPEG", quality=86, optimize=True)

            safe_title = "".join(c if c.isalnum() or c in " -_" else "" for c in meta["title"]).strip().replace(" ", "_")
            zf.write(pix_out, arcname=f"{idx:02d}_{safe_title}_pixel_hd.png")

            manifest.append(
                {
                    "id": idx - 1,
                    "slug": slug,
                    "pixelUrl": pix_rel,
                    "origUrl": orig_rel,
                    "downloadName": f"{safe_title}_pixel_hd.png",
                    **meta,
                }
            )
            print(f"[ok] {p.name} -> {pix_rel}")

    html = HTML_TEMPLATE.replace("__MANIFEST__", json.dumps(manifest, ensure_ascii=False))
    (DIST_DIR / "index.html").write_text(html, encoding="utf-8")

    print("\nBuild complete!")
    print(f"Publish folder ready at: {DIST_DIR}")
    print("-> Drag & drop 'dist' onto https://app.netlify.com/drop for an instant worldwide link.")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Swikriti & Maa — HD Pixel Memory Studio</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;700&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #120a12;
    --card: #221423;
    --card2: #2c1a2d;
    --border: rgba(255, 173, 198, 0.22);
    --pink: #ff5d8f;
    --rose: #ffb3c6;
    --gold: #ffd166;
    --text: #fff2f6;
    --muted: #cab0bc;
    --radius: 18px;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: "Plus Jakarta Sans", "Noto Sans Devanagari", system-ui, sans-serif;
    color: var(--text);
    background:
      radial-gradient(circle at 12% 8%, rgba(255,93,143,.18), transparent 36%),
      radial-gradient(circle at 88% 12%, rgba(255,209,102,.13), transparent 34%),
      linear-gradient(180deg, #120a12 0%, #1a0f1b 100%);
    min-height: 100vh;
    overflow-x: hidden;
  }

  /* Header */
  .topbar {
    position: sticky; top: 0; z-index: 40;
    backdrop-filter: blur(14px);
    background: rgba(18, 10, 18, 0.86);
    border-bottom: 1px solid var(--border);
    padding: 12px 18px;
  }
  .topbar-inner {
    max-width: 1180px; margin: 0 auto;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  }
  .brand { display: flex; align-items: center; gap: 12px; }
  .brand-icon {
    width: 42px; height: 42px; border-radius: 13px;
    background: linear-gradient(135deg, var(--pink), #ad1853);
    display: grid; place-items: center; font-size: 20px;
    box-shadow: 0 6px 20px rgba(255,93,143,.35);
  }
  .brand h1 { font-size: 1.12rem; color: #ffe3ec; }
  .brand p { font-size: .78rem; color: var(--muted); }
  .top-btns { display: flex; gap: 8px; flex-wrap: wrap; }

  /* Tabs */
  .tabs-wrap { max-width: 1180px; margin: 16px auto 0; padding: 0 16px; }
  .tabs {
    display: flex; flex-wrap: wrap; gap: 8px;
    background: rgba(34,20,35,.88); padding: 8px;
    border-radius: 16px; border: 1px solid var(--border);
  }
  .tab-btn {
    flex: 1 1 150px; border: none; background: transparent; color: var(--muted);
    padding: 11px 12px; border-radius: 12px; font-weight: 700; font-size: .88rem;
    cursor: pointer; transition: .2s;
  }
  .tab-btn:hover { color: #fff; background: rgba(255,93,143,.15); }
  .tab-btn.active {
    background: linear-gradient(135deg, #de3b6e, #9c1b4a); color: #fff;
    box-shadow: 0 4px 16px rgba(222,59,110,.35);
  }

  main { max-width: 1180px; margin: 18px auto 64px; padding: 0 16px; }
  .panel { display: none; animation: fade .28s ease; }
  .panel.active { display: block; }
  @keyframes fade { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }

  /* Buttons & Pills */
  .btn {
    border: none; border-radius: 12px; padding: 10px 15px; font-weight: 700; font-size: .86rem;
    cursor: pointer; color: #fff; background: linear-gradient(135deg, #de3b6e, #9c1b4a);
    text-decoration: none; display: inline-flex; align-items: center; justify-content: center; gap: 6px;
    transition: transform .15s, filter .15s;
  }
  .btn:hover { transform: translateY(-1px); filter: brightness(1.08); }
  .btn-soft { background: #372138; border: 1px solid var(--border); }
  .btn-green { background: linear-gradient(135deg, #27916a, #1c6b4e); }
  .btn-gold { background: linear-gradient(135deg, #d99926, #9e6510); }
  .pill {
    display: inline-block; padding: 4px 11px; border-radius: 999px; font-size: .74rem; font-weight: 700;
    background: rgba(255,93,143,.18); color: var(--rose); border: 1px solid rgba(255,93,143,.35);
  }

  /* Cards */
  .card {
    background: rgba(34,20,35,.92); border: 1px solid var(--border);
    border-radius: var(--radius); padding: 20px; box-shadow: 0 12px 32px rgba(0,0,0,.35);
  }
  .hero-grid { display: grid; grid-template-columns: 1.05fr 1fr; gap: 22px; align-items: center; }
  @media (max-width: 860px) { .hero-grid { grid-template-columns: 1fr; } }

  .frame {
    position: relative; background: #0c060c; border: 3px solid #a82c55; border-radius: 16px;
    overflow: hidden; box-shadow: 0 0 0 4px rgba(255,93,143,.14), 0 14px 32px rgba(0,0,0,.5);
    cursor: pointer;
  }
  .frame img {
    width: 100%; max-height: 480px; object-fit: contain; display: block;
    image-rendering: pixelated; background: #0a050a;
  }
  .frame img.smooth { image-rendering: auto; }
  .frame-hint {
    position: absolute; bottom: 10px; right: 10px; background: rgba(18,10,18,.8);
    padding: 5px 10px; border-radius: 999px; font-size: .74rem; color: var(--rose);
    border: 1px solid var(--border); pointer-events: none;
  }

  .quote-box {
    margin: 14px 0; padding: 15px 16px; border-radius: 14px;
    background: linear-gradient(135deg, rgba(255,93,143,.15), rgba(255,209,102,.08));
    border-left: 4px solid var(--gold); line-height: 1.7; font-size: 1.02rem;
  }
  .quote-sub { font-size: .84rem; color: var(--muted); margin-top: 6px; font-style: italic; }

  .meter-head { display: flex; justify-content: space-between; font-size: .85rem; font-weight: 700; color: var(--rose); margin: 14px 0 6px; }
  .meter-track { height: 15px; background: #140b14; border-radius: 999px; overflow: hidden; border: 1px solid var(--border); }
  .meter-bar { height: 100%; width: 0%; background: linear-gradient(90deg, #ff4d79, #ffd166); transition: width .35s ease; }

  .sec-title { font-size: 1.12rem; margin: 24px 0 12px; color: #ffe0ea; }
  .grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; }

  /* Gallery */
  .filters { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 16px; }
  .f-pill {
    border: 1px solid var(--border); background: var(--card); color: var(--muted);
    padding: 8px 14px; border-radius: 999px; font-weight: 700; font-size: .82rem; cursor: pointer;
  }
  .f-pill.active, .f-pill:hover { background: var(--pink); color: #fff; border-color: transparent; }

  .gallery { display: grid; grid-template-columns: repeat(auto-fill, minmax(265px, 1fr)); gap: 16px; }
  .p-card {
    background: var(--card); border: 1px solid var(--border); border-radius: 16px;
    overflow: hidden; display: flex; flex-direction: column; transition: transform .2s, border-color .2s;
  }
  .p-card:hover { transform: translateY(-3px); border-color: rgba(255,93,143,.55); }
  .p-thumb {
    width: 100%; height: 230px; object-fit: cover; background: #0c060c;
    image-rendering: pixelated; cursor: pointer;
  }
  .p-body { padding: 14px; display: flex; flex-direction: column; gap: 7px; flex: 1; }
  .p-body h3 { font-size: .98rem; color: #ffe0ea; }
  .p-body p { font-size: .82rem; color: var(--muted); line-height: 1.45; flex: 1; }
  .p-foot { display: flex; gap: 8px; margin-top: 6px; }
  .p-foot .btn { flex: 1; padding: 8px; font-size: .78rem; }

  /* Pixel Studio */
  .studio-grid { display: grid; grid-template-columns: 310px 1fr; gap: 20px; align-items: start; }
  @media (max-width: 860px) { .studio-grid { grid-template-columns: 1fr; } }
  .ctrl { margin-bottom: 16px; }
  .ctrl label { display: flex; justify-content: space-between; font-size: .84rem; font-weight: 700; color: var(--rose); margin-bottom: 6px; }
  .ctrl select {
    width: 100%; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--border);
    background: #140b14; color: #fff; font-weight: 600;
  }
  .ctrl input[type="range"] { width: 100%; accent-color: var(--pink); }
  .canvas-box {
    background: #0c060c; border: 2px solid #9c274e; border-radius: 16px; padding: 12px;
    display: grid; place-items: center; min-height: 360px;
  }
  #studioCanvas { max-width: 100%; max-height: 520px; border-radius: 10px; image-rendering: pixelated; }

  /* Family & Timeline */
  .member-card {
    background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 18px;
    display: flex; flex-direction: column; gap: 8px;
  }
  .member-badge { font-size: 1.8rem; }
  .member-card h3 { color: #ffe0ea; font-size: 1.05rem; }
  .member-card p { font-size: .85rem; color: var(--muted); line-height: 1.55; }
  .timeline { margin-top: 14px; border-left: 3px solid rgba(255,93,143,.45); padding-left: 18px; display: grid; gap: 14px; }
  .t-item { position: relative; background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 14px 16px; }
  .t-item::before {
    content: ""; position: absolute; left: -26px; top: 18px; width: 12px; height: 12px;
    border-radius: 50%; background: var(--gold); box-shadow: 0 0 10px var(--gold);
  }
  .t-item h4 { color: var(--rose); font-size: .95rem; margin-bottom: 4px; }
  .t-item p { font-size: .84rem; color: var(--muted); line-height: 1.5; }

  /* Surprises & Downloads */
  .gift-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
  .gift-box {
    background: linear-gradient(145deg, #2b172c, #1d101e); border: 1px solid rgba(255,209,102,.32);
    border-radius: 16px; padding: 22px 16px; text-align: center; cursor: pointer;
    transition: transform .2s, box-shadow .2s;
  }
  .gift-box:hover { transform: translateY(-4px); box-shadow: 0 10px 26px rgba(255,93,143,.28); }
  .gift-emoji { font-size: 2.5rem; margin-bottom: 8px; display: block; }
  .gift-box h3 { color: var(--gold); font-size: 1rem; margin-bottom: 4px; }
  .gift-box p { font-size: .82rem; color: var(--muted); }

  /* Modal & Lightbox */
  .overlay {
    position: fixed; inset: 0; z-index: 90; background: rgba(8,4,8,.84);
    backdrop-filter: blur(8px); display: none; place-items: center; padding: 18px;
  }
  .overlay.open { display: grid; }
  .modal {
    max-width: 500px; width: 100%; background: #241425; border: 1px solid rgba(255,173,198,.38);
    border-radius: 20px; padding: 24px; text-align: center; box-shadow: 0 18px 48px rgba(0,0,0,.6);
  }
  .modal h2 { color: var(--gold); margin-bottom: 10px; font-size: 1.25rem; }
  .modal p { color: #fce8ee; line-height: 1.7; font-size: .95rem; white-space: pre-line; margin-bottom: 18px; }

  .lightbox {
    max-width: 820px; width: 100%; background: #1e1120; border: 1px solid var(--border);
    border-radius: 20px; padding: 18px; display: flex; flex-direction: column; gap: 12px;
  }
  .lightbox img {
    width: 100%; max-height: 62vh; object-fit: contain; background: #0a050a;
    border-radius: 12px; image-rendering: pixelated;
  }
  .lightbox img.smooth { image-rendering: auto; }
  .lb-bar { display: flex; flex-wrap: wrap; gap: 8px; justify-content: space-between; align-items: center; }

  /* Floating Sparkles */
  .spark {
    position: fixed; pointer-events: none; z-index: 120; font-size: 18px;
    animation: rise 1.1s ease-out forwards;
  }
  @keyframes rise {
    0% { opacity: 1; transform: translate(0, 0) scale(1); }
    100% { opacity: 0; transform: translate(var(--dx), -70px) scale(1.35); }
  }
</style>
</head>
<body>

<header class="topbar">
  <div class="topbar-inner">
    <div class="brand">
      <div class="brand-icon">♥</div>
      <div>
        <h1>Swikriti & Maa — HD Pixel Memory Studio</h1>
        <p>Dedicated to the endless love of Maa, Swikriti & family</p>
      </div>
    </div>
    <div class="top-btns">
      <button class="btn btn-gold" onclick="openRandomSurprise()">🎁 Surprise Note</button>
      <a class="btn btn-green" href="assets/swikriti_maa_pixel_pack.zip" download>⬇ Download All (.zip)</a>
    </div>
  </div>
</header>

<div class="tabs-wrap">
  <nav class="tabs">
    <button class="tab-btn active" data-tab="tribute">❤️ Maa & Swikriti</button>
    <button class="tab-btn" data-tab="gallery">🖼️ Pixel Gallery</button>
    <button class="tab-btn" data-tab="studio">🎨 HD Pixel Studio</button>
    <button class="tab-btn" data-tab="family">👨‍👩‍👧‍👦 Family Circle</button>
    <button class="tab-btn" data-tab="downloads">🎁 Surprises & Downloads</button>
  </nav>
</div>

<main>
  <!-- TAB 1: MAA & SWIKRITI -->
  <section id="tab-tribute" class="panel active">
    <div class="card hero-grid">
      <div class="frame" id="heroFrame" title="Click for sparkles!">
        <img id="heroImg" alt="Swikriti & Maa HD Pixel Art" />
        <span class="frame-hint">Tap photo for sparkles ✨</span>
      </div>
      <div>
        <span class="pill">★ Featured Mother & Daughter Tribute</span>
        <h2 id="heroTitle" style="margin:10px 0 6px;font-size:1.55rem;color:#ffe0ea;">Swikriti & Maa</h2>
        <p id="heroCaption" style="color:var(--muted);line-height:1.6;font-size:.94rem;"></p>

        <div class="quote-box">
          “म छु जस्तो लागेको दिन म तिमिलाई सम्झन्छु।<br>
          मर्छु जस्तो लागेको दिन म तिमिलाई सम्झन्छु।”
          <div class="quote-sub">Whether on days full of life or moments that feel heavy, Maa is always the first thought in the heart.</div>
        </div>

        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px;">
          <button class="btn" onclick="sendHug()">♥ Send Warm Hug</button>
          <button class="btn btn-soft" id="heroToggleBtn" onclick="toggleHeroMode()">View Original</button>
          <a class="btn btn-green" id="heroDownloadBtn" download>⬇ Save HD Pixel Art</a>
        </div>

        <div class="meter-head">
          <span>Maa & Swikriti Love Meter</span>
          <span id="lovePct">0%</span>
        </div>
        <div class="meter-track"><div class="meter-bar" id="loveBar"></div></div>
      </div>
    </div>

    <h3 class="sec-title">🧣 Cozy Winter Evenings Together</h3>
    <div class="grid-3" id="winterStrip"></div>
  </section>

  <!-- TAB 2: GALLERY -->
  <section id="tab-gallery" class="panel">
    <div class="filters" id="filterBar"></div>
    <div class="gallery" id="galleryGrid"></div>
  </section>

  <!-- TAB 3: LIVE HD PIXEL STUDIO -->
  <section id="tab-studio" class="panel">
    <div class="studio-grid">
      <div class="card">
        <h2 style="font-size:1.15rem;color:#ffe0ea;margin-bottom:14px;">🎨 Live Face-Clarity Studio</h2>
        <div class="ctrl">
          <label><span>Choose Family Photo</span></label>
          <select id="studioSelect"></select>
        </div>
        <div class="ctrl">
          <label><span>Face Clarity (Pixel Grid)</span><span id="valClarity">185 px</span></label>
          <input type="range" id="rangeClarity" min="70" max="240" value="185" />
        </div>
        <div class="ctrl">
          <label><span>Color Warmth</span><span id="valWarmth">112%</span></label>
          <input type="range" id="rangeWarmth" min="85" max="145" value="112" />
        </div>
        <div class="ctrl">
          <label><span>Before / After Split Curtain</span><span id="valSplit">100% Pixel</span></label>
          <input type="range" id="rangeSplit" min="0" max="100" value="100" />
        </div>
        <p style="font-size:.8rem;color:var(--muted);line-height:1.5;margin-bottom:14px;">
          Slide the <strong>Split Curtain</strong> left/right to compare the real photo and crisp HD pixel art side by side.
        </p>
        <button class="btn btn-green" style="width:100%;" onclick="downloadStudioCanvas()">💾 Download This Custom HD PNG</button>
      </div>
      <div class="canvas-box">
        <canvas id="studioCanvas"></canvas>
      </div>
    </div>
  </section>

  <!-- TAB 4: FAMILY CIRCLE -->
  <section id="tab-family" class="panel">
    <div class="grid-3">
      <div class="member-card">
        <span class="member-badge">🌺</span>
        <h3>Maa — Heart of the Home</h3>
        <p>From radiant festive red sarees and green pote to warm pink-beanie winter evenings, Maa is Swikriti's safest place, loudest cheerleader, and greatest blessing.</p>
      </div>
      <div class="member-card">
        <span class="member-badge">✨</span>
        <h3>Swikriti — Pure Sunshine</h3>
        <p>From her childhood butterfly-sweater grin to her joyful laugh today, Swikriti lights up every room—and holds onto her family with her whole heart.</p>
      </div>
      <div class="member-card">
        <span class="member-badge">💛</span>
        <h3>Didi (Sister) — Built-in Best Friend</h3>
        <p>Golden-hour cheek squishes, cozy knit sweaters, and festival days side by side—a lifelong confidante who shares every chapter.</p>
      </div>
      <div class="member-card">
        <span class="member-badge">🎉</span>
        <h3>Brother — Festival Partner-in-Crime</h3>
        <p>Big smiles, bright red tika, and effortless sibling energy that turns every family gathering into a celebration.</p>
      </div>
      <div class="member-card">
        <span class="member-badge">🛡️</span>
        <h3>Baba (Father) — Quiet Strength</h3>
        <p>From everyday moments at home to proudly carrying his daughters' love on his shoulders—always steady, protective, and deeply loved.</p>
      </div>
    </div>

    <h3 class="sec-title">🕰️ Memory Timeline</h3>
    <div class="timeline">
      <div class="t-item">
        <h4>Childhood Sunshine</h4>
        <p>Little Swikriti in her pink butterfly top—big eyes-closed smile outdoors and hands-on-hips confidence beside Baba at home.</p>
      </div>
      <div class="t-item">
        <h4>Festive Blessings & Family Pride</h4>
        <p>Red tika, Maa glowing in red-and-gold saree with her two daughters, Baba smiling in his suit, and joyful laughs with brother and sister.</p>
      </div>
      <div class="t-item">
        <h4>Golden Hour Sister Moments</h4>
        <p>Warm sunlight, brick walls, glasses, and playful cheek-to-cheek selfies capturing an unbreakable sister bond.</p>
      </div>
      <div class="t-item">
        <h4>Swikriti & Maa — Forever Close</h4>
        <p>Cozy winter evenings holding Maa's hand and that unforgettable red-scarf cheek kiss—a bond that only grows deeper every year.</p>
      </div>
    </div>
  </section>

  <!-- TAB 5: SURPRISES & DOWNLOADS -->
  <section id="tab-downloads" class="panel">
    <h3 class="sec-title" style="margin-top:0;">🎁 Tap Any Mystery Box for a Surprise</h3>
    <div class="gift-grid" id="giftGrid"></div>

    <div class="card" style="margin-top:22px;">
      <h3 style="color:#ffe0ea;margin-bottom:8px;">📲 Download Center (Works on Any Phone or Laptop)</h3>
      <p style="color:var(--muted);font-size:.9rem;line-height:1.6;margin-bottom:14px;">
        Save every high-clarity pixel-art portrait in one tap, or share this link with Swikriti, Maa, and family anywhere in the world.
      </p>
      <div style="display:flex;gap:10px;flex-wrap:wrap;">
        <a class="btn btn-green" href="assets/swikriti_maa_pixel_pack.zip" download>📦 Download All HD Pixel Art (.zip)</a>
        <button class="btn btn-soft" onclick="copyShareLink()">🔗 Copy Page Link</button>
      </div>
    </div>
  </section>
</main>

<!-- SURPRISE MODAL -->
<div class="overlay" id="modalOverlay" onclick="if(event.target===this) closeModal()">
  <div class="modal">
    <h2 id="modalTitle"></h2>
    <p id="modalBody"></p>
    <button class="btn" onclick="closeModal()">♥ Close ♥</button>
  </div>
</div>

<!-- LIGHTBOX -->
<div class="overlay" id="lbOverlay" onclick="if(event.target===this) closeLightbox()">
  <div class="lightbox">
    <div class="lb-bar">
      <div>
        <span class="pill" id="lbCat"></span>
        <strong id="lbTitle" style="margin-left:8px;color:#ffe0ea;"></strong>
      </div>
      <button class="btn btn-soft" onclick="closeLightbox()">✕ Close</button>
    </div>
    <img id="lbImg" alt="Preview" onclick="burstSparkles(event.clientX, event.clientY)" />
    <p id="lbCap" style="color:var(--muted);font-size:.88rem;line-height:1.5;"></p>
    <div class="lb-bar">
      <div style="display:flex;gap:8px;">
        <button class="btn btn-soft" onclick="stepLightbox(-1)">◀ Prev</button>
        <button class="btn btn-soft" onclick="stepLightbox(1)">Next ▶</button>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button class="btn btn-soft" id="lbModeBtn" onclick="toggleLbMode()">View Original</button>
        <a class="btn btn-green" id="lbDlBtn" download>⬇ Save HD Pixel PNG</a>
      </div>
    </div>
  </div>
</div>

<script>
const PHOTOS = __MANIFEST__;

const SURPRISES = [
  {
    emoji: "💌",
    label: "A Letter to Maa",
    hint: "Nepali & English dedication",
    title: "💌 For Swikriti & Maa",
    body: "म छु जस्तो लागेको दिन म तिमिलाई सम्झन्छु।\nमर्छु जस्तो लागेको दिन म तिमिलाई सम्झन्छु।\n\nEvery photo in this studio holds one truth: Maa's love is home, and Swikriti's smile is its brightest light."
  },
  {
    emoji: "🧣",
    label: "Winter Warmth",
    hint: "Cozy memories unlocked",
    title: "🧣 Cozy Winter Blessing",
    body: "From pink beanies and warm sweaters to gently reaching for Maa's arm—may there always be endless quiet evenings filled with warmth, tea, and laughter."
  },
  {
    emoji: "🌺",
    label: "Family Treasure",
    hint: "Maa, Baba, Didi & Brother",
    title: "🌺 Surrounded by Love",
    body: "Maa's endless grace, Baba's steady strength, Didi's sunlit laughter, and Brother's festival cheer—together you make a family that anyone would feel lucky to belong to."
  },
  {
    emoji: "✨",
    label: "Childhood Secret",
    hint: "Tap to reveal!",
    title: "✨ Unchanged Since Day One",
    body: "Look closely at little Swikriti in her pink butterfly top and then look at her red-scarf smile with Maa today—that exact same joyful, eyes-closed sunshine grin never faded for a second!"
  }
];

let heroShowOrig = false;
let loveScore = 0;
let activeCategory = "All";
let lbIndex = 0;
let lbShowOrig = false;
let studioImgObj = new Image();

function burstSparkles(x, y, count = 8) {
  const icons = ["♥", "✨", "✿", "💛", "♥"];
  for (let i = 0; i < count; i++) {
    const el = document.createElement("span");
    el.className = "spark";
    el.textContent = icons[Math.floor(Math.random() * icons.length)];
    el.style.left = (x + (Math.random() - 0.5) * 34) + "px";
    el.style.top = (y + (Math.random() - 0.5) * 20) + "px";
    el.style.color = ["#ff5d8f", "#ffd166", "#ffb3c6", "#ffffff"][Math.floor(Math.random() * 4)];
    el.style.setProperty("--dx", ((Math.random() - 0.5) * 70) + "px");
    document.body.appendChild(el);
    setTimeout(() => el.remove(), 1100);
  }
}

/* Tabs */
document.querySelectorAll(".tab-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
    if (btn.dataset.tab === "studio") renderStudio();
  });
});

/* Hero & Winter Strip */
const heroPhoto = PHOTOS.find(p => p.featured) || PHOTOS[0];
function updateHero() {
  if (!heroPhoto) return;
  const img = document.getElementById("heroImg");
  img.src = heroShowOrig ? heroPhoto.origUrl : heroPhoto.pixelUrl;
  img.classList.toggle("smooth", heroShowOrig);
  document.getElementById("heroTitle").textContent = heroPhoto.title;
  document.getElementById("heroCaption").textContent = heroPhoto.caption;
  const dl = document.getElementById("heroDownloadBtn");
  dl.href = heroPhoto.pixelUrl;
  dl.download = heroPhoto.downloadName;
  document.getElementById("heroToggleBtn").textContent = heroShowOrig ? "View HD Pixel Art" : "View Original";
}
function toggleHeroMode() { heroShowOrig = !heroShowOrig; updateHero(); }
document.getElementById("heroFrame").addEventListener("click", e => burstSparkles(e.clientX, e.clientY, 10));

function sendHug() {
  loveScore = Math.min(100, loveScore + 20);
  document.getElementById("lovePct").textContent = loveScore + "%";
  document.getElementById("loveBar").style.width = loveScore + "%";
  burstSparkles(window.innerWidth / 2, window.innerHeight / 2, 14);
  if (loveScore === 100) {
    openModal(
      "💖 100% Love Meter Unlocked!",
      "To Swikriti & Maa:\n\nMay your bond stay forever warm, joyful, and full of laughter—from cozy winter evenings to every bright festival ahead.\n\nSending the biggest hug! ♥"
    );
    setTimeout(() => {
      loveScore = 0;
      document.getElementById("lovePct").textContent = "0%";
      document.getElementById("loveBar").style.width = "0%";
    }, 600);
  }
}

function buildWinterStrip() {
  const wrap = document.getElementById("winterStrip");
  const list = PHOTOS.filter(p => p.winter_strip);
  const items = list.length ? list : PHOTOS.slice(1, 4);
  wrap.innerHTML = items.map(p => `
    <div class="p-card">
      <img class="p-thumb" src="${p.pixelUrl}" alt="${p.title}" onclick="openLightbox(${p.id})" />
      <div class="p-body">
        <span class="pill" style="align-self:flex-start;">${p.date_label}</span>
        <h3>${p.title}</h3>
        <p>${p.caption}</p>
      </div>
    </div>
  `).join("");
}

/* Gallery */
function buildGallery() {
  const cats = ["All", ...new Set(PHOTOS.map(p => p.category))];
  document.getElementById("filterBar").innerHTML = cats.map(c =>
    `<button class="f-pill ${c === activeCategory ? "active" : ""}" onclick="setCategory('${c.replace(/'/g, "\\'")}')">${c}</button>`
  ).join("");

  const filtered = activeCategory === "All" ? PHOTOS : PHOTOS.filter(p => p.category === activeCategory);
  document.getElementById("galleryGrid").innerHTML = filtered.map(p => `
    <div class="p-card">
      <img class="p-thumb" src="${p.pixelUrl}" alt="${p.title}" onclick="openLightbox(${p.id})" />
      <div class="p-body">
        <span class="pill" style="align-self:flex-start;">${p.category}</span>
        <h3>${p.title}</h3>
        <p>${p.caption}</p>
        <div class="p-foot">
          <button class="btn btn-soft" onclick="openLightbox(${p.id})">🔍 Inspect</button>
          <a class="btn btn-green" href="${p.pixelUrl}" download="${p.downloadName}">⬇ Save PNG</a>
        </div>
      </div>
    </div>
  `).join("");
}
function setCategory(cat) { activeCategory = cat; buildGallery(); }

/* Lightbox */
function openLightbox(id) {
  lbIndex = PHOTOS.findIndex(p => p.id === id);
  if (lbIndex < 0) lbIndex = 0;
  lbShowOrig = false;
  updateLightbox();
  document.getElementById("lbOverlay").classList.add("open");
}
function updateLightbox() {
  const p = PHOTOS[lbIndex];
  const img = document.getElementById("lbImg");
  img.src = lbShowOrig ? p.origUrl : p.pixelUrl;
  img.classList.toggle("smooth", lbShowOrig);
  document.getElementById("lbCat").textContent = p.category;
  document.getElementById("lbTitle").textContent = p.title;
  document.getElementById("lbCap").textContent = p.caption + (p.note ? " — " + p.note : "");
  document.getElementById("lbModeBtn").textContent = lbShowOrig ? "View HD Pixel Art" : "View Original";
  const dl = document.getElementById("lbDlBtn");
  dl.href = p.pixelUrl;
  dl.download = p.downloadName;
}
function stepLightbox(d) { lbIndex = (lbIndex + d + PHOTOS.length) % PHOTOS.length; updateLightbox(); }
function toggleLbMode() { lbShowOrig = !lbShowOrig; updateLightbox(); }
function closeLightbox() { document.getElementById("lbOverlay").classList.remove("open"); }

/* Live HD Pixel Studio (Client-side Canvas so it works worldwide on static hosting!) */
function initStudio() {
  const sel = document.getElementById("studioSelect");
  sel.innerHTML = PHOTOS.map(p => `<option value="${p.id}">${p.title}</option>`).join("");
  sel.addEventListener("change", loadStudioImage);
  ["rangeClarity", "rangeWarmth", "rangeSplit"].forEach(id => {
    document.getElementById(id).addEventListener("input", renderStudio);
  });
  loadStudioImage();
}
function loadStudioImage() {
  const id = Number(document.getElementById("studioSelect").value || 0);
  const p = PHOTOS.find(x => x.id === id) || PHOTOS[0];
  if (!p) return;
  studioImgObj = new Image();
  studioImgObj.onload = renderStudio;
  studioImgObj.src = p.origUrl;
}
function renderStudio() {
  if (!studioImgObj.complete || !studioImgObj.naturalWidth) return;
  const clarity = Number(document.getElementById("rangeClarity").value);
  const warmth = Number(document.getElementById("rangeWarmth").value);
  const split = Number(document.getElementById("rangeSplit").value);

  document.getElementById("valClarity").textContent = clarity + " px";
  document.getElementById("valWarmth").textContent = warmth + "%";
  document.getElementById("valSplit").textContent = split === 100 ? "100% Pixel" : split === 0 ? "100% Original" : split + "% Pixel";

  const canvas = document.getElementById("studioCanvas");
  const ctx = canvas.getContext("2d");
  const maxW = 760, maxH = 560;
  const scale = Math.min(maxW / studioImgObj.naturalWidth, maxH / studioImgObj.naturalHeight, 1);
  const w = Math.round(studioImgObj.naturalWidth * scale);
  const h = Math.round(studioImgObj.naturalHeight * scale);
  canvas.width = w;
  canvas.height = h;

  // Offscreen crisp downscale for pixel art
  const gw = Math.min(clarity, w);
  const gh = Math.max(24, Math.round(gw * (h / w)));
  const off = document.createElement("canvas");
  off.width = gw; off.height = gh;
  const octx = off.getContext("2d");
  octx.filter = `saturate(${warmth}%) contrast(106%)`;
  octx.drawImage(studioImgObj, 0, 0, gw, gh);

  // Draw Original base
  ctx.imageSmoothingEnabled = true;
  ctx.drawImage(studioImgObj, 0, 0, w, h);

  // Clip & draw HD Pixel Art on left portion (controlled by split slider)
  const cutX = Math.round(w * (split / 100));
  if (cutX > 0) {
    ctx.save();
    ctx.beginPath();
    ctx.rect(0, 0, cutX, h);
    ctx.clip();
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(off, 0, 0, gw, gh, 0, 0, w, h);
    ctx.restore();
  }
  if (split > 0 && split < 100) {
    ctx.strokeStyle = "#ffd166";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(cutX, 0);
    ctx.lineTo(cutX, h);
    ctx.stroke();
  }
}
function downloadStudioCanvas() {
  const canvas = document.getElementById("studioCanvas");
  const id = Number(document.getElementById("studioSelect").value || 0);
  const p = PHOTOS.find(x => x.id === id) || PHOTOS[0];
  const a = document.createElement("a");
  a.href = canvas.toDataURL("image/png");
  a.download = "custom_" + (p ? p.downloadName : "pixel_art.png");
  a.click();
}

/* Surprises & Share */
function buildGifts() {
  document.getElementById("giftGrid").innerHTML = SURPRISES.map((s, idx) => `
    <div class="gift-box" onclick="openSurprise(${idx}, event)">
      <span class="gift-emoji">${s.emoji}</span>
      <h3>${s.label}</h3>
      <p>${s.hint}</p>
    </div>
  `).join("");
}
function openSurprise(idx, ev) {
  if (ev) burstSparkles(ev.clientX, ev.clientY, 12);
  const s = SURPRISES[idx % SURPRISES.length];
  openModal(s.title, s.body);
}
let randIdx = 0;
function openRandomSurprise() { openSurprise(randIdx++); }
function openModal(title, body) {
  document.getElementById("modalTitle").textContent = title;
  document.getElementById("modalBody").textContent = body;
  document.getElementById("modalOverlay").classList.add("open");
}
function closeModal() { document.getElementById("modalOverlay").classList.remove("open"); }

function copyShareLink() {
  navigator.clipboard.writeText(window.location.href).then(() => {
    openModal("🔗 Link Copied!", "Send this link to Swikriti, Maa, or anyone in the family—it works on any phone or laptop anywhere in the world.");
  }).catch(() => {
    openModal("🔗 Share This Page", "Copy the URL from your browser's address bar to share it anywhere!");
  });
}

/* Init */
updateHero();
buildWinterStrip();
buildGallery();
initStudio();
buildGifts();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    build()