#!/usr/bin/env bash
set -euo pipefail
# Only a generated QA fixture is mounted, read-only. No user PDFs or secrets.
image=verapdf/cli@sha256:d5ee329657cf9bc4b2400392dd54c7d0a0ce9980ff6fa2da5590eebeec007cdb
docker pull "$image"
status=0
docker run --rm --network none -v "$PWD/qa-results:/data:ro" "$image" --flavour 2b --format xml /data/archive.pdf /data/archive-unicode.pdf /data/archive-ocr.pdf > qa-results/pdfa-validation.xml || status=$?
echo "VERAPDF exit code: $status"
head -c 10000 qa-results/pdfa-validation.xml || true
echo
python3 - <<'PY'
import xml.etree.ElementTree as ET
root=ET.parse('qa-results/pdfa-validation.xml').getroot()
reports=[e for e in root.iter() if e.tag.split('}')[-1]=='validationReport']
assert len(reports)==3, 'Expected three veraPDF validation reports'
for report in reports:
 print('VERAPDF PDF/A-2b:',report.attrib)
 if report.attrib.get('isCompliant')!='true':
  for e in report.iter():
   if e.tag.split('}')[-1]=='rule' and e.attrib.get('status')=='failed': print('FAILED RULE',e.attrib)
 assert report.attrib.get('isCompliant')=='true', 'PDF/A-2b validation failed'
PY
