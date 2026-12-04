# Deployment options: stable URL and uptime (PLAN #22)

Draft, 2026-11-10. Web sources accessed 2026-11-10. No account actions were taken.

PLAN #22 (`docs/PLAN.md`): "Today the public address changes on every restart (a temporary Cloudflare tunnel), and nothing starts by itself after a server reboot. Options: a named Cloudflare tunnel (needs an account and a domain), or the Hugging Face Space plan already written in DEPLOY.md ('Option B'), plus simple uptime monitoring."

## Current state

- RAG API :8010, grower app site :8040, weather :8050 each publish through a Cloudflare **quick tunnel** (`*.trycloudflare.com`); the URL changes whenever the tunnel restarts (written to `<block>/run/public_url`). Vision :8030 is local only (`.overnight/COMMON.md`).
- The container's PID 1 is `sleep infinity`; there is no crontab or systemd (`strawberry-rag/docs/DEPLOY.md`). The container restarted on 2026-11-05 and the services stayed down until 2026-11-10.
- Current fixes: per-block watchdog loops (`scripts/start_watchdog.sh`, every 5 min) and a `~/.bashrc` hook that runs the root `scripts/ensure_all.sh` at most every 10 min when an interactive shell starts (`docs/release/OPERATIONS.md`). The hook only fires when someone logs in, so a reboot with no login still leaves everything down.
- Cloudflare quick tunnels have "no uptime guarantee", allow up to 200 in-flight requests (more get `429`), do not support Server-Sent Events, and the hostname changes each time. Cloudflare says to use a Cloudflare Tunnel for stable hostnames and production traffic. Source: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/do-more-with-tunnels/trycloudflare/ (now https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/)

## (a) Named Cloudflare Tunnel on the current server

- **How:** either locally managed (`cloudflared tunnel create <NAME>` creates a UUID and a credentials file; `cloudflared tunnel route dns <NAME> <hostname>` creates a CNAME to `<UUID>.cfargotunnel.com`) or remotely managed (dashboard → Networking → Tunnels → Create a tunnel; it shows a token-based install command). One tunnel can route several hostnames, e.g. `api.`, `app.`, `weather.`.
  - https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/do-more-with-tunnels/local-management/create-local-tunnel/
  - https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/get-started/create-remote-tunnel/
- **Owner provides:** a Cloudflare account, and a domain whose DNS is on Cloudflare. Then either run `cloudflared tunnel login` once or provide a tunnel token, stored like the other secrets (a file outside the repo, never printed or committed).
- **Cost:**
  - Domain: Cloudflare Registrar sells at cost ("does not mark up domain prices"), so the price depends on the TLD. No price was checked for a specific TLD. https://www.cloudflare.com/products/registrar/, https://developers.cloudflare.com/registrar/
  - Tunnel: the Cloudflare pages read for this draft did not state a price for named tunnels. Confirm in the dashboard before relying on it.
- **URL stability:** fixed hostname. Restarting `cloudflared` keeps the URL, so the app/RAG URL config is set once.
- **Uptime:** still the lab server. Reboots need a restart (bashrc hook/watchdog); the shared GPU and the container lifecycle are unchanged.
- **Effort:** about 0.5 day (PLAN estimate 0.5–1 day). Replace the quick-tunnel step in each block's start script with `cloudflared tunnel run`, and add an external uptime check.
- **Risks:** the tunnel credential/token is a secret. A public hostname exposes UC IPM text, which is © UC Regents: educational use only, no commercial redistribution (`strawberry-rag/README.md`). Keep `KB_API_KEY`, rate limits and the demo framing; consider Cloudflare Access for non-demo routes.

## (b) Hugging Face Spaces (DEPLOY.md "Option B")

- **Plan in repo:** Docker Space with CPU torch, the embedding model (bge-base) and reranker (`BAAI/bge-reranker-base`) baked in, `vectordb/` copied, port 7860, kept **private** (UC IPM terms). Secrets `KB_API_KEY`, `OPENROUTER_API_KEY`, `GROQ_API_KEY`; LLM = cloud providers only (`strawberry-rag/docs/DEPLOY.md`).
- **Current HF facts:**
  - CPU Basic: 2 vCPU, 16 GB RAM, 50 GB disk, free; CPU Upgrade: 8 vCPU, 32 GB, $0.03/h. https://huggingface.co/docs/hub/spaces-gpus, https://huggingface.co/pricing
  - A free cpu-basic Space sleeps after 48 h without activity and wakes when someone visits. https://huggingface.co/docs/hub/spaces-gpus
  - "Gradio and Docker Spaces run on compute and require a paid plan to create: PRO for personal accounts" (PRO $9/month). https://huggingface.co/docs/hub/spaces-overview, https://huggingface.co/pricing. **This changes DEPLOY.md's "free" assumption.**
  - Space disk is ephemeral. Persistent data goes in attached Storage Buckets; bucket storage pricing on the pricing page is per TB/month. https://huggingface.co/docs/hub/spaces-storage
  - Secrets/variables are set in Space settings; Docker build-time secrets go through `RUN --mount=type=secret`. https://huggingface.co/docs/hub/spaces-sdks-docker
- **Fit:**
  - RAG API: needs about 2 GB RAM (DEPLOY.md), which fits CPU Basic.
  - Ollama qwen2.5:7b/14b: cannot run usefully on 2 shared vCPUs with no GPU, so the cloud LLM quotas apply (OpenRouter free 50 req/day; Groq ≈200k tokens/day/model; DEPLOY.md).
  - Vision `model.pt`: 1,216,025,739 bytes. It fits the disk and RAM on paper. CPU latency on 2 vCPU was not measured.
- **URL stability:** fixed `*.hf.space` URL. Uptime does not depend on the lab server, but there is a cold start after sleep.
- **Effort:** about 1 day (build and test the image, wire app/weather URLs, and also package vision if needed).
- **Risks:**
  - Secrets live on a third party.
  - A private Space is needed for UC IPM content, but a private Space is not reachable by public growers without auth.
  - Vision training-photo licences (69% CC-BY-NC) apply if the weights are published.
  - The weather block belongs to another person and is not part of this plan.

## (c) NCCU campus server

- **Ask IT:**
  - a VM or container that runs continuously and restarts services on boot (systemd or Docker restart policy);
  - a fixed hostname under the nccu.edu.tw domain, or a public IP with HTTPS/TLS certificate;
  - inbound 443, or permission to run `cloudflared` outbound;
  - CPU/RAM for the RAG API (~2 GB) and vision (1.2 GB weights), and a GPU if the local LLM is needed (qwen2.5:7b Q4 ≈ 6 GB VRAM, DEPLOY.md);
  - acceptable-use and data rules for third-party API keys and UC IPM content;
  - backups and maintenance windows.
- **Cost:** not known. It depends on NCCU IT policy and was not found online.
- **URL stability/uptime:** best, if IT supplies systemd and a DNS name.
- **Effort/latency:** depends on IT lead time; migration is about 1 day.
- **Risks:** lead time may exceed the semester; public exposure rules; the same UC IPM licence limits.

## Recommendation

For the demo period, keep the current server and switch to **(a) a named Cloudflare Tunnel on a cheap domain**.
- It removes the changing-URL problem with the least change: same code, same GPU, same local Ollama, no new LLM quota pressure.
- Add an external uptime check, and keep the bashrc hook and watchdogs for restarts.

Keep **(b) HF Spaces as the fallback** for "server down" situations. It now needs HF PRO to create a Docker Space, it runs without Ollama, and it must stay private because of UC IPM terms.

Raise **(c)** with NCCU IT only if the project continues after the semester.

## Owner decisions

- [ ] Create a Cloudflare account and choose and buy a domain (check the TLD price at checkout).
- [ ] Choose a locally managed tunnel (`cloudflared tunnel login`) or a remotely managed one (token), and decide where the credential is stored.
- [ ] Choose hostnames for RAG, app and weather. For weather, ask its owner before changing that block.
- [ ] Decide on public versus access-restricted exposure, given UC IPM terms (educational use only).
- [ ] Choose an uptime monitor and who gets alerts.
- [ ] HF fallback: pay for PRO or not, keep the Space private, set secrets, choose whether to include vision.
- [ ] Decide whether to ask NCCU IT for a server (list above).
- [ ] Choose the licence for any published vision weights (CC-BY-NC training photos; see `MODEL_CARD_vision.md`).
