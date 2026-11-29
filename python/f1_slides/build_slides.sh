#!/usr/bin/env bash
# Build the F1 slides: docs/F1_Naidu_Cohen_slides.pptx, then the PDF export.
#
#   python/f1_slides/build_slides.sh <frozen commit>
#
# Needs node with pptxgenjs, and LibreOffice for the PDF. The export goes through the
# pptx skill's soffice.py wrapper when PPTX_SKILL_DIR points to it (plain soffice hangs in
# some sandboxes); otherwise it calls soffice directly.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
COMMIT="${1:-$(git -C "$ROOT" rev-parse --short HEAD)}"
SKILL="${PPTX_SKILL_DIR:-/sessions/tender-brave-noether/mnt/.claude/skills/pptx}"
PPTX="$ROOT/docs/F1_Naidu_Cohen_slides.pptx"

node "$ROOT/python/f1_slides/build_slides.js" "$COMMIT"

TMP="$(mktemp -d)"
cp "$PPTX" "$TMP/F1_Naidu_Cohen_slides.pptx"
if [ -f "$SKILL/scripts/office/soffice.py" ]; then
  (cd "$TMP" && python3 "$SKILL/scripts/office/soffice.py" --headless --convert-to pdf F1_Naidu_Cohen_slides.pptx >/dev/null)
else
  (cd "$TMP" && soffice --headless --convert-to pdf F1_Naidu_Cohen_slides.pptx >/dev/null)
fi
cp "$TMP/F1_Naidu_Cohen_slides.pdf" "$ROOT/docs/F1_Naidu_Cohen_slides.pdf"
rm -rf "$TMP"
echo "wrote docs/F1_Naidu_Cohen_slides.pptx and docs/F1_Naidu_Cohen_slides.pdf (commit $COMMIT)"
