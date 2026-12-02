"""Offline OCR using the bundled Tesseract library and pinned language models."""
from io import BytesIO
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import re

from PIL import Image

MODEL_DIR = Path(__file__).with_name("tessdata")
METHOD = "내장 OCR (Tesseract)"


def _lines(api, image, psm):
    from tesserocr import RIL
    api.SetPageSegMode(psm)
    api.SetImage(image)
    api.SetSourceResolution(300)
    if not api.Recognize(timeout=15000):
        raise RuntimeError("OCR recognition timed out")
    iterator = api.GetIterator()
    lines, words = [], []
    if iterator is None:
        return lines
    while True:
        raw = iterator.GetUTF8Text(RIL.WORD)
        box = iterator.BoundingBox(RIL.WORD)
        if raw and raw.strip() and box:
            left, top, right, bottom = box
            words.append({"text": raw.strip(), "index": len(words),
                          "rect": [left, top, right-left, bottom-top]})
        if iterator.IsAtFinalElement(RIL.TEXTLINE, RIL.WORD):
            if words:
                lines.append({"text": " ".join(w["text"] for w in words),
                              "index": len(lines), "words": words})
            words = []
        if not iterator.Next(RIL.WORD):
            break
    return lines


def recognize(image):
    # The native library does not accept every Unicode absolute model path.
    # A worker with the model directory as its CWD can use an ASCII relative
    # path, without changing the main app's working directory or global state.
    with tempfile.TemporaryDirectory(prefix="epms-ocr-") as folder:
        source = Path(folder) / "image.png"
        output = Path(folder) / "result.json"
        source.write_bytes(image)
        env = os.environ.copy()
        if getattr(sys, "frozen", False):
            command = [sys.executable, "--ocr-worker"]
        else:
            command = [sys.executable, "-m", "epms.ocr_worker"]
            env["PYTHONPATH"] = os.pathsep.join(str(Path(p or os.getcwd()).resolve()) for p in sys.path)
        result = subprocess.run([*command, str(source), str(output)], cwd=MODEL_DIR,
                                env=env, capture_output=True, timeout=30,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if result.returncode:
            raise RuntimeError("Bundled OCR worker failed")
        return json.loads(output.read_text(encoding="utf-8"))


def recognize_in_worker(image):
    from tesserocr import OEM, PSM, PyTessBaseAPI

    # Never use machine-installed tessdata, PATH programs or online downloads.
    with Image.open(BytesIO(image)) as source:
        bitmap = source.convert("RGB")
    try:
        with PyTessBaseAPI(path="./", lang="kor+eng",
                          oem=OEM.LSTM_ONLY, psm=PSM.AUTO) as api:
            lines = _lines(api, bitmap, PSM.AUTO)
            # AUTO may omit a sparse centered heading. Re-read only the header;
            # never invent a certificate title or duplicate already read values.
            if bitmap.height > bitmap.width and not any("수출신고필증" in re.sub(r"\s", "", l["text"]) for l in lines):
                with bitmap.crop((0, 0, bitmap.width, max(1, bitmap.height//5))) as header:
                    for line in _lines(api, header, PSM.SINGLE_BLOCK):
                        if "수출신고필증" in re.sub(r"\s", "", line["text"]):
                            lines.insert(0, line)
        # Re-read declaration identifiers with the English model. Korean OCR
        # can confuse the final ASCII check character with a multiplication sign.
        identifiers = [w for line in lines for w in line["words"]
                       if re.fullmatch(r"\d{5}-?\d{2}-?\d{5,6}[^\s]?", w["text"])]
        if identifiers:
            with PyTessBaseAPI(path="./", lang="eng", oem=OEM.LSTM_ONLY,
                              psm=PSM.SINGLE_WORD) as api:
                api.SetVariable("tessedit_char_whitelist", "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ-")
                for word in identifiers:
                    x, y, w, h = word["rect"]
                    with bitmap.crop((max(0,x-4), max(0,y-4), min(bitmap.width,x+w+4), min(bitmap.height,y+h+4))) as crop:
                        api.SetImage(crop)
                        if api.Recognize(timeout=3000):
                            candidate = api.GetUTF8Text().strip()
                            if re.fullmatch(r"\d{5}-?\d{2}-?\d{5}[0-9A-Z]{1,2}", candidate):
                                word["text"] = candidate
            for line in lines:
                line["text"] = " ".join(word["text"] for word in line["words"])
        return {"width": bitmap.width, "height": bitmap.height, "angle": 0,
                "text": "\n".join(line["text"] for line in lines), "lines": lines}
    finally:
        bitmap.close()
