"""Command line: vlm-probe prepare-demo | prepare-cifar | validate | run | dollarstreet-* | ..."""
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
    for name in ('fit-selectors', 'apply-selectors'):
        cmd = sub.add_parser(name)
        for flag in ('run', 'output', 'config' if name == 'fit-selectors' else 'artifact'):
            cmd.add_argument('--' + flag, required=True)
    cmd = sub.add_parser('evaluate-transfer')
    for flag in ('source', 'target', 'config', 'output'):
        cmd.add_argument('--' + flag, required=True)
    a = parser.parse_args()

    if a.command == "dollarstreet-protocol":
        from .datasets.dollarstreet import write_protocol_tables
        print(write_protocol_tables(a.metadata, a.protocol, a.imagenet_map))
    elif a.command == "dollarstreet-manifest":
        from .datasets.dollarstreet import build_manifest
        print(build_manifest(a.metadata, a.images, a.protocol, a.output, a.allow_missing))
    elif a.command == 'evaluate-transfer':
        from .selective_metrics import evaluate_transfer
        evaluate_transfer(a.source, a.target, a.config, a.output)
    elif a.command in ('fit-selectors', 'apply-selectors'):
        from .selectors import fit_selectors, apply_selectors
        if a.command == 'fit-selectors':
            fit_selectors(a.run, a.config, a.output)
        else:
            apply_selectors(a.run, a.artifact, a.output)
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
