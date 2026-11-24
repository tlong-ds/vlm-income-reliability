"""Inventory of the whole Dollar Street HF mirror (metadata only, no image bytes).

Answers: which households exist per income level across ALL topics, and which topics they
photographed, so a household holdout (households never used in the pilot) can be planned.
Writes <root>/dollarstreet/meta/inventory_all.csv (one row per image: id, split, type, income,
level, country, household, topics).
"""
import csv
from pathlib import Path


def inventory(root, repo="iamshnoo/dollarstreet", out_name="inventory_all.csv"):
    import pyarrow.parquet as pq
    from huggingface_hub import HfApi, HfFileSystem

    from .drive_pilot import income_level

    out = Path(root) / "dollarstreet" / "meta" / out_name
    if out.exists():
        print("exists:", out)
        return out
    api = HfApi()
    sha = api.dataset_info(repo).sha
    files = sorted(f for f in api.list_repo_files(repo, repo_type="dataset", revision=sha)
                   if f.startswith("data/") and f.endswith(".parquet"))
    fs = HfFileSystem()
    cols = ["id", "type", "income", "country_name", "place", "topics"]
    tmp = out.with_suffix(".part")
    n = 0
    with open(tmp, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "split", "type", "income", "level", "country", "household", "topics"])
        for i, f in enumerate(files):
            split = f.split("/")[-1].split("-0")[0]
            with fs.open(f"datasets/{repo}@{sha}/{f}", "rb") as src:
                for r in pq.read_table(src, columns=cols).to_pylist():
                    lvl = income_level(r["income"]) if r["income"] not in (None, "") else ""
                    w.writerow([r["id"], split, r["type"], r["income"], lvl, r["country_name"],
                                r["place"], "|".join(map(str, r["topics"] or []))])
                    n += 1
            if i % 25 == 0:
                print(f"  {i + 1}/{len(files)} files, {n} rows", flush=True)
    tmp.rename(out)
    print("wrote", out, n, "rows")
    return out
