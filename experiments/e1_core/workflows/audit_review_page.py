"""Write review.html into a reviewer pack made by `e1_audit.py prepare`.

The page embeds queue.csv, loads previews from images/ by relative path and exports
review_<name>.csv with the id,flag,note columns that `e1_audit.py merge` reads. It works
offline from the file system; no server or upload is involved.

    uv run --locked python experiments/e1_core/workflows/audit_review_page.py \
        outputs/e1-audit/draft2/reviewer_pack
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

TEMPLATE = Path(__file__).with_name("audit_review_template.html")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("pack", type=Path, help="reviewer_pack directory containing queue.csv")
    ap.add_argument("--name", help="pack name shown in the page (default: parent folder name)")
    a = ap.parse_args()
    queue_path = a.pack / "queue.csv"
    raw = queue_path.read_bytes()
    with open(queue_path, newline="", encoding="utf-8") as f:
        queue = [dict(id=r["id"], image=r["image"], topics=r["topics"],
                      candidate_labels=r["candidate_labels"]) for r in csv.DictReader(f)]
    missing = [r["id"] for r in queue if r["image"] and not (a.pack / r["image"]).exists()]
    if missing:
        raise SystemExit(f"{len(missing)} preview files are missing, e.g. {missing[:3]}")
    pack = dict(name=a.name or a.pack.resolve().parent.name,
                fingerprint=hashlib.sha256(raw).hexdigest()[:16], queue=queue)
    payload = json.dumps(pack, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.read_text(encoding="utf-8").replace("/*__PACK__*/null", payload, 1)
    out = a.pack / "review.html"
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out} ({len(queue)} rows, fingerprint {pack['fingerprint']})")


if __name__ == "__main__":
    main()
