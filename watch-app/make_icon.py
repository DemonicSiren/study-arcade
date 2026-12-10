#!/usr/bin/env python3
"""Draw the app icon and write the asset catalogs for the iPhone and watch targets.

The repo ignores *.png, so CI runs this before `xcodegen generate`.
Needs Pillow: pip install pillow
"""
import json
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = 1024


def draw():
    img = Image.new("RGB", (SIZE, SIZE), "#0f1020")
    d = ImageDraw.Draw(img)
    # Soft diagonal glow.
    for i in range(SIZE):
        t = i / SIZE
        d.line([(0, i), (SIZE, i)], fill=(int(15 + 60 * t), int(16 + 20 * t), int(32 + 90 * t)))
    # Watch body.
    d.rounded_rectangle([262, 212, 762, 812], radius=130, fill="#1d1f3a", outline="#ffd54f", width=26)
    d.rectangle([402, 92, 622, 212], fill="#ffd54f")
    d.rectangle([402, 812, 622, 932], fill="#ffd54f")
    # Check mark on the screen.
    d.line([(392, 520), (482, 620), (652, 410)], fill="#4dd0e1", width=58, joint="curve")
    # Little XP stars.
    for cx, cy, r in [(340, 300, 22), (690, 690, 18)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill="#ffd54f")
    return img


def catalog(name, idiom, platform):
    root = os.path.join(HERE, "Assets", name)
    icon_dir = os.path.join(root, "AppIcon.appiconset")
    os.makedirs(icon_dir, exist_ok=True)
    draw().save(os.path.join(icon_dir, "icon-1024.png"))
    with open(os.path.join(root, "Contents.json"), "w") as f:
        json.dump({"info": {"author": "xcode", "version": 1}}, f)
    with open(os.path.join(icon_dir, "Contents.json"), "w") as f:
        json.dump({
            "images": [{"filename": "icon-1024.png", "idiom": idiom, "platform": platform, "size": "1024x1024"}],
            "info": {"author": "xcode", "version": 1},
        }, f, indent=2)


if __name__ == "__main__":
    catalog("Phone.xcassets", "universal", "ios")
    catalog("Watch.xcassets", "universal", "watchos")
    print("icons written to", os.path.join(HERE, "Assets"))
