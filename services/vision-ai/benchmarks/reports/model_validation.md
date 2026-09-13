# Validacion de Modelos ONNX — Benchmark de Vision IA (Fase 3)

> **Alcance:** adquisicion, integridad y validacion local de los tres ONNX de estado A (YOLOX-Nano, PP-PicoDet-S-320, DINOv2 ViT-S/14) con ONNX Runtime CPU. NO se ejecuto el benchmark de rendimiento todavia.
>
> Entorno: Windows-11-10.0.26200-SP0 · Python `3.14.5` · ONNX Runtime `1.29.0` (Intel64 Family 6 Model 140 Stepping 1, GenuineIntel, 7991.3 MB RAM). Paquete `onnx` para checker: `1.22.0`.

- Generado: `2026-09-13T01:45:59.812278+00:00`

## Resumen

| Modelo | Estado | Tamano | checker | ORT CPU load |
|---|---|---|---|---|
| YOLOX-Nano | OK | 3.49 MB | PASS | PASS |
| PP-PicoDet-S-320 | OK | 3.85 MB | PASS | PASS |
| DINOv2 ViT-S/14 | OK | 82.63 MB | PASS | PASS |

---

## YOLOX-Nano

| Campo | Valor |
|---|---|
| Modelo | YOLOX-Nano |
| Archivo | `models/yolox_nano.onnx` |
| Tamano | 3.49 MB (3659407 bytes) |
| SHA-256 | `c789161ed43c8269fcd4e67c67eeeb4e80c622da2eb296a20bc6007bd18a0b7d` |
| ONNX IR version | 6 |
| Opset | 11 |
| Input names | images |
| Input shapes | 1x3x416x416 |
| Input dtype | float |
| Output names | output |
| Output shapes | 1x3549x85 |
| Output dtype | float |
| ONNX checker | PASS |
| ONNX Runtime CPU load | PASS |
| Execution Providers | AzureExecutionProvider, CPUExecutionProvider |
| Observaciones | Output 1x3549x85: 3549 candidatos por imagen (13^2+26^2+52^2 de las tres escalas FPN) y 85 = 4 (bbox) + 1 (objetividad) + 80 (clases COCO). El grafo NO incluye decode/NMS; su postprocesado queda fuera de esta fase. |

---

## PP-PicoDet-S-320

| Campo | Valor |
|---|---|
| Modelo | PP-PicoDet-S-320 |
| Archivo | `models/picodet_s_320_coco.onnx` |
| Tamano | 3.85 MB (4040569 bytes) |
| SHA-256 | `d7852a1508b36bfc2739770ad52ff28bf81e219dc5c15dd7868d5ebdf007b6c8` |
| ONNX IR version | 7 |
| Opset | 11 |
| Input names | image, conv2d_46.w_0, conv2d_57.w_0, conv2d_37.w_0, conv2d_63.w_0, conv2d_56.w_0, conv2d_13.w_0, conv2d_18.w_0, conv2d_132.w_0, conv2d_41.w_0, conv2d_32.w_0, conv2d_6.w_0, conv2d_12.w_0, conv2d_133.w_0, conv2d_75.w_0, conv2d_31.w_0, conv2d_36.w_0, conv2d_134.w_0, conv2d_131.w_0, conv2d_51.w_0, conv2d_64.w_0, conv2d_70.w_0, conv2d_47.w_0, conv2d_71.w_0, conv2d_17.w_0, conv2d_24.w_0, conv2d_5.w_0, conv2d_25.w_0, conv2d_42.w_0, conv2d_76.w_0, conv2d_52.w_0, Constant_0, Constant_1, Constant_2, Constant_36, Constant_37, Constant_82, Constant_83, Constant_176, Constant_177, Constant_202, Constant_203, Constant_351, Constant_352, 3783, 3785, 3787, 3789, 3791, 3793, 3795, 3797, 3799, 3801, 3803, 3805, 3807, 3809, 3811, 3813, 3815, 3817, 3819, 3821, 3823, 3825, 3827, 3829, 3831, 3833, 3835, 3837, 3839, 3841, 3843, 3845, 3847, 3849, 3851, 3853, 3855, 3857, 3859, 3861, 3863, 3865, 3867, 3869, 3871, 3873, 3875, 3877, 3879, 3881, 3883, 3885, 3887, 3889, 3891, 3893, 3895, 3897, 3899, 3901, 3903, 3905, 3907, 3909, 3911, 3913, 3915, 3917, 3919, 3921, 3923, 3925, 3927, 3929, 3931, 3933, 3935, 3937, 3939, 3941, 3943, 3945, 3947, 3949, 3951, 3953, 3955, 3957, 3959, 3961, 3963, 3965, 3967, 3969, 3971, 3973, 3975, 3977, 3979, 3981, 3983, 3985, 3987, 3989, 3991, 3993, 3995, 3997, 3999, 4001, 4003, 4005, 4007, 4009, 4011, 4013, 4015, 4017, 4019, 4021, 4023, 4025, 4027, 4029, 4031, 4033, 4035, 4037, 4039, 4041, 4043, 4045, 4047, 4049, 4051, 4053, 4055, 4057, 4059, 4061, 4063, 4065, 4067, 4069, 4071, 4073, 4075, 4077, 4079, 4081, 4083, 4085, 4087, 4089, 4091, 4093, 4095, 4097, 4099, 4101, 4103, 4105, 4107, 4109, 4111, 4113, 4115, 4117, 4119, 4121, 4123, 4125, 4127, 4129, 4131, 4133, 4135, 4137, 4139, 4141, 4143, 4145, 4147, 4149, 4151, 4153, 4155, 4157, 4159, 4161, 4163, 4165, 4167, 4169, 4171, 4173, 4175, 4177, 4179, 4181, 4183, 4185, 4187, 4189, 4191, 4193, Reshape_0, Reshape_1, Reshape_2, Reshape_3, Reshape_6, Reshape_7, Reshape_10, Reshape_11, Reshape_12, Reshape_13, Reshape_16, Reshape_17, Reshape_20, Reshape_21, Reshape_24, Reshape_25, Reshape_28, Reshape_29, Reshape_32, Reshape_33, Reshape_36, Reshape_37, Reshape_38, Reshape_39, Reshape_42, Reshape_43, Reshape_46, Reshape_49, Reshape_52, Reshape_55 |
| Input shapes | 1x3x320x320, 24x96x1x1, 96x24x1x1, 96x24x1x1, 24x96x1x1, 24x96x1x1, 48x12x1x1, 48x12x1x1, 112x96x1x1, 30x120x1x1, 120x30x1x1, 44x11x1x1, 12x48x1x1, 112x96x1x1, 48x192x1x1, 30x120x1x1, 24x96x1x1, 112x96x1x1, 112x96x1x1, 24x96x1x1, 96x24x1x1, 48x192x1x1, 96x24x1x1, 192x48x1x1, 12x48x1x1, 12x48x1x1, 11x44x1x1, 48x12x1x1, 120x30x1x1, 192x48x1x1, 96x24x1x1, ?, ?, ?, 5, 4, 5, 4, 5, 4, 8, 4, 3, 3, 24x3x3x3, 24, 24x1x3x3, 24, 48x24x1x1, 48, 44x24x1x1, 44, 44x1x3x3, 44, 48x44x1x1, 48, 96x1x3x3, 96, 96x96x1x1, 96, 24x48x1x1, 24, 24x1x3x3, 24, 48x48x1x1, 48, 24x48x1x1, 24, 24x1x3x3, 24, 48x48x1x1, 48, 96x1x3x3, 96, 96x96x1x1, 96, 48x96x1x1, 48, 48x1x3x3, 48, 96x48x1x1, 96, 192x1x3x3, 192, 192x192x1x1, 192, 60x96x1x1, 60, 60x1x3x3, 60, 96x120x1x1, 96, 48x96x1x1, 48, 48x1x3x3, 48, 96x96x1x1, 96, 60x96x1x1, 60, 60x1x3x3, 60, 96x120x1x1, 96, 48x96x1x1, 48, 48x1x3x3, 48, 96x96x1x1, 96, 48x96x1x1, 48, 48x1x3x3, 48, 96x96x1x1, 96, 48x96x1x1, 48, 48x1x3x3, 48, 96x96x1x1, 96, 192x1x3x3, 192, 192x192x1x1, 192, 96x192x1x1, 96, 96x1x3x3, 96, 192x96x1x1, 192, 384x1x3x3, 384, 384x384x1x1, 384, 96x192x1x1, 96, 96x1x3x3, 96, 192x192x1x1, 192, 96x192x1x1, 96, 96x1x3x3, 96, 192x192x1x1, 192, 96x96x1x1, 96, 96x192x1x1, 96, 96x384x1x1, 96, 48x192x1x1, 48, 48x192x1x1, 48, 48x48x1x1, 48, 48x1x5x5, 48, 48x48x1x1, 48, 96x96x1x1, 96, 48x192x1x1, 48, 48x192x1x1, 48, 48x48x1x1, 48, 48x1x5x5, 48, 48x48x1x1, 48, 96x96x1x1, 96, 96x1x5x5, 96, 96x96x1x1, 96, 48x192x1x1, 48, 48x192x1x1, 48, 48x48x1x1, 48, 48x1x5x5, 48, 48x48x1x1, 48, 96x96x1x1, 96, 96x1x5x5, 96, 96x96x1x1, 96, 48x192x1x1, 48, 48x192x1x1, 48, 48x48x1x1, 48, 48x1x5x5, 48, 48x48x1x1, 48, 96x96x1x1, 96, 96x1x5x5, 96, 96x96x1x1, 96, 96x1x5x5, 96, 96x96x1x1, 96, 96x1x5x5, 96, 96x96x1x1, 96, 96x1x5x5, 96, 96x96x1x1, 96, 96x1x5x5, 96, 96x96x1x1, 96, 96x1x5x5, 96, 96x96x1x1, 96, 96x1x5x5, 96, 96x96x1x1, 96, 96x1x5x5, 96, 96x96x1x1, 96, 96x1x5x5, 96, 96x96x1x1, 96, 96x1x5x5, 96, 96x96x1x1, 96, 1x11x1x1, 1x44x1x1, 1x12x1x1, 1x48x1x1, 1x12x1x1, 1x48x1x1, 1x12x1x1, 1x48x1x1, 1x30x1x1, 1x120x1x1, 1x24x1x1, 1x96x1x1, 1x30x1x1, 1x120x1x1, 1x24x1x1, 1x96x1x1, 1x24x1x1, 1x96x1x1, 1x24x1x1, 1x96x1x1, 1x24x1x1, 1x96x1x1, 1x48x1x1, 1x192x1x1, 1x48x1x1, 1x192x1x1, 1x112x1x1, 1x112x1x1, 1x112x1x1, 1x112x1x1 |
| Input dtype | float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, int64, int64, int64, int64, int64, int64, float, float, int64, int64, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float |
| Output names | save_infer_model/scale_0.tmp_1, save_infer_model/scale_1.tmp_1, save_infer_model/scale_2.tmp_1, save_infer_model/scale_3.tmp_1, save_infer_model/scale_4.tmp_1, save_infer_model/scale_5.tmp_1, save_infer_model/scale_6.tmp_1, save_infer_model/scale_7.tmp_1 |
| Output shapes | 1x1600x80, 1x400x80, 1x100x80, 1x25x80, 1x1600x32, 1x400x32, 1x100x32, 1x25x32 |
| Output dtype | float, float, float, float, float, float, float, float |
| ONNX checker | PASS |
| ONNX Runtime CPU load | PASS |
| Execution Providers | AzureExecutionProvider, CPUExecutionProvider |
| Observaciones | El export Paddle2ONNX declara numerosos pesos/constantes (conv2d_*.w_0, Constant_*, Reshape_*) como graph inputs; ONNX Runtime los trata como initializers y la sesion carga correcto. El input funcional es `image` (1x3x320x320). Salidas por stride (40/20/10/5) en pares: logits de clase 1xNx80 (COCO) y regresion 1xNx32. El grafo NO incluye decode/NMS. |

---

## DINOv2 ViT-S/14

| Campo | Valor |
|---|---|
| Modelo | DINOv2 ViT-S/14 |
| Archivo | `models/dinov2_vits14.onnx` |
| Tamano | 82.63 MB (86644121 bytes) |
| SHA-256 | `4df36ef0716a8f17d984fc7546a3a5d670fda6911eb298592250cb9e26756063` |
| ONNX IR version | 7 |
| Opset | 14 |
| Input names | input |
| Input shapes | 1x3x224x224 |
| Input dtype | float |
| Output names | output |
| Output shapes | 1x384 |
| Output dtype | float |
| ONNX checker | PASS |
| ONNX Runtime CPU load | PASS |
| Execution Providers | AzureExecutionProvider, CPUExecutionProvider |
| Observaciones | Salida unica 1x384 (embedding ya reducido en el artefacto) Artefacto preexportado de TERCEROS (sefaburak/dinov2-small-onnx via HuggingFace): NO es distribucion ONNX oficial de Meta. |
