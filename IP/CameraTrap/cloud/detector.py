"""Find animals in a photo and draw a box around each one.

Uses MegaDetector, a free AI model from Microsoft's AI for Good Lab that was
trained on millions of camera-trap photos. It doesn't know species; it finds
"animal", "person" and "vehicle", even when only part of an animal (a tail, a
leg, a face at the edge) is in the picture. Then classifier.py looks closely
at the animal's box to name the species.

Model: MegaDetector v6, "yolov10-e" version (https://zenodo.org/records/15398270),
run with the ultralytics library.
"""

import os

from ultralytics import YOLO

MODEL_PATH = os.environ.get("MEGADETECTOR_PATH", "/megadetector/MDV6-yolov10-e-1280.pt")
IMAGE_SIZE = 960            # the photo is resized to this for detection (trap photos are 800 px)
MIN_CONFIDENCE = 0.15       # ignore guesses less sure than this
KINDS = {0: "animal", 1: "person", 2: "vehicle"}

_model = YOLO(MODEL_PATH)


def detect(image):
    """Find animals, people and vehicles in a PIL image.

    Returns a list like [{"kind": "animal", "confidence": 0.92,
    "box": [left, top, right, bottom]}], most confident first. Box numbers are
    fractions of the photo's width and height (0 to 1), so they work at any size.
    """
    image = image.convert("RGB")
    width, height = image.size
    result = _model.predict(image, imgsz=IMAGE_SIZE, conf=MIN_CONFIDENCE, device="cpu", verbose=False)[0]
    found = []
    for (x1, y1, x2, y2), confidence, kind in zip(result.boxes.xyxy.tolist(),
                                                  result.boxes.conf.tolist(),
                                                  result.boxes.cls.tolist()):
        found.append({
            "kind": KINDS.get(int(kind), "other"),
            "confidence": round(confidence, 3),
            "box": [round(x1 / width, 4), round(y1 / height, 4), round(x2 / width, 4), round(y2 / height, 4)],
        })
    return sorted(found, key=lambda d: d["confidence"], reverse=True)


def crop(image, box, padding=0.5, min_pixels=96):
    """Cut out one detection's box (plus a little extra around it) for a closer look."""
    width, height = image.size
    left, top, right, bottom = box[0] * width, box[1] * height, box[2] * width, box[3] * height
    pad_x = max((right - left) * padding, (min_pixels - (right - left)) / 2, 0)
    pad_y = max((bottom - top) * padding, (min_pixels - (bottom - top)) / 2, 0)
    return image.crop((max(0, int(left - pad_x)), max(0, int(top - pad_y)),
                       min(width, int(right + pad_x)), min(height, int(bottom + pad_y))))
