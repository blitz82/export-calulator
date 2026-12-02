"""Private worker entry point; the application launcher is the only public EXE."""
import json
from pathlib import Path
import sys

from epms.local_ocr import recognize_in_worker


def main():
    if len(sys.argv) != 3:
        raise ValueError("OCR worker requires input and output paths")
    result = recognize_in_worker(Path(sys.argv[1]).read_bytes())
    Path(sys.argv[2]).write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
