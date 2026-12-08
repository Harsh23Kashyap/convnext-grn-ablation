# Third-party notices

- Unslop by Damir Sokolovsky (https://heydamir.design/unslop), CC BY 4.0, commit 620163e. Its signs list was used to review the site design; no text or code from it is copied into the site.
- Vite and TypeScript (MIT) are build tools for the site; they are installed from npm and not redistributed in website/dist.
- timm (huggingface/pytorch-image-models), Apache-2.0, installed as a dependency from environment/uv.lock; not copied into this package.
- PyTorch, NumPy, SciPy, Pillow, safetensors, huggingface_hub and pytest are installed from environment/uv.lock under their own licenses and not redistributed.
- Model weights from the timm Hugging Face repositories listed in DATA_AND_LICENSES.md are downloaded at run time and not redistributed; three of the four are CC-BY-NC-4.0.
- Imagenette (fast.ai) images are not redistributed.
