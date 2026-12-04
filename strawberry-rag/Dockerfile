# Option B: CPU-only image for Hugging Face Spaces (Docker SDK) or any container host.
# The LLM comes from cloud providers (set OPENROUTER_API_KEY / GROQ_API_KEY as secrets);
# KB_LLM_PROVIDERS can list the lab's Ollama too if it is exposed through a tunnel.
FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
ENV HF_HOME=/app/.cache \
    KB_LLM_PROVIDERS=openrouter,groq,groq-alt \
    KB_RATE_LIMIT=10
# Bake the embedding model and the reranker into the image so start-up needs no download.
RUN python -c "from sentence_transformers import SentenceTransformer as S, CrossEncoder as C; \
S('BAAI/bge-base-en-v1.5'); C('BAAI/bge-reranker-base')"
COPY config.yaml labels.yaml jh_products.yaml ./
COPY kb kb
COPY vectordb vectordb
RUN mkdir -p data && chmod -R a+rwX /app
EXPOSE 7860
CMD ["uvicorn", "kb.api:app", "--host", "0.0.0.0", "--port", "7860"]
