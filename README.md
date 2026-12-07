# WE AI – Responsibility is Power

One Humanity. Shared Responsibility. [Vision](VISION.md) and
[principles](PRINCIPLES.md) describe the commitment to freedom, privacy,
voluntary participation and human self-determination.

This repository contains experimental, independent local prototypes:

- `index.html`: a static democracy demonstration; proposals and test votes
  remain in the browser when localStorage is available. It is not a shared
  voting system and does not provide AI.
- `app.py`: a loopback-only chat interface for an already installed Ollama
  model. It is not part of the static Pages demo.
- `automation.py`: an explicitly started local health check and fixed
  computation. It does not start remote workers or modify code.

## Run and test locally

Python 3.10+ is required; no additional Python packages are needed.

```sh
python -m unittest -v
python automation.py
python automation.py --repeat --interval 3600  # stop with Ctrl+C
```

The scheduler overwrites `status.json`; run only one instance. For optional
chat, install Ollama separately, obtain a model such as `qwen2.5:1.5b` after
checking its license, run `python app.py`, and open
http://127.0.0.1:8766. Prompts are sent to the local Ollama service; AI output
may be inaccurate. See [installation and Pages](INSTALL.md) and
[security limitations](SECURITY.md).

## Development status

The [roadmap](ROADMAP.md) is aspirational. No distributed compute network,
consensus, sandboxed worker, shared voting, or privacy guarantee for untrusted
computations is implemented. The [WE Compute architecture proposal](DISTRIBUTED-COMPUTING.md)
documents requirements for a future voluntary, isolated pilot and is not
implemented. The proposed Apache-2.0 text is in
`LICENSE.proposed`; maintainers and rights holders must approve licensing
before it can be adopted. Model and data licenses require separate review.
Do not treat this proposal as a grant of rights.
