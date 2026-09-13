"""Notas documentales de portabilidad Android (ONNX -> LiteRT/TFLite) (task 8.1).

Investigacion puramente documental: NO instala herramientas Android ni
implementa nada de Android. Cada candidato registra ruta de conversion, tamano
esperado, cuantizacion INT8, compatibilidad y restricciones.
"""

ANDROID_NOTES = {
    "yolox-nano": {
        "ruta_conversion": "ONNX -> TFLite/LiteRT via onnx2tf o ai-edge-litert; entrada 1x3x640x640",
        "tamano_esperado_mb": "~3.8 (FP32); ~1.0-1.5 con INT8 (pesos)",
        "cuantizacion_int8": "viable con calibracion sobre conjunto de datos representativo; activaciones requieren calibracion robusta para evitar perdida",
        "compatibilidad": "buena: backbone ligero, ops estandar (Conv/BN/ReLU, SiLU soportado en LiteRT moderno)",
        "restricciones": "los modulos custom post-proceso (Decode) deben reimplementarse en el app Android o ejecutarse en NPU/CPU",
        "licencia": "Apache-2.0",
    },
    "rtmdet-tiny": {
        "ruta_conversion": "ONNX -> TFLite/LiteRT via onnx2tf; entrada 1x3x640x640",
        "tamano_esperado_mb": "~4.9 (FP32); ~1.5-2.0 con INT8",
        "cuantizacion_int8": "viable; tener cuidado con dynamic shapes del decode y con Gather/Resize no totalmente soportados en algunas versiones LiteRT",
        "compatibilidad": "aceptable; estructura RTMDet usa repetidos bloques estandar",
        "restricciones": "decode de cajas requiere implementacion manual en Android; cuantizacion puede afectar mapas de atencion pequenos",
        "licencia": "Apache-2.0",
    },
    "pp-picodet": {
        "ruta_conversion": "ONNX -> TFLite/LiteRT via Paddle2ONNX -> onnx2tf; ideal a 320x320 para movil",
        "tamano_esperado_mb": "~4.6 (FP32, 320); ~1.5 con INT8",
        "cuantizacion_int8": "muy viable; PP-PicoDet esta disenado para edge/ARM; referencias oficiales muestran INT8 a 320x320",
        "compatibilidad": "excelente para Android/TFTLite; post-proceso NMS simple",
        "restricciones": "requiere configurar el decoder NMS de Paddle en el lado Android",
        "licencia": "Apache-2.0",
    },
    "yolov8n-agpl-reference": {
        "ruta_conversion": "ONNX -> TFLite/LiteRT tecnicamente viable, pero NO recomendado por licencia",
        "tamano_esperado_mb": "~6.2 (FP32); ~2.5 con INT8",
        "cuantizacion_int8": "viable tecnicamente",
        "compatibilidad": "alta tecnicamente",
        "restricciones": "AGPL-3.0: NO usar como dependencia de produccion ni en APK comercial. Solo referencia de benchmark.",
        "licencia": "AGPL-3.0",
    },
    "dino-v2-vits14": {
        "ruta_conversion": "ONNX -> TFLite/LiteRT via onnx2tf; entrada 1x3x224x224",
        "tamano_esperado_mb": "~43 (FP32); ~11-14 con INT8 (pesos)",
        "cuantizacion_int8": "viable; vit small, activaciones trim en FP32 y pesos INT8 para ahorrar",
        "compatibilidad": "aceptable; requiere capa de extraccion del CLS token o mean-pooling en lado Android",
        "restricciones": "ViT puede tener ops (LayerNorm, MatMul) bien soportadas en LiteRT; el post-proceso de 'segment/CLS' debe hacerse fuera",
        "licencia": "Apache-2.0",
    },
    "clip-vit-b32": {
        "ruta_conversion": "ONNX -> TFLite/LiteRT; entrada 1x3x224x224",
        "tamano_esperado_mb": "~151 (FP32); ~40-50 con INT8",
        "cuantizacion_int8": "viable pero pierde precision si activaciones no estan calibradas; usar FP16 en GPU o INT8 con calibracion cuidadosa",
        "compatibilidad": "aceptable; red mas grande y mas pesada para 8 GB de RAM de desarrollo",
        "restricciones": "es el candidato mas pesado; en Android puede requerir GPU/NPU o cuantizacion agresiva",
        "licencia": "MIT",
    },
    "mobilenet-v3-large": {
        "ruta_conversion": "ONNX -> TFLite/LiteRT via onnx2tf; entrada 1x3x224x224; disenado para movil",
        "tamano_esperado_mb": "~18 (FP32); ~4-5 con INT8",
        "cuantizacion_int8": "muy viable y recomendada; backbone pensado para edge, minima perdida con calibracion",
        "compatibilidad": "excelente para Android/TFLite; GLU/SE bloque estandar, ops soportadas",
        "restricciones": "salida 1280-dim; para bajar a 512-dim requiere capa de pooling/reduccion en el app o usar 1280-dim",
        "licencia": "Apache-2.0",
    },
}
