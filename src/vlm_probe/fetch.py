"""Download the datasets of E1 and the concept-frequency study at pinned revisions.

    vlm-probe fetch <dataset> [--root data/raw] [--from DIR]

Each dataset goes to <root>/<dataset>/ with the layout the experiment scripts read, and every file is
checked against a pinned size or hash, so a second call only fills in what is missing:

  dollarstreet       images_v2.csv of Kaggle dataset mlcommons/the-dollar-street-dataset version 4
                     (needs Kaggle credentials: ~/.kaggle/kaggle.json or KAGGLE_USERNAME/KAGGLE_KEY)
                     and the original images of the kept topics (class map), from the Hugging Face
                     mirror pinned in protocol.json, or copied from --from (a local copy of the Kaggle
                     dataset, the folder that holds images_v2.csv and assets/)
  concept-frequency  label lists, LAION-400M search counts and published accuracies of
                     bethgelab/frequency_determines_performance @ 11ef009 (git blob hashes checked)
  imagenet-val       ILSVRC/imagenet-1k @ 49e2ee2, validation parquet shards and classes.py
                     (gated: accept the terms on Hugging Face and set HF_TOKEN)
  let-it-wag         bethgelab/Let-It-Wag @ e052bb4, parquet shards and README.md (label names)
"""
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

DOLLARSTREET_KAGGLE = "mlcommons/the-dollar-street-dataset/4"
CF_REPO = "bethgelab/frequency_determines_performance"
CF_REVISION = "11ef009f9d0d9c0d190b4ede58e07d378ef79d32"
CF_FILES = {
    "README.md", "LICENSE", "zero_shot_evaluations/imagenet_ensemble_results.json",
    "let_it_wag_datasets/let_it_wag_class_list.txt",
    "let_it_wag_datasets/evaluations/let_it_wag_ensemble_results.json",
}
CF_COUNT_SUFFIXES = ("_laion400m_integrated_tlemmatized_i0.7_search_counts.json",
                     "_laion400m_rampp0.7_search_counts.json")
# repo, revision, shard prefix, shards, bytes of the shards, extra files, gated
HUB = {
    "imagenet-val": ("ILSVRC/imagenet-1k", "49e2ee26f3810fb5a7536bbf732a7b07389a47b5",
                     "data/validation-", 14, 6_693_093_726, ("README.md", "classes.py"), True),
    "let-it-wag": ("bethgelab/Let-It-Wag", "e052bb4994db06c9dd44d6e2e17ed5cb2a6001fe",
                   "data/train-", 9, 4_911_914_985, ("README.md",), False),
}
DATASETS = ("dollarstreet", "concept-frequency", *HUB)


def same_size(path, size):
    return path.is_file() and path.stat().st_size == size


def dollarstreet(root, protocol_dir="protocol/dollarstreet", source=None):
    from .datasets.dollarstreet import copy_images, fetch_hf_images, read_spec
    from .data import sha256

    dest = Path(root) / "dollarstreet"
    dest.mkdir(parents=True, exist_ok=True)
    spec = read_spec(protocol_dir)
    metadata = dest / spec["metadata"]["file"]
    if not (metadata.is_file() and sha256(metadata) == spec["metadata"]["sha256"]):
        local = Path(source) / spec["metadata"]["file"] if source else None
        if local and local.is_file():
            shutil.copyfile(local, metadata)
        else:
            with tempfile.TemporaryDirectory() as tmp:
                member = f"dataset_dollarstreet/{spec['metadata']['file']}"
                subprocess.run(["uv", "tool", "run", "--from", "kaggle==2.2.5", "--with", "six",
                                "kaggle", "datasets", "download", DOLLARSTREET_KAGGLE, "-f", member,
                                "-p", tmp, "--unzip"], check=True)
                shutil.copyfile(Path(tmp) / Path(member).name, metadata)
        if sha256(metadata) != spec["metadata"]["sha256"]:
            raise ValueError(f"{metadata} does not match the sha256 in protocol.json")
    if source:
        counts = copy_images(metadata, protocol_dir, source, dest)
    else:
        counts = fetch_hf_images(metadata, protocol_dir, dest)
    return dict(dataset="dollarstreet", folder=str(dest), images=counts)


def git_blob_sha(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def concept_frequency(root):
    dest = Path(root) / "concept-frequency"
    url = f"https://api.github.com/repos/{CF_REPO}/git/trees/{CF_REVISION}?recursive=1"
    with urllib.request.urlopen(url, timeout=60) as r:
        tree = json.load(r)
    if tree["truncated"] or tree["sha"] != CF_REVISION:
        raise ValueError(f"Cannot list the files of {CF_REPO} @ {CF_REVISION}")
    blobs = {t["path"]: t for t in tree["tree"] if t["type"] == "blob"}
    counts = {p for p in blobs if p.startswith("search_counts/") and p.endswith(CF_COUNT_SUFFIXES)}
    if CF_FILES - blobs.keys() or not counts:
        raise ValueError(f"{CF_REPO} @ {CF_REVISION} lacks expected files")
    fetched = 0
    for rel in sorted(CF_FILES | counts):
        path = dest / rel
        if path.is_file() and git_blob_sha(path.read_bytes()) == blobs[rel]["sha"]:
            continue
        raw = f"https://raw.githubusercontent.com/{CF_REPO}/{CF_REVISION}/{rel}"
        with urllib.request.urlopen(raw, timeout=60) as r:
            data = r.read()
        if git_blob_sha(data) != blobs[rel]["sha"]:
            raise ValueError(f"{rel}: git blob hash differs")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        fetched += 1
    return dict(dataset="concept-frequency", folder=str(dest), files=len(CF_FILES | counts),
                fetched=fetched)


def hub(name, root):
    from huggingface_hub import HfApi, hf_hub_download

    repo, revision, prefix, n_shards, total, extra, gated = HUB[name]
    dest = Path(root) / name
    info = HfApi().dataset_info(repo, revision=revision, files_metadata=True, token=False)
    shards = [f for f in info.siblings if f.rfilename.startswith(prefix)
              and f.rfilename.endswith(".parquet")]
    if len(shards) != n_shards or sum(f.size for f in shards) != total:
        raise ValueError(f"The shards of {repo} @ {revision} differ from the pinned list")
    files = shards + [f for f in info.siblings if f.rfilename in extra]
    pending = [f for f in files if not same_size(dest / f.rfilename, f.size)]
    token = os.environ.get("HF_TOKEN") if gated else False
    if gated and pending and not token:
        raise RuntimeError(f"{repo} is gated: accept its terms on Hugging Face and set HF_TOKEN")
    for i, f in enumerate(pending, 1):
        local = Path(hf_hub_download(repo, f.rfilename, repo_type="dataset", revision=revision,
                                     token=token, local_dir=dest))
        if not same_size(local, f.size):
            raise OSError(f"{f.rfilename}: size differs from the pinned revision")
        print(f"{name} [{i}/{len(pending)}] {f.rfilename}", flush=True)
    return dict(dataset=name, folder=str(dest), files=len(files), fetched=len(pending))


def fetch(name, root="data/raw", source=None, protocol_dir="protocol/dollarstreet"):
    if name == "dollarstreet":
        return dollarstreet(root, protocol_dir, source)
    if source:
        raise ValueError("--from applies to dollarstreet only")
    if name == "concept-frequency":
        return concept_frequency(root)
    return hub(name, root)
