FROM --platform=linux/amd64 python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True \
    PADDLE_PDX_MODEL_SOURCE=modelscope \
    FLAGS_use_mkldnn=0 \
    FLAGS_enable_cinn=0 \
    FLAGS_enable_pir_api=0 \
    FLAGS_enable_pir_in_executor=0

WORKDIR /app

# Runtime libraries required by Paddle/OpenCV on Debian slim images.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    libglib2.0-0 \
    libgl1 \
    libsm6 \
    libxext6 \
    libxrender1 \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./

RUN python -m pip install --upgrade pip && \
    python -m pip install \
    "fastapi>=0.135.2" \
    "uvicorn>=0.42.0" \
    "chardet<6" \
    "pyyaml>=6.0.2" \
    "python-multipart>=0.0.20" \
    "paddleocr>=3.4.0" \
    "paddlepaddle==3.3.0"

COPY main.py ./
COPY utils ./utils
COPY models ./models
COPY README.md ./

EXPOSE 12900

CMD ["python", "main.py"]
