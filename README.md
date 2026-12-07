# WE AI – Genesis v0.3
Responsibility is Power. One Humanity. Shared Responsibility.

Python 3.10+; keine zusätzlichen Python-Pakete nötig.

## Start
- `python automation.py` – einmalige lokale Prüfung und Bericht in status.json.
- `python automation.py --repeat --interval 3600` – stündliche Prüfung, Ctrl+C beendet sie. Kein Autostart.
- `python -m unittest -v` – lokale Tests.
- `npm ci && npx playwright install chromium && npm run test:ui` – mobile Browser-Regressionstests.
- Optional: Ollama installieren, `ollama pull qwen2.5:1.5b`, `python app.py`, http://127.0.0.1:8766 öffnen.

## GitHub
Der Workflow `.github/workflows/tests.yml` führt Python- und Browser-Tests bei Pushes und Pull Requests aus. Bei Upload in einen Unterordner müssen Workflow und Arbeitsverzeichnis angepasst werden. Bestehende Vision nicht überschreiben. Actions müssen aktiviert sein. Der Workflow testet, veröffentlicht aber nichts.

## Grenzen
Lokale feste Rechenaufgabe, kein verteiltes Netzwerk. Statusbericht wird überschrieben, keine Chatdaten darin. Vorschläge sind regelbasiert, keine autonome KI-Entwicklung. Kein automatischer Code-Download, keine Selbstverbreitung, kein öffentlicher Serverbetrieb. Chat aus v0.2 übernommen; Inferenz nicht geprüft. Keine umfassende Sicherheitsprüfung. Lizenzentscheidung offen. Nur eine Scheduler-Instanz gleichzeitig starten.
