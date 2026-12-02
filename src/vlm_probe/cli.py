"""Command line: vlm-probe fetch | prepare-demo | prepare-cifar | validate | run | dollarstreet-* | ..."""
import argparse

from .data import SPLITS, prepare_cifar, prepare_demo, read_manifest
from .run import run


def main():
    parser = argparse.ArgumentParser(prog="vlm-probe")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("prepare-demo").add_argument("--output", required=True)
    cifar = sub.add_parser("prepare-cifar")
    cifar.add_argument("--output", required=True)
    cifar.add_argument("--per-class", type=int, default=20)
    cifar.add_argument("--seed", type=int, default=42)
    cifar.add_argument("--split", choices=SPLITS, default="dev")
    sub.add_parser("validate").add_argument("manifest")
    r = sub.add_parser("run")
    r.add_argument("--config", required=True)
    r.add_argument("--manifest", required=True)
    r.add_argument("--output", required=True)
    r.add_argument("--split", choices=SPLITS, help="only rows of this split (default: all rows)")
    r.add_argument("--prompts", help="prompt pool JSON, e.g. protocol/prompts/dollarstreet.json")
    r.add_argument("--device", choices=("auto", "cpu", "cuda", "mps"), default="auto")
    r.add_argument("--batch-size", type=int, default=16)
    r.add_argument("--seed", type=int, default=42, help="bootstrap seed")
    r.add_argument("--cache-dir", help="reuse/resume image embeddings here (e.g. Google Drive)")
    ds = sub.add_parser("dollarstreet-protocol",
                        help="write households.csv, topic_stats.csv and a draft class_map.csv")
    ds.add_argument("--metadata", required=True, help="images_v2.csv")
    ds.add_argument("--protocol", default="protocol/dollarstreet")
    ds.add_argument("--imagenet-map", help="topics_to_imagenet_classes_map.json (hint column)")
    dm = sub.add_parser("dollarstreet-manifest", help="manifest from the audited class map")
    dm.add_argument("--metadata", required=True)
    dm.add_argument("--images", required=True, help="folder that contains assets/")
    dm.add_argument("--protocol", default="protocol/dollarstreet")
    dm.add_argument("--output", required=True)
    dm.add_argument("--allow-missing", action="store_true",
                    help="skip missing image files (listed in source.json)")
    df = sub.add_parser("dollarstreet-fetch", help="original images of kept topics from HF")
    df.add_argument("--metadata", required=True)
    df.add_argument("--images", required=True, help="output folder (files go to <imageRelPath>)")
    df.add_argument("--protocol", default="protocol/dollarstreet")
    df.add_argument("--topics", help="comma-separated HF topic splits (default: every kept topic)")
    dd = sub.add_parser("dollarstreet-dedup",
                        help="drop repeated image bytes from manifest.csv (in place) before run")
    dd.add_argument("--manifest", required=True, help="manifest.csv from dollarstreet-manifest")
    dd.add_argument("--report-dir",
                    help="where duplicate_content.csv and cohort_flow.json go (default: manifest folder)")
    dd.add_argument("--protocol", help="also write cohort_pre_dedup.csv (groups from households.csv)")
    fe = sub.add_parser("fetch", help="download a dataset at its pinned revision")
    fe.add_argument("dataset", choices=("dollarstreet", "concept-frequency", "imagenet-val",
                                        "let-it-wag"))
    fe.add_argument("--root", default="data/raw")
    fe.add_argument("--from", dest="source",
                    help="dollarstreet: local copy of the Kaggle dataset (holds images_v2.csv, assets/)")
    fe.add_argument("--protocol", default="protocol/dollarstreet")
    mr = sub.add_parser("merge-runs", help="one run from runs over image batches")
    mr.add_argument("--part", action="append", required=True, help="run folder; repeat")
    mr.add_argument("--output", required=True)
    an = sub.add_parser("analyze", help="E1 analysis over runs + protocol (CPU)")
    an.add_argument("--run", action="append", required=True,
                    help="run folder; repeat once per checkpoint")
    an.add_argument("--protocol", default="protocol/dollarstreet")
    an.add_argument("--output", required=True)
    a = parser.parse_args()

    if a.command == "dollarstreet-protocol":
        from .datasets.dollarstreet import write_protocol_tables
        print(write_protocol_tables(a.metadata, a.protocol, a.imagenet_map))
    elif a.command == "dollarstreet-manifest":
        from .datasets.dollarstreet import build_manifest
        print(build_manifest(a.metadata, a.images, a.protocol, a.output, a.allow_missing))
    elif a.command == "dollarstreet-fetch":
        from .datasets.dollarstreet import fetch_hf_images
        print(fetch_hf_images(a.metadata, a.protocol, a.images,
                              a.topics.split(",") if a.topics else None))
    elif a.command == "dollarstreet-dedup":
        from .datasets.dollarstreet import remove_duplicate_content
        print(remove_duplicate_content(a.manifest, a.report_dir, a.protocol))
    elif a.command == "fetch":
        from .fetch import fetch
        print(fetch(a.dataset, a.root, a.source, a.protocol))
    elif a.command == "merge-runs":
        from .run import merge_runs
        print(merge_runs(a.part, a.output))
    elif a.command == "analyze":
        from .analysis import analyze
        print(analyze(a.run, a.protocol, a.output))
    elif a.command == "prepare-demo":
        print(prepare_demo(a.output))
    elif a.command == "prepare-cifar":
        print(prepare_cifar(a.output, a.per_class, a.seed, a.split))
    elif a.command == "validate":
        classes, rows = read_manifest(a.manifest)
        print(f"Valid: {len(rows)} images, {len(classes)} classes")
    else:
        run(a.config, a.manifest, a.output, a.split, a.device, a.batch_size, a.cache_dir, a.seed,
            a.prompts)
