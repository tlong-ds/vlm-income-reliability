import numpy as np
import PIL
import torch
import transformers
from PIL import Image
from transformers import AutoModel, AutoProcessor


class Encoder:
    def __init__(self, config, device):
        self.device = device
        self.model_id = config["model_id"]
        self.model = AutoModel.from_pretrained(config["model_id"], revision=config["revision"],
                                               trust_remote_code=False).to(device).eval()
        self.processor = AutoProcessor.from_pretrained(config["model_id"],
                                                       revision=config["revision"], use_fast=False)
        self.family = self.model.config.model_type
        if self.family not in ("clip", "siglip", "siglip2"):
            raise ValueError(f"Unsupported encoder: {self.family}")
        self.revision = getattr(self.model.config, "_commit_hash", None)
        # Learned scalars: logits = logit_scale * cosine (+ logit_bias for SigLIP families).
        self.logit_scale = float(self.model.logit_scale.detach().exp().item())
        bias = getattr(self.model, "logit_bias", None)
        self.logit_bias = None if bias is None else float(bias.detach().item())
        self.text_max_length = self.model.config.text_config.max_position_embeddings

    def meta(self):
        return {
            "family": self.family,
            "logit_scale": self.logit_scale,
            "logit_bias": self.logit_bias,
            "text_max_length": self.text_max_length,
            "image_processor": self.processor.image_processor.to_dict(),
        }

    def namespace(self, kind):
        """Everything that can change a cached embedding of this kind ("image" or "text")."""
        common = {"kind": kind, "model_id": self.model_id, "revision": self.revision,
                  "family": self.family, "device_type": torch.device(self.device).type,
                  "dtype": "float32", "l2_normalized": True, "torch": torch.__version__,
                  "transformers": transformers.__version__}
        if kind == "image":
            return common | {"pillow": PIL.__version__, "loader": "PIL convert RGB",
                             "image_processor": self.processor.image_processor.to_dict()}
        tokenizer = self.processor.tokenizer
        return common | {"tokenizer": type(tokenizer).__name__, "padding": "max_length",
                         "max_length": self.text_max_length}

    def _image_inputs(self, paths):
        batch = []
        for path in paths:
            with Image.open(path) as image:
                batch.append(image.convert("RGB"))
        return self.processor(images=batch, return_tensors="pt").to(self.device)

    def _text_inputs(self, texts):
        return self.processor.tokenizer(texts, return_tensors="pt", padding="max_length",
                                        max_length=self.text_max_length,
                                        truncation=False).to(self.device)

    @torch.inference_mode()
    def forward_logits(self, paths, texts):
        """Logits from the model's own forward pass, used to audit the exported scalars."""
        outputs = self.model(**self._image_inputs(paths), **self._text_inputs(texts))
        return outputs.logits_per_image.float().cpu().numpy()

    @torch.inference_mode()
    def images(self, paths, batch_size):
        result = []
        for start in range(0, len(paths), batch_size):
            inputs = self._image_inputs(paths[start:start + batch_size])
            features = self.model.get_image_features(**inputs)
            result.append(torch.nn.functional.normalize(features.float(), dim=-1).cpu().numpy())
            print(f"Images: {min(start + batch_size, len(paths))}/{len(paths)}", flush=True)
        return np.concatenate(result)

    def token_lengths(self, texts):
        lengths = []
        for text in texts:
            n = len(self.processor.tokenizer(text, truncation=False)["input_ids"])
            if n > self.text_max_length:
                raise ValueError(f"Prompt too long ({n}>{self.text_max_length}): {text}")
            lengths.append(n)
        return lengths

    @torch.inference_mode()
    def texts(self, texts, batch_size):
        result = []
        for start in range(0, len(texts), batch_size):
            inputs = self._text_inputs(texts[start:start + batch_size])
            features = self.model.get_text_features(**inputs)
            result.append(torch.nn.functional.normalize(features.float(), dim=-1).cpu().numpy())
        return np.concatenate(result)

