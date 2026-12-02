"""Write an offline page for auditing the topic -> class map (one decision per kept topic).

Each kept topic shows its class id, the class name used in the zero-shot prompts, image counts per
income level and up to --per-group random previews from L1 and from L4-test (previews come from
the label-audit reviewer pack, so only those two groups have them). The reviewer picks ok /
rename / drop with a note and exports classmap_review.csv. No model output is shown.

    uv run --locked python experiments/e1_core/workflows/classmap_review_page.py \
        --run <runs>/clip_l14__dollarstreet__en3 --pack outputs/e1-audit/draft2/reviewer_pack \
        --output outputs/e1-audit/classmap/review.html
"""
import argparse
import csv
import html
import json
import os
import random
from collections import Counter, defaultdict
from pathlib import Path

PAGE = """<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Rà class map E1</title>
<style>
:root {{ color-scheme: light dark; --bg:#fff; --fg:#1b1b1b; --muted:#666; --line:#ddd; --card:#f6f6f6; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#161616; --fg:#eee; --muted:#aaa; --line:#333; --card:#202020; }} }}
body {{ background:var(--bg); color:var(--fg); font:15px/1.45 system-ui, sans-serif; margin:0 auto; max-width:1100px; padding:16px; }}
.row {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:12px; margin:14px 0; }}
.meta {{ color:var(--muted); font-size:13px; }} .thumbs {{ display:flex; flex-wrap:wrap; gap:6px; margin:6px 0; }}
.thumbs img {{ height:120px; border-radius:6px; }} .g {{ font-size:12px; color:var(--muted); margin-top:6px; }}
.ctl {{ display:flex; flex-wrap:wrap; gap:12px; align-items:center; margin-top:8px; }}
input[type=text] {{ flex:1; min-width:220px; padding:6px; background:var(--bg); color:var(--fg); border:1px solid var(--line); border-radius:6px; }}
button {{ padding:8px 14px; border-radius:8px; border:0; background:#257de0; color:#fff; font-weight:600; cursor:pointer; }}
</style></head><body>
<h1>Rà class map E1 · {n} topic</h1>
<p>Với mỗi topic Dollar Street, xét xem <b>tên lớp dùng trong prompt</b> có mô tả đúng vật mà topic ghi lại ở mọi mức
thu nhập không. <b>ok</b>: tên đúng. <b>rename</b>: ghi tên tốt hơn vào note. <b>drop</b>: topic không nên dùng làm lớp
(ví dụ quá mơ hồ). Ảnh mẫu ngẫu nhiên, không có dự đoán của mô hình.</p>
{rows}
<p><button onclick="exportCsv()">Xuất CSV</button> <span class="meta" id="status"></span></p>
<script>
const topics = {topics_json};
function exportCsv() {{
  const out = [["topic","class_id","prompt_name","decision","note"]];
  let missing = 0;
  topics.forEach((t, i) => {{
    const d = document.querySelector(`input[name=d${{i}}]:checked`);
    if (!d) missing++;
    out.push([t.topic, t.class_id, t.en, d ? d.value : "", document.getElementById("n" + i).value]);
  }});
  if (missing) {{ document.getElementById("status").textContent = `Còn ${{missing}} topic chưa chọn.`; return; }}
  const csv = out.map(r => r.map(x => '"' + String(x).replace(/"/g, '""') + '"').join(",")).join("\\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([csv], {{type: "text/csv"}}));
  a.download = "classmap_review.csv"; a.click();
  document.getElementById("status").textContent = "Đã xuất classmap_review.csv";
}}
</script></body></html>"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--pack", type=Path, required=True)
    ap.add_argument("--class-map", type=Path, default=Path("protocol/dollarstreet/class_map.csv"))
    ap.add_argument("--households", type=Path, default=Path("protocol/dollarstreet/households.csv"))
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--per-group", type=int, default=6)
    ap.add_argument("--seed", type=int, default=20261202)
    a = ap.parse_args()
    with open(a.class_map, newline="", encoding="utf-8") as f:
        kept = [r for r in csv.DictReader(f) if r["keep"].strip() == "1"]
    with open(a.households, newline="", encoding="utf-8") as f:
        level = {r["household"]: r["level"] if r["level"] != "L4" else "L4-" + r["role"]
                 for r in csv.DictReader(f)}
    run = json.loads((a.run / "run.json").read_text(encoding="utf-8"))
    with open(a.pack / "queue.csv", newline="", encoding="utf-8") as f:
        preview = {r["id"]: r["image"] for r in csv.DictReader(f)}
    counts, pool = defaultdict(Counter), defaultdict(lambda: defaultdict(list))
    for im in run["images"]:
        g = level[im["household"]]
        for t in (x.strip() for x in im["topics"].split("|")):
            counts[t][g] += 1
            if im["id"] in preview and im.get("multi_topic", "0") == "0":
                pool[t][g].append(im["id"])
    rng = random.Random(a.seed)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    base = Path(os.path.relpath(a.pack, a.output.parent))
    rows = []
    for i, r in enumerate(kept):
        t = r["topic"]
        c = counts[t]
        blocks = []
        for g in ("L1", "L4-test"):
            ids = sorted(pool[t][g])
            pick = rng.sample(ids, min(a.per_group, len(ids)))
            imgs = "".join(f'<img loading="lazy" src="{html.escape(str(base / preview[x]))}" alt="">'
                           for x in pick)
            blocks.append(f'<div class="g">{g}: {c[g]} ảnh</div><div class="thumbs">{imgs or "không có ảnh"}</div>')
        levels = ", ".join(f"{g} {c[g]}" for g in ("L1", "L2", "L3", "L4-dev", "L4-calib", "L4-test"))
        radios = "".join(f'<label><input type="radio" name="d{i}" value="{v}"> {v}</label>'
                         for v in ("ok", "rename", "drop"))
        rows.append(f'<div class="row"><b>{i + 1}. {html.escape(t)}</b> → lớp <code>{r["class_id"]}</code>, '
                    f'prompt "<b>{html.escape(r["en"])}</b>"<div class="meta">{levels}</div>'
                    f'{"".join(blocks)}<div class="ctl">{radios}'
                    f'<input type="text" id="n{i}" placeholder="note / tên đề xuất"></div></div>')
    topics = [dict(topic=r["topic"], class_id=r["class_id"], en=r["en"]) for r in kept]
    a.output.write_text(PAGE.format(n=len(kept), rows="\n".join(rows),
                                     topics_json=json.dumps(topics, ensure_ascii=False)),
                        encoding="utf-8")
    print(f"Wrote {a.output} ({len(kept)} topics)")


if __name__ == "__main__":
    main()
