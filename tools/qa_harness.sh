#!/usr/bin/env bash
# D9 Track A1 QA harness (D9-GROK-003). Reproducible on the production-baseline mirror (live-mirror/, read-only):
# dims / alpha / premultiply / manifest cross-check / duplicates / naming / alignment vs peers (audit_existing.py),
# seam score (seam_check.py), tone sweeps + headwear x hair + sign hands through the UNCHANGED live engine in headless Chrome,
# classification (classify.py, nothing marked APPROVED), contact sheets, counts + extras (a1_extras.py).
set -euo pipefail
cd "$(dirname "$0")/.."
PY=tools/pyenv/bin/python
(ss -ltn | grep -q ':8765 ') || (nohup python3 -m http.server 8765 >/tmp/d9http.log 2>&1 &) ; sleep 1
python3 tools/make_jobs.py
python3 tools/seam_check.py jobs >/dev/null 2>&1 || true
for k in sweeps hats hands parts random seams; do
  (cd tools && HARNESS=/tools/harness.html node render_engine.js ../qa/jobs_$k.json ../qa/renders/$k | tail -1)
done
python3 tools/audit_existing.py > /tmp/a1_audit.txt
python3 tools/seam_check.py score > /tmp/a1_seam.txt
python3 tools/classify.py > /tmp/a1_classify.txt
python3 tools/contact_sheets.py > /tmp/a1_contact.txt 2>&1 || $PY tools/contact_sheets.py > /tmp/a1_contact.txt
$PY tools/a1_extras.py
(cd tools && HARNESS=/tools/harness.html node render_engine.js ../qa/jobs_sunglasses.json ../qa/renders/sunglasses | tail -1)
$PY tools/a1_extras.py sheet
echo "QA harness done"
