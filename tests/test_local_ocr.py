import json
from pathlib import Path
import sys

import pytest

from epms import ocr
from epms.local_ocr import MODEL_DIR


@pytest.mark.skipif(sys.platform != 'win32', reason='Windows distribution acceptance')
@pytest.mark.parametrize('rotation', [0, 90])
def test_real_bundled_scan_without_powershell_or_installed_languages(monkeypatch, rotation):
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from ocr_benchmark_fixtures import raster, vector

    pdfmetrics.registerFont(TTFont('BenchmarkKorean', 'C:/Windows/Fonts/malgun.ttf'))
    monkeypatch.setenv('PATH', '')
    monkeypatch.setenv('PSExecutionPolicyPreference', 'Restricted')
    monkeypatch.setenv('TESSDATA_PREFIX', 'nonexistent-machine-language-directory')
    scanned = raster(vector({}), 2.5)
    if rotation:
        from io import BytesIO
        from contextlib import closing
        with ocr.open_pdf(scanned) as document:
            with closing(document[0]) as page:
                page.set_rotation(rotation)
            output = BytesIO()
            document.save(output)
            scanned = output.getvalue()
    pages = ocr.extract(scanned)
    assert pages[0]['method'] == ocr.SCAN_METHOD
    assert not pages[0]['warning']
    row, = pages[0]['rows']
    assert {key: row[key] for key in ('number', 'line', 'hs', 'kg', 'usd')} == {
        'number': '12345-26-012345X', 'line': '001', 'hs': '0806.10-0000', 'kg': '18', 'usd': '120'}
    for field in ('number', 'line', 'kg', 'usd'):
        assert len(pages[0]['evidence'][0][field]['box']) == 4


def test_bundled_language_assets_match_pinned_manifest():
    from epms.oss_inventory import sha256
    record = json.loads((MODEL_DIR / 'manifest.json').read_text(encoding='utf-8'))
    assert {'kor.traineddata', 'eng.traineddata', 'osd.traineddata'} <= record['files'].keys()
    for name, item in record['files'].items():
        assert sha256(MODEL_DIR / name) == item['sha256']
