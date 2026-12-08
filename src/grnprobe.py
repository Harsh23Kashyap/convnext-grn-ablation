"""Channel cosine distance probe for ConvNeXt V1, ConvNeXt V2 and ViT MAE checkpoints (timm)."""
import os

import numpy as np
import torch
import timm
from PIL import Image
from safetensors.torch import load_file
from huggingface_hub import hf_hub_download

ROOT = "../.."
HF_CACHE = os.path.join(ROOT, "cache/models/hf")
VAL_DIR = os.path.join(ROOT, "cache/datasets/imagenette2-320/imagenette2-320/val")

MODELS = {
    "v2_fcmae": ("convnextv2_atto.fcmae", "timm/convnextv2_atto.fcmae",
                 "1a67688b61fa12922bc86dab210c40f33129bd39",
                 "84bae1f440cbfb960612e822d170c7c380142ab6751fd575402b4d4986e86654"),
    "v2_ft": ("convnextv2_atto.fcmae_ft_in1k", "timm/convnextv2_atto.fcmae_ft_in1k",
              "2de59190576d00653aabde4bcd4af7525a93ad1b",
              "6389c2f5a427b01a922e66e6d352c707424cccb62390c6936bc612e3d10b7ebb"),
    "v1_sup": ("convnext_atto.d2_in1k", "timm/convnext_atto.d2_in1k",
               "435c0a8d02d5b872e90c8cde36887465982cb399",
               "0f70bc49f1896c8c15af857d2d1d418abfaf097a62b4e29a35e6e65b752f5953"),
    "vit_mae": ("vit_base_patch16_224.mae", "timm/vit_base_patch16_224.mae",
                "a64dffd137c0cc3b09d9a1f55fa70fbddd3bf53a",
                "78f46071f3e02ef39b9686a54c69b2f36c9d7f2c57f3ea5ca9ffc2d62ce4c3ba"),
}


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_model(key):
    arch, repo, rev, digest = MODELS[key]
    path = hf_hub_download(repo, "model.safetensors", revision=rev, cache_dir=HF_CACHE)
    if sha256(path) != digest:
        raise RuntimeError(f"sha256 mismatch for {repo}@{rev}")
    model = timm.create_model(arch, pretrained=False)
    missing, unexpected = model.load_state_dict(load_file(path), strict=False)
    allowed_missing = {k for k in missing if k.startswith("head.fc.")} if key == "v2_fcmae" else set()
    if set(missing) - allowed_missing or unexpected:
        raise RuntimeError(f"state dict mismatch for {arch}: missing {missing}, unexpected {unexpected}")
    model.eval()
    return model


def class_dirs():
    return sorted(d for d in os.listdir(VAL_DIR) if d.startswith("n"))


def image_slice(start, count):
    """Images start..start+count-1 of each class, by sorted file name."""
    out = []
    for wnid in class_dirs():
        files = sorted(f for f in os.listdir(os.path.join(VAL_DIR, wnid)) if f.lower().endswith(".jpeg"))
        out += [(wnid, os.path.join(VAL_DIR, wnid, f)) for f in files[start:start + count]]
    return out


def transform_for(model):
    cfg = timm.data.resolve_data_config({}, model=model)
    return timm.data.create_transform(**cfg)


def channel_cosine_distance(x):
    """x: (positions, channels). Mean over all C*C channel pairs of (1 - cos) / 2."""
    x = x.double()
    xn = torch.nn.functional.normalize(x, dim=0, eps=1e-12)
    sim = xn.T @ xn
    return float(((1.0 - sim) / 2.0).mean())


def mlp_modules(model):
    if hasattr(model, "stages"):
        return [blk.mlp for stage in model.stages for blk in stage.blocks]
    return [blk.mlp for blk in model.blocks]


def _positions(t, prefix_tokens):
    """Batch of one to (positions, channels); ViT prefix (class) tokens are dropped."""
    t = t[0]
    if prefix_tokens is not None:
        return t[prefix_tokens:]
    return t.reshape(-1, t.shape[-1])


def set_grn(model, enabled, saved=None):
    """Zero GRN weight and bias (GRN becomes identity) or restore saved values."""
    mlps = mlp_modules(model)
    if not enabled:
        saved = [(m.grn.weight.detach().clone(), m.grn.bias.detach().clone()) for m in mlps]
        with torch.no_grad():
            for m in mlps:
                m.grn.weight.zero_()
                m.grn.bias.zero_()
        return saved
    with torch.no_grad():
        for m, (w, b) in zip(mlps, saved):
            m.grn.weight.copy_(w)
            m.grn.bias.copy_(b)
    return None


@torch.no_grad()
def probe_image(model, img_tensor, where="post_gelu"):
    """Per-block cosine distance for one image and the logits.

    where = "post_gelu": output of the MLP activation (paper's Figure 4 position).
    where = "fc2_input": input of the second MLP linear (after GRN when present).
    """
    prefix = None if hasattr(model, "stages") else model.num_prefix_tokens
    values, hooks = [], []
    for m in mlp_modules(model):
        if where == "post_gelu":
            hooks.append(m.act.register_forward_hook(
                lambda mod, inp, out: values.append(channel_cosine_distance(_positions(out, prefix)))))
        else:
            hooks.append(m.fc2.register_forward_pre_hook(
                lambda mod, inp: values.append(channel_cosine_distance(_positions(inp[0], prefix)))))
    try:
        logits = model(img_tensor.unsqueeze(0))
    finally:
        for h in hooks:
            h.remove()
    return np.array(values), logits[0]


def load_image(path, tfm):
    with Image.open(path) as im:
        return tfm(im.convert("RGB"))


def imagenet_index(wnid):
    info = timm.data.ImageNetInfo()
    return info.label_names().index(wnid)
