# Feasibility

Checked 2026-12-05.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 from uv.
- Pinned in environment/pyproject.toml, resolved in environment/uv.lock: torch 2.5.1, timm 1.0.12, safetensors 0.4.5, huggingface_hub 0.26.5, numpy 2.1.3, pillow 11.0.0, scipy 1.14.1, pytest 8.3.4.
- Install command used: `uv lock --python 3.12` then `uv sync --python 3.12 --frozen` in environment/.

## Pinned inputs

| Input | Revision | sha256 | Bytes |
|---|---|---|---|
| timm/convnextv2_atto.fcmae model.safetensors | 1a67688b61fa12922bc86dab210c40f33129bd39 | 84bae1f440cbfb960612e822d170c7c380142ab6751fd575402b4d4986e86654 | 13,562,920 |
| timm/convnextv2_atto.fcmae_ft_in1k model.safetensors | 2de59190576d00653aabde4bcd4af7525a93ad1b | 6389c2f5a427b01a922e66e6d352c707424cccb62390c6936bc612e3d10b7ebb | 14,847,232 |
| timm/convnext_atto.d2_in1k model.safetensors | 435c0a8d02d5b872e90c8cde36887465982cb399 | 0f70bc49f1896c8c15af857d2d1d418abfaf097a62b4e29a35e6e65b752f5953 | 14,794,436 |
| timm/vit_base_patch16_224.mae model.safetensors | a64dffd137c0cc3b09d9a1f55fa70fbddd3bf53a | 78f46071f3e02ef39b9686a54c69b2f36c9d7f2c57f3ea5ca9ffc2d62ce4c3ba | 343,208,550 |
| imagenette2-320.tgz | fast.ai S3, no version tag | 569b4497c98db6dd29f335d1f109cf315fe127053cedf69010d047f0188e158c | 341,663,724 |

The Imagenette 320 px archive was already in the shared cache, so it is used instead of the 160 px archive named in SOURCES.md; images are resized to 224 px by each checkpoint's timm data config either way.

## Preflight

- All four weight files loaded into timm 1.0.12 architectures with no missing or unexpected keys, except the FCMAE checkpoint, which has no classifier (`head.fc.*` missing, allowed in `load_model`).
- Unit tests: see the Runs entry in CONTINUATION.md.
- Cost: inference only on CPU. The sealed run is 50 images through a 3.7M parameter model twice.
- Incident: a first virtual environment placed in the shared cache was removed between two runs (not by this package); the environment now lives in environment/.venv.
