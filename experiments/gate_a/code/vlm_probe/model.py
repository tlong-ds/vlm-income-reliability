import numpy as np
import torch
from PIL import Image
from transformers import AutoModel, AutoProcessor


class Encoder:
    def __init__(self, config, device):
        self.device = device
        self.model = AutoModel.from_pretrained(config["model_id"], revision=config["revision"],
                                               trust_remote_code=False).to(device).eval()
        self.processor = AutoProcessor.from_pretrained(config["model_id"],
                                                       revision=config["revision"], use_fast=False)
        self.family = self.model.config.model_type
        if self.family not in ("clip", "siglip", "siglip2"):
            raise ValueError(f"Unsupported encoder: {self.family}")
        self.revision = getattr(self.model.config, "_commit_hash", None)

    @torch.inference_mode()
    def images(self, paths, batch_size):
        result = []
        for start in range(0, len(paths), batch_size):
            batch = []
            for path in paths[start:start + batch_size]:
                with Image.open(path) as image:
                    batch.append(image.convert("RGB"))
            inputs = self.processor(images=batch, return_tensors="pt").to(self.device)
            features = self.model.get_image_features(**inputs)
            result.append(torch.nn.functional.normalize(features.float(), dim=-1).cpu().numpy())
            print(f"Images: {min(start + batch_size, len(paths))}/{len(paths)}", flush=True)
        return np.concatenate(result)

    @torch.inference_mode()
    def texts(self, texts, batch_size):
        result, lengths = [], []
        tokenizer = self.processor.tokenizer
        max_length = self.model.config.text_config.max_position_embeddings
        for text in texts:
            n = len(tokenizer(text, truncation=False)["input_ids"])
            if n > max_length:
                raise ValueError(f"Prompt too long ({n}>{max_length}): {text}")
            lengths.append(n)
        for start in range(0, len(texts), batch_size):
            inputs = tokenizer(texts[start:start + batch_size], return_tensors="pt",
                               padding="max_length", max_length=max_length,
                               truncation=False).to(self.device)
            features = self.model.get_text_features(**inputs)
            result.append(torch.nn.functional.normalize(features.float(), dim=-1).cpu().numpy())
        return np.concatenate(result), lengths
