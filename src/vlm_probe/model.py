"""Frozen CLIP / SigLIP 2 encoder. All embeddings are float32 and L2-normalized."""
import numpy as np
import torch
from PIL import Image
from torch.nn.functional import normalize
from transformers import AutoModel, AutoProcessor


class Encoder:
    def __init__(self, model_id, revision, device):
        self.model = AutoModel.from_pretrained(model_id, revision=revision).to(device).eval()
        self.processor = AutoProcessor.from_pretrained(model_id, revision=revision,
                                                       use_fast=False)
        self.device = device
        self.family = self.model.config.model_type
        if self.family not in ("clip", "siglip", "siglip2"):
            raise ValueError(f"Unsupported model type: {self.family}")
        # logits = logit_scale * cosine (+ logit_bias, SigLIP only)
        self.logit_scale = self.model.logit_scale.exp().item()
        bias = getattr(self.model, "logit_bias", None)
        self.logit_bias = None if bias is None else bias.item()
        self.resolved_revision = self.model.config._commit_hash
        self.image_processor = self.processor.image_processor.to_dict()
        self.max_length = self.model.config.text_config.max_position_embeddings

    def _image_inputs(self, paths):
        images = []
        for path in paths:
            with Image.open(path) as image:
                images.append(image.convert("RGB"))
        return self.processor(images=images, return_tensors="pt").to(self.device)

    def _text_inputs(self, texts):
        tokenizer = self.processor.tokenizer
        too_long = [t for t, ids in zip(texts, tokenizer(texts)["input_ids"])
                    if len(ids) > self.max_length]
        if too_long:  # never truncate silently
            raise ValueError(f"Prompts longer than {self.max_length} tokens: {too_long[:3]}")
        # SigLIP is trained with max_length padding; CLIP is unaffected by it.
        return tokenizer(texts, padding="max_length", max_length=self.max_length,
                         return_tensors="pt").to(self.device)

    @torch.inference_mode()
    def encode_images(self, paths, batch_size=16):
        out = []
        for i in range(0, len(paths), batch_size):
            features = self.model.get_image_features(**self._image_inputs(paths[i:i + batch_size]))
            out.append(normalize(features.float(), dim=-1).cpu().numpy())
            print(f"Images {min(i + batch_size, len(paths))}/{len(paths)}", flush=True)
        return np.concatenate(out)

    @torch.inference_mode()
    def encode_texts(self, texts, batch_size=64):
        out = []
        for i in range(0, len(texts), batch_size):
            features = self.model.get_text_features(**self._text_inputs(texts[i:i + batch_size]))
            out.append(normalize(features.float(), dim=-1).cpu().numpy())
        return np.concatenate(out)

    @torch.inference_mode()
    def logits(self, paths, texts):
        """The model's own forward-pass logits (images x texts), used to audit exported scalars."""
        outputs = self.model(**self._image_inputs(paths), **self._text_inputs(texts))
        return outputs.logits_per_image.float().cpu().numpy()
