"""Automated label audit for the E1 draft2 queue (Kaggle GPU script).

Two open VLMs from families other than CLIP/SigLIP act as independent reviewers A and B and
apply the same five-flag rubric as the human review page. They see the image, the candidate
label(s) and the original topic tags only: no income group, household or E1 model prediction.
Images are the original bytes from the protocol's HF mirror (iamshnoo/dollarstreet @ 57026ca).

Outputs in /kaggle/working: review_<reviewer>.csv (id, flag, note) in the format read by
`e1_audit.py merge`, raw.jsonl with every answer, and run.json.
The queue is rebuilt from the HF rows: images (type=image) of the L1 and L4-test households
with at least one kept topic, exactly as `e1_audit.py prepare` selects them; the sorted ID list
must hash to IDS_SHA256 (computed from the local draft2 scope.csv).
"""
import csv
import gc
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from io import BytesIO
from pathlib import Path

GROUP_HOUSEHOLDS = {"L1": ["antonio", "banda", "bande", "bibi", "butoyi", "chowdhury", "disimasi", "ehegwo", "fofana", "galrbah", "geenkai", "idle", "jacques", "kabore", "kabura", "kenzkai-baykai", "kouleta", "macho", "majuru", "mwe-quidraogo", "nidikumwami", "njoka", "nyanford", "paul", "pierre", "pierre-01", "pierro", "raju", "rutiyomba", "shaw", "sinare", "solijala", "tarimo", "udemba", "wizilamu", "wizilamu-01", "zhakata", "zongo"], "L4-test": ["ahmadinejad", "ashe", "bianma-s", "cabrera-vasquez", "cadena", "cai", "carolina", "castillo", "chang", "datta", "dela-torre-sawtana", "deveney", "diamond-01", "dolezelova", "freeman", "han", "hearne", "juan-caballero", "kimathi", "loun", "merkushev", "milosevic", "misra", "moore", "mukharjee-goshal", "munot", "nazzani", "ochoa-lotero", "oliver", "peters", "ploum", "prayapati", "rajkovic", "ramirez-sanchez", "renato", "restrepo-tejada", "sacramento-de-souza", "sarlak", "sdambulyak", "sharma", "shrivastava", "singh", "theresa-s", "van-kilsdonk", "walugembe", "williams", "yiu", "zhao"]}
TOPIC_EN = {"Cooking pots": "cooking pot", "Stove/hob": "stove", "Toothbrush": "toothbrush", "Front door": "front door", "Soap for hands and body": "hand soap", "Spices": "spices", "Tooth paste": "toothpaste or toothpowder", "Hair brush/comb": "hairbrush or comb", "Light source in livingroom": "light fixture", "Light source in kitchen": "light fixture", "Plate of food": "plate of food", "Switch on/off": "light switch", "Medication": "medicine", "Toys": "toy", "Cleaning equipment": "cleaning equipment", "Light sources": "light fixture", "Bike": "bicycle", "Car": "car", "Boat": "boat"}
IDS_SHA256 = "a2bde5f33f67f8f7a4e10b9687fe116c71aeebb62e2a5d48d00f990a9e3fa5d3"
HF_REPO, HF_REVISION = "iamshnoo/dollarstreet", "57026cadbdd851d02dd74361ca5ca176f9a57760"
TOPIC_SPLITS = ["cooking_pots", "stove_hob", "toothbrush", "front_door", "soap_for_hands_and_body",
                "spices", "tooth_paste", "hair_brush_comb", "light_source_in_livingroom",
                "light_source_in_kitchen", "plate_of_food", "switch_on_off", "medication", "toys",
                "cleaning_equipment", "light_sources", "bike", "car"]
REVIEWERS = [("qwen2.5-vl-7b", "Qwen/Qwen2.5-VL-7B-Instruct", "label"),
             ("internvl3-8b", "OpenGVLab/InternVL3-8B-hf", "label"),
             ("qwen3-vl-8b-def", "Qwen/Qwen3-VL-8B-Instruct", "definition")]
RUN = ["qwen2.5-vl-7b", "internvl3-8b"]  # one model per session avoids GPU memory left by the other
# Post hoc third reviewer (written after the first reviewer flagged L1 light sources as
# "light fixture" mismatches): each class is described by the Dollar Street topics it covers,
# and low-cost or improvised versions count.
DEFINITIONS = {
    "cooking pot": "a pot or pan used for cooking food (topic: Cooking pots)",
    "stove": "the place or appliance where the household cooks: gas or electric stove or hob, charcoal or wood stove, or an open cooking fire (topic: Stove/hob)",
    "toothbrush": "a tool used to brush or clean teeth, including chewing sticks (topic: Toothbrush)",
    "front door": "the main entrance door or doorway of the home, of any material (topic: Front door)",
    "hand soap": "soap used to wash hands and body, in any form (topic: Soap for hands and body)",
    "spices": "spices or seasonings used in cooking, in any container or packaging (topic: Spices)",
    "toothpaste or toothpowder": "toothpaste, tooth powder or another substance used to clean teeth (topic: Tooth paste)",
    "hairbrush or comb": "a hairbrush or comb of any material (topic: Hair brush/comb)",
    "light fixture": "any source of light used in the home: electric lamp, bulb or fixture, kerosene or oil lamp, candle, torch or flashlight, solar lamp, or a fire used for light (topics: Light sources, Light source in livingroom, Light source in kitchen)",
    "plate of food": "a plate, bowl or pot holding a served meal (topic: Plate of food)",
    "light switch": "a switch used to turn lights or power on and off (topic: Switch on/off)",
    "medicine": "medicine or medical supplies, including traditional remedies (topic: Medication)",
    "toy": "a child's toy or plaything, including homemade toys (topic: Toys)",
    "cleaning equipment": "tools used to clean the home, such as a broom, mop, brush, bucket or cloth (topic: Cleaning equipment)",
    "bicycle": "a bicycle (topic: Bike)",
    "car": "a car or other passenger motor vehicle (topic: Car)",
    "boat": "a boat (topic: Boat)",
}
FLAGS = ("ok", "mismatch", "ambiguous", "multi_topic", "unreadable")
MAX_SIDE = 768
PROMPT = """You are auditing labels in a dataset of household photos. The photo was assigned the candidate label(s) below.
Candidate label(s): {cand}
Original topic tags: {topics}

Choose exactly one flag:
ok: the candidate label reasonably describes the main visible object. A minor object in the background can still be ok.
mismatch: the main object is clearly visible and the candidate label is wrong.
ambiguous: the image or the class definition makes the label uncertain.
multi_topic: several main objects belonging to different candidate labels make a single label ambiguous.
unreadable: the image is missing, broken, or cannot be judged.

Answer with only the flag."""
PROMPT_DEF = """You are auditing labels in a dataset of household photos. The photo was assigned the candidate class(es) below; each class is defined by the dataset topic it covers, and low-cost, traditional or improvised versions belong to the class.
Candidate class(es):
{cand}
Original topic tags: {topics}

Choose exactly one flag:
ok: the main visible object fits the definition of a candidate class. A minor object in the background can still be ok.
mismatch: the main object is clearly visible and does not fit any candidate definition.
ambiguous: the image makes it uncertain whether the object fits the definition.
multi_topic: several main objects belonging to different candidate classes make a single label ambiguous.
unreadable: the image is missing, broken, or cannot be judged.

Answer with only the flag."""
OUT = Path("/kaggle/working")
os.environ.setdefault("HF_HOME", "/tmp/hf")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def parse(answer):
    text = answer.lower().replace("multi-topic", "multi_topic").replace("multi topic", "multi_topic")
    hits = [(m.start(), f) for f in FLAGS for m in re.finditer(rf"\b{f}\b", text)]
    return (min(hits)[1], "") if hits else ("ambiguous", f"unparsed: {answer.strip()[:80]}")


def prompt_text(mode, cand, topics):
    if mode == "label":
        return PROMPT.format(cand=cand, topics=topics)
    lines = "\n".join(f"- {c}: {DEFINITIONS[c]}" for c in cand.split(" | "))
    return PROMPT_DEF.format(cand=lines, topics=topics)


def build_queue():
    """Return (queue rows [(id, topics, candidates)], {id: image bytes}) from the HF mirror."""
    import pyarrow.parquet as pq
    from huggingface_hub import HfApi, hf_hub_download
    files = HfApi().list_repo_files(HF_REPO, repo_type="dataset", revision=HF_REVISION)
    places = {h for v in GROUP_HOUSEHOLDS.values() for h in v}
    queue, images = {}, {}
    for topic in TOPIC_SPLITS:
        shards = sorted(f for f in files if f.startswith("data/") and f.endswith(".parquet")
                        and f.split("/")[-1].startswith(topic + "-0"))
        for shard in shards:
            local = hf_hub_download(HF_REPO, shard, repo_type="dataset", revision=HF_REVISION,
                                    local_dir=os.environ.get("DS_TMP", "/tmp/ds"))
            pf = pq.ParquetFile(local)
            for g in range(pf.num_row_groups):
                meta = pf.read_row_group(g, columns=["id", "type", "topics", "place"]).to_pylist()
                keep = [i for i, r in enumerate(meta) if r["place"] in places
                        and r["type"] == "image" and r["id"] not in queue]
                if not keep:
                    continue
                col = pf.read_row_group(g, columns=["image"]).column("image")
                for i in keep:
                    r = meta[i]
                    topic_list = list(dict.fromkeys(t.strip() for t in r["topics"].split(",")
                                                    if t.strip()))
                    labels = list(dict.fromkeys(TOPIC_EN[t] for t in topic_list if t in TOPIC_EN))
                    if labels:
                        queue[r["id"]] = (r["id"], " | ".join(topic_list), " | ".join(labels))
                        images[r["id"]] = col[i].as_py()["bytes"]
            os.remove(local)
        log(topic, len(queue), "images")
    return [queue[k] for k in sorted(queue)], images


def main():
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers==4.57.1",
                    "accelerate"], check=True)
    import torch
    import transformers

    queue, images = build_queue()
    ids_sha = hashlib.sha256("\n".join(q[0] for q in queue).encode()).hexdigest()
    log("queue", len(queue), "matches draft2:", ids_sha == IDS_SHA256, "gpus", torch.cuda.device_count())
    missing = [q[0] for q in queue if q[0] not in images]

    raw = open(OUT / "raw.jsonl", "w")
    timing = {}
    for name, repo, mode in [r for r in REVIEWERS if r[0] in RUN]:
        try:
            timing[name] = review(name, repo, mode, queue, images, raw)
        except Exception as e:  # keep the other reviewer's output if one model fails
            log(name, "FAILED", repr(e)[:300])
            timing[name] = f"error: {e!r}"[:300]
        gc.collect()
        torch.cuda.empty_cache()
        subprocess.run(["rm", "-rf", "/tmp/hf/hub"], check=False)
    raw.close()
    (OUT / "run.json").write_text(json.dumps(dict(
        reviewers={r[0]: r[1:] for r in REVIEWERS if r[0] in RUN}, images_source=f"{HF_REPO}@{HF_REVISION}", queue=len(queue),
        ids_sha256=ids_sha, matches_draft2=ids_sha == IDS_SHA256, missing_images=missing,
        max_side=MAX_SIDE, prompt=PROMPT, prompt_definition=PROMPT_DEF, definitions=DEFINITIONS, decoding="greedy, max_new_tokens=8",
        torch=torch.__version__, transformers=transformers.__version__, seconds=timing,
        gpus=[torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]), indent=2) + "\n")
    log("done")


def review(name, repo, mode, queue, images, raw):
    import torch
    from PIL import Image
    from transformers import AutoModelForImageTextToText, AutoProcessor
    t0 = time.time()
    processor = AutoProcessor.from_pretrained(repo)
    model = AutoModelForImageTextToText.from_pretrained(
        repo, dtype=torch.float16, device_map="auto",
        max_memory={i: "13GiB" for i in range(torch.cuda.device_count())}).eval()
    rows = []
    for k, (image_id, topics, cand) in enumerate(queue):
        if image_id not in images:
            rows.append(dict(id=image_id, flag="unreadable", note="no image bytes in HF mirror"))
            continue
        try:
            with Image.open(BytesIO(images[image_id])) as im:
                img = im.convert("RGB")
            img.thumbnail((MAX_SIDE, MAX_SIDE))
        except Exception as e:  # corrupt bytes count as unreadable
            rows.append(dict(id=image_id, flag="unreadable", note=f"decode error: {e}"[:80]))
            continue
        messages = [{"role": "user", "content": [
            {"type": "image", "image": img},
            {"type": "text", "text": prompt_text(mode, cand, topics)}]}]
        inputs = processor.apply_chat_template(
            messages, add_generation_prompt=True, tokenize=True, return_dict=True,
            return_tensors="pt").to(model.device)
        if "pixel_values" in inputs:
            inputs["pixel_values"] = inputs["pixel_values"].to(torch.float16)
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=8, do_sample=False)
        answer = processor.batch_decode(out[:, inputs["input_ids"].shape[1]:],
                                        skip_special_tokens=True)[0]
        flag, note = parse(answer)
        rows.append(dict(id=image_id, flag=flag, note=note))
        raw.write(json.dumps(dict(reviewer=name, id=image_id, answer=answer)) + "\n")
        if k % 100 == 0 or k < 5:
            log(name, k, flag, repr(answer[:30]))
    with open(OUT / f"review_{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "flag", "note"])
        w.writeheader()
        w.writerows(rows)
    log(name, "done", round(time.time() - t0, 1), "s",
        {fl: sum(r["flag"] == fl for r in rows) for fl in FLAGS})
    del model
    return round(time.time() - t0, 1)


if __name__ == "__main__":
    main()
