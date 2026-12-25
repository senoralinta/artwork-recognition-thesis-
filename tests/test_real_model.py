"""Optional test with the REAL CLIP model and the real embeddings.

Run:  RUN_REAL_MODEL=1 python -m pytest tests/test_real_model.py -v
(needs the model download and data/embeddings + data/images in the project)
"""
import json
import os
from pathlib import Path

import pytest
from PIL import Image

pytestmark = pytest.mark.skipif(os.getenv("RUN_REAL_MODEL") != "1", reason="set RUN_REAL_MODEL=1 to run")

ROOT = Path(__file__).resolve().parents[1]


def test_reference_images_are_recognized_as_themselves():
    from backend.app.services.recognizer import RECOGNITION_THRESHOLD, get_service
    index = json.loads((ROOT / "data" / "embeddings" / "artwork_index.json").read_text(encoding="utf-8"))
    service = get_service()
    for object_id in index[:5]:
        image = Image.open(ROOT / "data" / "images" / f"{object_id}.jpg").convert("RGB")
        best_id, best_score = service.identify(image, k=1)[0]
        assert int(best_id) == int(object_id)
        assert best_score >= RECOGNITION_THRESHOLD


def test_plain_color_image_is_not_recognized():
    from backend.app.services.recognizer import RECOGNITION_THRESHOLD, get_service
    image = Image.new("RGB", (400, 300), (128, 128, 128))
    _, best_score = get_service().identify(image, k=1)[0]
    assert best_score < RECOGNITION_THRESHOLD
