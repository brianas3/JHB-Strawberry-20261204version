# Hardware, software and compute cost

Audit of 2026-10-25 (about 14:10 Taiwan time), read-only. Every number below comes from a command output or a project file named in the "Source" column. Snapshot values (GPU memory, RAM, disk) change over time; the server is shared with other users.

## Experimental setup (for the final paper)

All experiments ran on a shared university GPU server (NCCU ICI) inside a Linux container: one AMD EPYC 8124P CPU (16 cores, 32 threads), 377 GiB RAM, and two NVIDIA RTX 6000 Ada Generation GPUs with 48 GB each (driver 580.173.02, CUDA 13.0 driver API), running Ubuntu 24.04.2 LTS (kernel 7.0.0-28-generic). The GPUs were shared with other users throughout the project.

**Vision model.** Training used PyTorch 2.11.0 (CUDA 12.8 build, cuDNN 9.19), torchvision 0.26.0, timm 1.0.30 and open_clip 3.3.0 on Python 3.12.3. We trained 22 completed runs (ConvNeXt-Tiny/Small, a small CNN baseline, and BioCLIP 2 ViT-L/14), each on one GPU, for a total of 357.7 GPU-minutes (≈ 6.0 GPU-hours) of training epochs. The production model, BioCLIP 2 fine-tuned at 224 px (run K2, 304 M parameters, 1.22 GB weights), trained in 20.4 minutes (10 epochs). It is served on CPU at 499 ms per photo (24.5 ms on one GPU), measured on 30 test photos after warm-up with 16 CPU threads.

**Knowledge base and answer layer.** These run CPU-only with PyTorch 2.14.1 (CPU build), sentence-transformers 6.2.0, transformers 5.20.2, ChromaDB 1.5.9 and FastAPI 0.161.1. Retrieval uses the BAAI/bge-base-en-v1.5 embedding model and the BAAI/bge-reranker-base cross-encoder (about 1–3 s per query on CPU). Answers are written by free cloud LLM tiers (OpenRouter free models, Groq gpt-oss), with fallback to a local Qwen 2.5 7B / 14B served by our own Ollama 0.40.9 instance on the shared GPUs. API fees were $0.

**Latency in the end-to-end acceptance run:**
- photo requests (cached advice, or no advice): **0.5–0.9 s** on a quiet server, measured 2026-11-10:
  - e2e acceptance runs at 01:22, 01:40 and 01:48 (`strawberry-rag/reports/e2e_2026-11-10.md`, `e2e_2026-11-10_014040.md`, `e2e_2026-11-10_014849.md`): photo scenarios E1–E5 0.5–0.9 s (E5 0.6–0.8 s), except E2 1.9 s at 01:22; E6 took about 61 s at 01:40 and 01:48 because the runner waited on HTTP 429 from the shared 127.0.0.1 rate-limit bucket (not compute; 0.5 s at 01:22);
  - photo evaluation of 649 photos (`strawberry-rag/reports/photo_eval_overnight_2026-11-10_2026-11-10.json`, through a temporary API on :8015): median 0.56 s, 90th percentile 0.74 s, range 0.51–0.78 s; the median is 0.56 s for answered (cached advice) photos as well;
  - under load (e2e at 03:29, `e2e_2026-11-10_032928.md`, while the integration test suites and a GPU retrain ran): 1.7–2.5 s;
- free-text questions answered by a free cloud model: 16–18 s;
- an out-of-scope question declined: 3.6 s.

**Disk:** the project uses about 28 GB, mostly photos (12 GB), model runs (7.5 GB) and the vision environment (6.8 GB). Cached models add 3.4 GB (Hugging Face) and 13 GB (Ollama).

### Training cost per run

GPU = the `device` field in each run's `config.json`. Both GPUs are the same model (RTX 6000 Ada, 48 GB). Duration = sum of the per-epoch `seconds` in `history.jsonl`; this is training time only, without evaluation. "Wall" = `finished − started` in `config.json`. Size = `model.pt` on disk. Recall = `test_macro_recall` in `model_card.json`.

| Run | Model | Input px | GPU | Epochs | Train min | Wall min | model.pt MB | Test macro recall |
|---|---|---|---|---|---|---|---|---|
| 20261024-135520_convnext | ConvNeXt-Tiny | 224 | cuda:1 | 15 | 4.6 | 4.6 | 111.4 | 0.9233 |
| 20261024-135522_baseline | small CNN | 224 | cuda:0 | 40 | 7.2 | 7.2 | 4.7 | 0.4019 |
| 20261024-140202_convnext_288 | ConvNeXt-Tiny | 288 | cuda:1 | 25 | 20.1 | 20.1 | 111.4 | 0.9361 |
| 20261024-140208_convnext_small | ConvNeXt-Small | 224 | cuda:1 | 20 | 16.8 | 16.9 | 198.0 | 0.9329 |
| 20261024-142625_baseline | small CNN | 224 | cuda:0 | 40 | 7.6 | 7.6 | 4.7 | 0.3818 |
| 20261024-144254_convnext_288 | ConvNeXt-Tiny | 288 | cuda:0 | 25 | 14.4 | 14.4 | 111.4 | 0.9367 |
| 20261024-155129_convnext_288 | ConvNeXt-Tiny | 288 | cuda:1 | 25 | 15.3 | 15.3 | 111.4 | 0.9332 |
| 20261024-155133_convnext_small_288 | ConvNeXt-Small | 288 | cuda:0 | 20 | 20.4 | 20.5 | 198.0 | 0.9275 |
| 20261024-195356_convnext_small_288 | ConvNeXt-Small | 288 | cuda:1 | 20 | 19.6 | 19.6 | 198.0 | 0.9371 |
| 20261024-231534_convnext_small_288_c0 | ConvNeXt-Small | 288 | cuda:0 | 20 | 12.9 | 13.0 | 198.0 | 0.9394 |
| 20261024-232621_..._e1b_scale06 | ConvNeXt-Small | 288 | cuda:1 | 20 | 15.6 | 15.7 | 198.0 | 0.9308 |
| 20261024-232944_..._e1a_pad06 | ConvNeXt-Small | 288 | cuda:0 | 20 | 14.3 | 14.3 | 198.0 | 0.9136 |
| 20261024-234312_..._mt_288_e3_aux | ConvNeXt-Small + aux heads | 288 | cuda:1 | 20 | 16.4 | 16.4 | 198.6 | 0.9392 |
| 20261024-234512_..._384_e2_large384 | ConvNeXt-Small | 384 | cuda:0 | 20 | 23.5 | 23.5 | 198.0 | 0.9468 |
| 20261025-000049_bioclip2_e6b_bioclip_ft | BioCLIP 2 | 224 | cuda:1 | — | — | — | — | — (incomplete: no history, no `finished`, no model) |
| 20261025-001055_..._22k_288_e5_22k | ConvNeXt-Small (IN-22k) | 288 | cuda:0 | 20 | 13.0 | 13.1 | 198.0 | 0.9503 |
| 20261025-001444_bioclip2_e6b_bioclip_ft | BioCLIP 2 fine-tune | 224 | cuda:1 | 10 | 20.5 | 20.6 | 1216.0 | 0.9715 |
| 20261025-002508_bioclip2_e6a_bioclip_probe | BioCLIP 2 linear probe | 224 | cuda:0 | 10 | 11.3 | 11.5 | 1216.0 | 0.9661 |
| 20261025-004145_..._22k_384_k1_22k_large384 | ConvNeXt-Small (IN-22k) | 384 | cuda:0 | 20 | 23.5 | 23.5 | 198.0 | 0.9507 |
| **20261025-004148_bioclip2_k2_bioclip_ft_large (production)** | **BioCLIP 2 fine-tune** | **224** | **cuda:1** | **10** | **20.4** | **20.6** | **1216.0** | **0.9720** |
| 20261025-010852_bioclip2_k3_bioclip_ft_large_aux | BioCLIP 2 + aux heads | 224 | cuda:1 | 10 | 20.3 | 20.4 | 1216.6 | 0.9738 |
| 20261025-104644_convnext_small_288_e1a_pad | ConvNeXt-Small | 288 | cuda:0 | 20 | 16.7 | 16.7 | 198.0 | 0.9232 |
| 20261025-110525_..._22k_384_k4_22k_large384_aux | ConvNeXt-Small (IN-22k) + aux | 384 | cuda:0 | 20 | 23.5 | 23.6 | 198.6 | 0.9581 |
| **Total (22 completed runs)** | | | | | **357.7** | **359.2** | | |

**Notes on the table:**
- Test recall is not comparable across every row. The data set changed during the project: frozen on 2026-10-24 22:50 (18,813 images), per `strawberry-vision/EXECUTION_LOG.md`, and the class set grew from 18 to 19 classes.
- Runs often trained two at a time, one per GPU. GPU-minutes therefore exceed elapsed calendar time: training spanned 2026-10-24 13:55 to 2026-10-25 11:28.
- The production model was promoted by `sv gate` on 2026-10-25 11:46 (`runs/retrain_log.jsonl`).

### GPU time outside training (experiments after this audit)

| Job (2026-10-25) | GPU | Time | Source |
|---|---|---|---|
| Multi-crop cache (`sv multicrop … collect`): 6,138 photos, about 362k crops, fp32 | cuda:1 | 13:58–15:43, ≈ 1.75 h (+ ≈ 4 min of test runs) | `strawberry-vision/logs/multicrop_collect_2026-10-25.log`, cache file times |
| Crop features for the crop rejectors (`collect-features`): 9,132 photos, about 300k crops | cuda:1 | 18:08–19:41, ≈ 1.55 h | `strawberry-vision/logs/multicrop_features_2026-10-25.log` |
| Rule search and rejector fitting (`select`, `croprej`) | CPU | about 1 and 2 min | command timings in the session |
| Prompt ".5"/".6" answer evals with Groq + local qwen2.5:14b judge | cloud + own Ollama | 18:10–19:45; Groq's 200k tokens/day ran out at about 18:54 | `strawberry-rag/logs/prompt6_groq_2026-10-25.log` |

Crop throughput was about 70 crops/s (each crop also scored flipped). Neither experiment changed the production model.

### Inference speed and model size

Source: `strawberry-vision/runs/benchmark.md` / `benchmark.json`. Method: 30 test photos per model, full predict path, after warm-up, 16 CPU threads on the shared server.

| Run | Params (M) | Weights (MB) | Input px | CPU ms/photo | GPU ms/photo |
|---|---|---|---|---|---|
| **K2 BioCLIP 2 (production)** | 303.98 | 1216.0 | 224 | **499.4** | **24.5** |
| K3 BioCLIP 2 + aux | 304.12 | 1216.6 | 224 | 511.4 | 24.4 |
| ConvNeXt-Small 288 (c0) | 49.47 | 198.0 | 288 | 131.4 | 20.0 |
| ConvNeXt-Small 384 (k1, 22k) | 49.47 | 198.0 | 384 | 205.1 | 21.9 |

The current `benchmark.md` lists 13 runs: ConvNeXt-Small and BioCLIP 2 only. An earlier version, read on 2026-10-24 and since overwritten, also listed:

| Run | Params (M) | Weights (MB) | Input px | CPU ms/photo | GPU ms/photo |
|---|---|---|---|---|---|
| Small CNN baseline | 1.18 | 4.7 | 224 | 33.7 | 9.6 |
| ConvNeXt-Tiny | 27.83 | 111.4 | 224 | 66.8 | 14.7 |

Those two rows are no longer in any file.

The vision service runs on CPU (`strawberry-vision/CLAUDE.md`: "Serve on CPU … The GPUs are shared and busy"). The target was under 1 s per photo (`EXECUTION_LOG.md`, E8).

## Hardware (snapshot 2026-10-25 14:08)

| Item | Value | Source |
|---|---|---|
| GPUs | 2 × NVIDIA RTX 6000 Ada Generation, 49,140 MiB each | `nvidia-smi` |
| Driver / CUDA (driver API) | 580.173.02 / 13.0 | `nvidia-smi` |
| GPU 0 at snapshot | 24,756 MiB used, 0% util, 25 W | `nvidia-smi` |
| GPU 1 at snapshot | 22,333 MiB used, 100% util, 249 W, 80 °C | `nvidia-smi` |
| GPU processes | 5 compute processes (GPU 0: one of 24,710 MiB; GPU 1: 600 + 14,700 + 2,852 + 4,142 MiB). Process names show "[Not Found]": their PIDs belong to the host and are not visible in this container, so **ownership is unknown** | `nvidia-smi --query-compute-apps` |
| Our known GPU users at snapshot | `sv multicrop … collect --gpu 1`, run by another Claude session of this project. Our Ollama (:11435) had no model loaded (`/api/ps` empty) | `ps -u genai01`, `curl :11435/api/ps` |
| CPU | AMD EPYC 8124P 16-Core, 1 socket, 16 cores / 32 threads; `nproc` = 32; no cgroup CPU cap (`cpu.max` = max) | `lscpu`, `nproc` |
| RAM | 377 GiB total, 48 GiB used, 328 GiB available; swap 8.0 GiB, **fully used** | `free -h` |
| Shared memory | `/dev/shm` = **64 MB** | `df -h /dev/shm` |
| Disk | `/workspace` 1.8 TB, 1.4 TB used, 239 GB free (86%), shared with other users | `df -h /workspace` |
| OS | Ubuntu 24.04.2 LTS, kernel 7.0.0-28-generic, x86_64, in a container | `uname -a`, `/etc/os-release` |

## Software

| Block | Python | Key packages | Source |
|---|---|---|---|
| `strawberry-vision/.venv` | 3.12.3 | torch 2.11.0+cu128 (CUDA 12.8, cuDNN 91900), torchvision 0.26.0+cu128, timm 1.0.30, open_clip 3.3.0 | import check |
| `strawberry-rag/.venv` | 3.12.3 | torch 2.14.1+cpu (no CUDA), sentence-transformers 6.2.0, transformers 5.20.2, chromadb 1.5.9, fastapi 0.161.1; no torchvision | import check |
| Ollama (ours, :11435) | — | server 0.40.9; models `qwen2.5:14b` (9.0 GB), `qwen2.5:7b` (4.7 GB) | `curl :11435/api/version`, `ollama list` |

Exact pins are in each block's `requirements.lock.txt`.

## Disk use

| Path | Size |
|---|---|
| `strawberry-vision/` | 26 G |
| ↳ `data/` | 12 G (`raw/` 9.2 G, `cache/` 2.2 G, `downloads/` 534 M) |
| ↳ `runs/` | 7.5 G (each BioCLIP 2 `model.pt` = 1.22 GB; ConvNeXt-Small = 198 MB) |
| ↳ `.venv/` | 6.8 G |
| ↳ `logs/` | 456 K |
| `strawberry-rag/` | 1.8 G |
| ↳ `.venv/` | 1.8 G |
| ↳ `reports/` | 23 M |
| ↳ `logs/` | 16 M |
| ↳ `vectordb/` | 9.2 M |
| ↳ `data/` | 8.3 M |
| `docs/` | 16 K |
| `~/.cache/huggingface/hub` | 3.4 G: bioclip-2 1.6 G, bge-reranker-base 1.1 G, bge-base-en-v1.5 419 M, convnext_small IN-22k 192 M, ms-marco-MiniLM-L-6-v2 88 M (tried, not used: "weaker on dev", `strawberry-rag/config.yaml`) |
| `~/.cache/torch` | 301 M (convnext_small, convnext_tiny ImageNet weights) |
| `~/.ollama` | 13 G (qwen2.5 7B + 14B) |
| `~/.local/ollama` | 2.4 G (Ollama binaries) |

Source: `du -sh`.

## RAG models

| Role | Model | Disk | Where it runs | Source |
|---|---|---|---|---|
| Embedding | BAAI/bge-base-en-v1.5 | 419 M | CPU | `config.yaml → embedding.model`, HF cache |
| Reranker | BAAI/bge-reranker-base | 1.1 G | CPU, ~1–3 s/query | `config.yaml` (line 192 comment) |
| Local LLM (writer fallback) | qwen2.5:7b | 4.7 GB | our Ollama, shared GPU (~6 GB VRAM) | `ollama list`, `docs/ROADMAP.md` |
| Local LLM (claim judge, cached advice) | qwen2.5:14b | 9.0 GB | our Ollama, shared GPU (~10 GB VRAM) | `ollama list`, `docs/ROADMAP.md` |
| Cloud writers | OpenRouter free (gemma-4-31b-it + 2 fallbacks); Groq gpt-oss-120b / 20b | — | provider | `config.yaml → llm` |

## Known limits found during the project

| Limit | Effect / workaround | Recorded in |
|---|---|---|
| `/dev/shm` is 64 MB | DataLoader workers return uint8 numpy batches, not tensors | `strawberry-vision/CLAUDE.md`, `EXECUTION_LOG.md` |
| GPUs shared with other users | Check `nvidia-smi` before training; serve vision on CPU; short `OLLAMA_KEEP_ALIVE` | root `CLAUDE.md`, `strawberry-vision/CLAUDE.md`, `strawberry-rag/docs/ROADMAP.md` |
| Another user's Ollama on :11434 (genai09) | Ours runs separately on :11435 | `strawberry-rag/CLAUDE.md`, `docs/DEPLOY.md` |
| bf16 evaluation differed between the two GPUs | Evaluation moved to fp32; TF32 off | `strawberry-vision/EXECUTION_LOG.md` |
| PID 1 in the container never reaps children (zombies) | Service scripts and waiters check process state, not `kill -0` | `strawberry-rag/CLAUDE.md`, `strawberry-vision/CLAUDE.md` |
| OpenRouter free: 50 requests/day, 20/min | Quota pre-check via `GET /api/v1/key`; fallback chain | `strawberry-rag/docs/DEPLOY.md`, `config.yaml` |
| Groq free: 1000 req/day, 8000 tokens/min, 200k tokens/day per model | Bulk work (advice cache) runs on local 14B; one question ≈ 1.7–2.6k tokens (measured), a dev answer eval ≈ 60–75k, so at most ~3 Groq eval runs per day per model (limit hit 2026-10-25) | `strawberry-rag/config.yaml`, `CLAUDE.md` |
| Ollama cold start about 55 s; model unloads after 30 min idle | First request after a pause is slow | `strawberry-rag/docs/DEPLOY.md` |
| API rate limit 10 requests/min per client | `kb e2e` retries on HTTP 429 | `strawberry-rag/CLAUDE.md`, `EXECUTION_LOG.md` |
| Cloudflare quick-tunnel URL changes on restart | Not a stable public address | `strawberry-rag/docs/ROADMAP.md`, `DEPLOY.md` |
| Disk `/workspace` 86% full (239 GB free, shared) | Watch before adding data or runs | `df -h` (this audit) |
| Swap fully used (8.0/8.0 GiB) at snapshot | Plenty of RAM is still available (328 GiB); cause unknown | `free -h` (this audit) |

## Not recorded

- **Who owns each GPU process:** host PIDs are not visible in the container.
- **Peak GPU memory (VRAM) per training run,** and GPU utilisation during training.
- **Energy use / power draw per run.**
- **Training time for the incomplete run** `20261025-000049_bioclip2_e6b_bioclip_ft`: no history, no `finished`, no model.
- **GPU time outside training:**
  - evaluation, `sv ood`, `sv benchmark` (the multi-crop jobs are recorded above);
  - local-LLM generation, e.g. the advice cache, noted only as "about 6 min for 15 labels" in `strawberry-rag/CLAUDE.md`;
  - answer-eval runs.
- **Time to download and collect the data** (iNaturalist, Kaggle) and the bandwidth used.
- **Baseline and ConvNeXt-Tiny benchmark rows:** removed when `runs/benchmark.md` was regenerated; the values above come from an earlier read in this audit's session.
- **CPU latency of the RAG stages measured separately** (retrieval, rerank, LLM). Only the end-to-end seconds per scenario are recorded, in `strawberry-rag/reports/e2e_*.md`.
