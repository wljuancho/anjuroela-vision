"""Registro de candidatos del benchmark: procedencia y licencia (tasks 4/5/9).

Fichas por candidato: rol, formato comun (ONNX), origen de los pesos, licencia
e implicaciones comerciales / distribucion / produccion.
"""

from __future__ import annotations

from pathlib import Path

BENCH_ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = BENCH_ROOT / "models"

DETECTORS = {
    "yolox-nano": {
        "role": "detector",
        "mandatory": True,
        "license": "Apache-2.0",
        "origin": "YOLOX (Megvii-BaseDetection) ONNX oficial preexportado del release 0.1.1rc0 (pesos yolox_nano)",
        "distribution": "permitido (Apache-2.0)",
        "production": "permitido",
        "android_compat": "viable ONNX->TFLite/LiteRT, FP32; INT8 requiere calibracion",
        "file": "yolox_nano.onnx",
        "source_url": "https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_nano.onnx",
        "size_mb": 3.49,
        "format": "ONNX",
        "input_size": 416,
        "classes": ["paca", "unidad"],
    },
    "rtmdet-tiny": {
        "role": "detector",
        "mandatory": True,
        "license": "Apache-2.0",
        "origin": "MMDetection RTMDet-Tiny exportado a ONNX mediante mmdeploy",
        "distribution": "permitido (Apache-2.0)",
        "production": "permitido",
        "android_compat": "viable ONNX->TFLite/LiteRT; estructuras post-proceso a adaptar",
        "file": "rtmdet_tiny.onnx",
        "source_url": "https://download.openmmlab.com/mmdetection/v3.0/rtmdet/rtmdet_tiny_8xb32-300e_coco/rtmdet_tiny_8xb32-300e_coco_20220902_112414-78e30dcc.pth",
        "size_mb": 4.9,
        "format": "ONNX",
        "input_size": 640,
        "classes": ["paca", "unidad"],
    },
    "pp-picodet": {
        "role": "detector",
        "mandatory": True,
        "license": "Apache-2.0",
        "origin": "PaddleDetection PP-PicoDet exportado a ONNX (Paddle2ONNX)",
        "distribution": "permitido (Apache-2.0)",
        "production": "permitido",
        "android_compat": "muy viable ONNX->TFLite/LiteRT; disenado para edge/ARM",
        "file": "picodet_s_320_coco.onnx",
        "source_url": "https://paddledet.bj.bcebos.com/deploy/third_engine/picodet_s_320_coco.onnx",
        "size_mb": 3.85,
        "format": "ONNX",
        "input_size": 320,
        "raw_onnx_inference_only": True,
        "classes": ["paca", "unidad"],
    },
    "yolov8n-agpl-reference": {
        "role": "detector",
        "mandatory": False,
        "license": "AGPL-3.0",
        "only_benchmark_reference": True,
        "origin": "Ultralytics YOLOv8n exportado a ONNX; SOLO referencia comparativa",
        "distribution": "prohibido como dependencia de produccion; solo benchmark",
        "production": "PROHIBIDO (AGPL-3.0)",
        "android_compat": "viable tecnicamente ONNX->TFLite pero descartado por licencia",
        "file": "yolov8n.onnx",
        "source_url": "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.onnx",
        "size_mb": 6.2,
        "format": "ONNX",
        "input_size": 640,
        "classes": ["paca", "unidad"],
    },
}

EMBEDDERS = {
    "dino-v2-vits14": {
        "role": "embedder",
        "mandatory": True,
        "license": "Apache-2.0",
        "origin": "DINOv2 ViT-S/14: artefacto ONNX PREEXPORTADO de terceros (repo HF sefaburak/dinov2-small-onnx); el checkpoint original de Meta es Apache-2.0",
        "distribution": "permitido (Apache-2.0)",
        "production": "permitido",
        "android_compat": "viable ONNX->TFLite/LiteRT, FP32; INT8 con calibracion",
        "file": "dinov2_vits14.onnx",
        "source_url": "https://huggingface.co/sefaburak/dinov2-small-onnx/resolve/main/dinov2_vits14.onnx",
        "size_mb": 82.63,
        "format": "ONNX",
        "embedding_dim": 384,
        "input_size": 224,
    },
    "clip-vit-b32": {
        "role": "embedder",
        "mandatory": True,
        "license": "MIT",
        "origin": "OpenAI CLIP ViT-B/32 (baseline) exportado a ONNX",
        "distribution": "permitido (MIT)",
        "production": "permitido",
        "android_compat": "viable ONNX->TFLite/LiteRT; careful con ops no soportadas",
        "file": "clip_vit_b32.onnx",
        "source_url": "https://openaipublic.azureedge.net/clip/models/40d365715913c9da98579312b702a82c18be219cc2a73407c4526f58eba950af/ViT-B-32.pt",
        "size_mb": 151.0,
        "format": "ONNX",
        "embedding_dim": 512,
        "input_size": 224,
    },
    "mobilenet-v3-large": {
        "role": "embedder",
        "mandatory": False,
        "additional_documented_candidate": True,
        "license": "Apache-2.0",
        "origin": "TorchVision MobileNetV3-Large (preentrenado ImageNet) usado como extractor de embeddings 512-dim; candidata adicional ligera",
        "distribution": "permitido (Apache-2.0)",
        "production": "permitido",
        "android_compat": "excelente: disenado para movil/edge; ONNX->TFLite/LiteRT, INT8 muy viable",
        "file": "mobilenet_v3_large.onnx",
        "source_url": "requirements: torchvision.mobilenet_v3_large (convirtiendo a ONNX)",
        "size_mb": 18.0,
        "format": "ONNX",
        "embedding_dim": 1280,
        "input_size": 224,
        "note": "Candidata adicional documentada (task 5.3): claramente mas ligera que CLIP ViT-B/32 (151MB) y DINOv2 ViT-S/14 (82.6MB reales en ONNX), adecuada para retrieval visual en CPU/edge. Requiere capa de reduccion/pooling a 512-dim o usar 1280-dim segun conveniencia.",
    },
}


def all_candidates() -> dict:
    return {**DETECTORS, **EMBEDDERS}


def license_cards() -> dict:
    cards = {}
    for name, meta in DETECTORS.items():
        cards[name] = _card(meta)
    for name, meta in EMBEDDERS.items():
        cards[name] = _card(meta)
    return cards


def _card(meta: dict) -> dict:
    return {
        "license": meta.get("license", "?"),
        "implicaciones_comerciales": meta.get("production", "a evaluar"),
        "permiso_distribucion": meta.get("distribution", "a evaluar"),
        "permiso_produccion": meta.get("production", "a evaluar"),
        "android_compat": meta.get("android_compat", "investigar"),
        "solo_benchmark_reference": meta.get("only_benchmark_reference", False),
    }
