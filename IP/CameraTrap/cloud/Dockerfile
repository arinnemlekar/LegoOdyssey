# Container for the Cloud Run upload service.
FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    HF_HUB_DISABLE_TELEMETRY=1 \
    CLIP_MODEL_DIR=/model

# Libraries the image tools (OpenCV, used by MegaDetector) need.
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0     && rm -rf /var/lib/apt/lists/*

# CPU-only PyTorch (+ matching torchvision for MegaDetector): Cloud Run has no GPU,
# and this version is ~5x smaller.
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download the AI model once, while building, so the service starts faster.
RUN python -c "from transformers import CLIPModel, CLIPProcessor; \
m='openai/clip-vit-base-patch32'; \
CLIPModel.from_pretrained(m, use_safetensors=True).save_pretrained('/model'); \
CLIPProcessor.from_pretrained(m).save_pretrained('/model')"

# MegaDetector v6 (finds animals and draws boxes), from Microsoft's AI for Good Lab.
ENV MEGADETECTOR_PATH=/megadetector/MDV6-yolov10-e-1280.pt     YOLO_CONFIG_DIR=/tmp/ultralytics
RUN mkdir -p /megadetector && python -c "import urllib.request; urllib.request.urlretrieve('https://zenodo.org/records/15398270/files/MDV6-yolov10-e-1280.pt?download=1', '/megadetector/MDV6-yolov10-e-1280.pt')"

COPY *.py animals.txt ./

# One photo at a time per instance; long timeout covers the first (cold) start.
CMD exec gunicorn --bind :$PORT --workers 1 --threads 1 --timeout 120 main:app
