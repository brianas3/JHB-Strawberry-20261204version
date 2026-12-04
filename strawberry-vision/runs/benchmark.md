# Model size and inference speed

30 test photos per model, full predict path, after warm-up. CPU threads: 16 (shared server).

| run | params (M) | weights (MB) | input px | CPU ms/photo | GPU ms/photo |
|---|---|---|---|---|---|
| 20261024-231534_convnext_small_288_c0 | 49.47 | 198.0 | 288 | 131.4 | 20.0 |
| 20261025-104644_convnext_small_288_e1a_pad | 49.47 | 198.0 | 288 | 136.8 | 22.8 |
| 20261024-232944_convnext_small_288_e1a_pad06 | 49.47 | 198.0 | 288 | 137.3 | 21.3 |
| 20261024-232621_convnext_small_288_e1b_scale06 | 49.47 | 198.0 | 288 | 136.4 | 20.3 |
| 20261024-234512_convnext_small_384_e2_large384 | 49.47 | 198.0 | 384 | 200.2 | 19.7 |
| 20261024-234312_convnext_small_mt_288_e3_aux | 49.61 | 198.6 | 288 | 134.1 | 21.1 |
| 20261025-001055_convnext_small_22k_288_e5_22k | 49.47 | 198.0 | 288 | 137.0 | 22.0 |
| 20261025-004145_convnext_small_22k_384_k1_22k_large384 | 49.47 | 198.0 | 384 | 205.1 | 21.9 |
| 20261025-110525_convnext_small_22k_384_k4_22k_large384_aux | 49.61 | 198.6 | 384 | 208.4 | 21.8 |
| 20261025-002508_bioclip2_e6a_bioclip_probe | 303.98 | 1216.0 | 224 | 516.0 | 24.0 |
| 20261025-001444_bioclip2_e6b_bioclip_ft | 303.98 | 1216.0 | 224 | 492.3 | 24.7 |
| 20261025-004148_bioclip2_k2_bioclip_ft_large | 303.98 | 1216.0 | 224 | 499.4 | 24.5 |
| 20261025-010852_bioclip2_k3_bioclip_ft_large_aux | 304.12 | 1216.6 | 224 | 511.4 | 24.4 |
