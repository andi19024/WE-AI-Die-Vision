# Installation and publishing

## Local prototypes

Open `index.html` in a browser for the static demonstration. Proposals and
test votes stay in that browser's localStorage when available; this is not a
multi-user system or an election. See the [README](README.md) for the separate
Python scheduler and optional local Ollama chat.

## GitHub Pages

After human review and merging the Pages workflow into `main`, a repository
administrator must enable GitHub Actions and select **Settings > Pages >
Build and deployment > Source > GitHub Actions**. The workflow deploys on a
push to `main` and can also be started manually on `main` from Actions. If the
first push occurred before configuration, run it manually afterwards.

Only `index.html` is staged for publication. The Python server, chat page,
reports and repository files are not included. GitHub hosts the public demo;
the demo itself sends no proposals or votes to the server. Review the published
URL and repository Pages settings after deployment. The workflow does not
itself enable Pages or change repository settings.
