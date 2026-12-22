#!/usr/bin/env bash
set -euo pipefail
# Only a generated QA fixture is mounted, read-only. No user PDFs or secrets.
docker pull verapdf/cli:v1.30.2
docker run --rm --network none -v "$PWD/qa-results:/data:ro" verapdf/cli:v1.30.2 --flavour 2b --format xml /data/archive.pdf > qa-results/pdfa-validation.xml
python3 - <<'PY'
import xml.etree.ElementTree as ET
root=ET.parse('qa-results/pdfa-validation.xml').getroot()
reports=[e for e in root.iter() if e.tag.split('}')[-1]=='validationReport']
assert reports, 'No veraPDF validation report'
for report in reports:
 print('VERAPDF PDF/A-2b:',report.attrib)
 if report.attrib.get('isCompliant')!='true':
  for e in report.iter():
   if e.tag.split('}')[-1]=='rule' and e.attrib.get('status')=='failed': print('FAILED RULE',e.attrib)
 assert report.attrib.get('isCompliant')=='true', 'PDF/A-2b validation failed'
PY
