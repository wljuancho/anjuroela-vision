"""Genera el conjunto mínimo de imágenes sintéticas del benchmark (tasks 2.1/2.2).

Requisitos del spec:
- Solo imágenes públicas pequeñas / sintéticas / de prueba.
- Prohibido: datasets comerciales grandes o datasets de producción.
- El manifiesto registra origen y licencia de cada imagen.

Estas imágenes son PURAMENTE sintéticas (creadas ad-hoc con Pillow) y sirven
para ejercitar runtime/latencia/memoria/tamaño, NO para evaluar precisión.
"""

from __future__ import annotations

import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
IMAGES_DIR = DATA_DIR / "images"
MANIFEST = DATA_DIR / "manifest.yaml"

IMG_SIZE = 640
N_IMAGES = 12
SEED = 20240801

CATEGORIES = ("paca", "unidad")


def _draw_shape(draw: ImageDraw.ImageDraw, cx: float, cy: float, kind: str, r: int, color: tuple) -> None:
    if kind == "box":
        draw.rectangle([cx - r, cy - r, cx + r, cy + r], outline=color, width=4)
    elif kind == "circle":
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=4)
    elif kind == "triangle":
        base = (cx, cy - r)
        left = (cx - r, cy + r)
        right = (cx + r, cy + r)
        draw.polygon([base, left, right], outline=color)
    elif kind == "diamond":
        draw.polygon(
            [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)],
            outline=color,
        )


def generate() -> None:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    random.seed(SEED)
    rng = random.Random(SEED)
    manifest_entries = []
    palette = [
        (220, 40, 40),
        (40, 120, 220),
        (40, 180, 90),
        (220, 180, 40),
        (140, 60, 200),
        (30, 30, 30),
    ]
    shapes = ["box", "circle", "triangle", "diamond"]

    for i in range(1, N_IMAGES + 1):
        img = Image.new("RGB", (IMG_SIZE, IMG_SIZE), color=(245, 245, 245))
        draw = ImageDraw.Draw(img)
        n_objs = rng.randint(3, 6)
        objects = []
        for _ in range(n_objs):
            cx = rng.randint(80, IMG_SIZE - 80)
            cy = rng.randint(80, IMG_SIZE - 80)
            r = rng.randint(30, 70)
            color = rng.choice(palette)
            shape = rng.choice(shapes)
            _draw_shape(draw, cx, cy, shape, r, color)
            label = rng.choice(CATEGORIES)
            objects.append(
                {
                    "label": label,
                    "x": max(0, cx - r),
                    "y": max(0, cy - r),
                    "w": min(IMG_SIZE, cx + r) - max(0, cx - r),
                    "h": min(IMG_SIZE, cy + r) - max(0, cy - r),
                    "shape": shape,
                }
            )
            draw.text((max(0, cx - r), max(0, cy - r - 14)), label, fill=(0, 0, 0))

        filename = f"synthetic_{i:03d}.png"
        img.save(IMAGES_DIR / filename)
        manifest_entries.append(
            {
                "id": f"img-{i:03d}",
                "file": filename,
                "width": IMG_SIZE,
                "height": IMG_SIZE,
                "category": "synthetic",
                "origin": "generada por scripts/generate_dataset.py (Pillow)",
                "license": "CC0 1.0 (dominio publico, sintetica ad-hoc)",
                "objects": objects,
            }
        )

    _write_manifest(manifest_entries)
    print(f"Generadas {len(manifest_entries)} imagenes sinteticas en {IMAGES_DIR}")
    print(f"Manifiesto escrito en {MANIFEST}")


def _write_manifest(entries: list) -> None:
    lines = [
        "# Manifiesto de datos del benchmark (tasks 2.1/2.2)",
        "# Conjunto MINIMO controlado: imagenes sinteticas ad-hoc, sin datasets",
        "# comerciales grandes ni datasets de produccion.",
        "# Proposito: ejercicio de runtime/latencia/memoria/tamano, NO precision.",
        "",
        "version: 1",
        "created_by: scripts/generate_dataset.py",
        "count: %d" % len(entries),
        "images:",
    ]
    for e in entries:
        lines.append(f"  - id: {e['id']}")
        lines.append(f"    file: {e['file']}")
        lines.append(f"    width: {e['width']}")
        lines.append(f"    height: {e['height']}")
        lines.append(f"    category: {e['category']}")
        lines.append(f"    origin: \"{e['origin']}\"")
        lines.append(f"    license: \"{e['license']}\"")
        lines.append("    objects:")
        for o in e["objects"]:
            lines.append(
                f"      - {{label: {o['label']}, x: {o['x']}, y: {o['y']}, w: {o['w']}, h: {o['h']}}}"
            )
    MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    generate()
