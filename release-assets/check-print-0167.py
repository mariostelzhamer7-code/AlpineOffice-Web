"""Regression test for the actual print stylesheet, using Chromium's PDF path."""
import os,sys,shutil,subprocess,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
root=Path(sys.argv[1]).resolve(); stylesheet=next((root/'assets').glob('index-*-0167.css'))
chrome=shutil.which('google-chrome') or shutil.which('chromium'); poppler=shutil.which('pdftotext')
if not chrome or not poppler:
 print('Print PDF regression skipped: Chrome or Poppler unavailable');sys.exit(0)
with tempfile.TemporaryDirectory() as name:
 d=Path(name);fixture=d/'print.html';pdf=d/'print.pdf';bbox=d/'bbox.xml'
 fixture.write_text('''<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="'''+stylesheet.as_uri()+'''"><style>@page {size:21cm 29.7cm;margin:0}@page alpwriter0{size:21cm 29.7cm;margin:0}@page writer-custom{size:21cm 29.7cm;margin:0}</style><body><main>HIDE</main><section class="alp-print-root alp-native-print"><section class="alp-physical-sheet" style="--alp-print-width:21cm;--alp-print-content-width:17cm;--alp-print-height:29.68cm;--alp-print-left:2cm;--alp-print-right:2cm;--alp-print-top:2cm;--alp-print-bottom:2cm;page:alpwriter0!important"><table class="alp-print-table alp-physical-table" style="page:alpwriter0!important"><thead><tr><td class="alp-physical-top"><div style="text-align:center;font-size:9pt">HEADER</div></td></tr></thead><tbody><tr><td><article class="paper alp-layout-paper alp-print-content alp-native-content" style="page:alpwriter0!important;font-family:Arial;font-size:12pt"><p style="margin:0">LEFTMARK</p><p style="margin:0;text-align:right">RIGHTMARK</p></article></td></tr></tbody><tfoot><tr><td class="alp-physical-bottom"><div style="text-align:center;font-size:9pt">FOOTER</div></td></tr></tfoot></table></section></section></body>''')
 subprocess.run([chrome,'--headless','--no-sandbox','--disable-gpu','--no-pdf-header-footer','--print-to-pdf='+str(pdf),'--user-data-dir='+str(d/'profile'),fixture.as_uri()],check=True,timeout=60)
 subprocess.run([poppler,'-bbox',str(pdf),str(bbox)],check=True)
 tree=ET.parse(bbox);pages=tree.findall('.//{*}page');assert len(pages)==1,f'Expected one A4 page, got {len(pages)}'
 page=pages[0];words={w.text:w.attrib for w in page.findall('.//{*}word')}
 assert 'HIDE' not in words
 # 2 cm = 56.69 pt and 19 cm = 538.58 pt. Glyph bearings may add a fraction.
 left=float(words['LEFTMARK']['xMin']);right=float(words['RIGHTMARK']['xMax'])
 upper=float(words['LEFTMARK']['yMin']); lower=float(words['FOOTER']['yMin'])
 print(f'A4 geometry: left={left:.2f}pt right={right:.2f}pt top={upper:.2f}pt footer={lower:.2f}pt')
 assert abs(left-56.69)<3 and abs(right-538.58)<3 and 54<upper<70,(left,right,upper)
 assert lower>760,lower
