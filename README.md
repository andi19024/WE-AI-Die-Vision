# WE AI – Genesis v0.2
Responsibility is Power. One Humanity. Shared Responsibility.

## Start
1. Python 3.10+ installieren.
2. Ollama von https://ollama.com/ installieren und lokal starten.
3. Im Terminal `ollama pull qwen2.5:1.5b` ausführen (Modell-Download benötigt Internet).
4. `python app.py` (unter Umständen `python3 app.py`) ausführen.
5. http://127.0.0.1:8766 im Browser öffnen.
6. Beenden mit Strg+C im Terminal.

Die Anwendung sendet einzelne Nachrichten an die lokale Ollama-API. Kein Chatgedächtnis, keine automatische Vernetzung, keine Telemetrie im Anwendungscode. Ollama und Modell separat prüfen; nur lokale Modelle verwenden. Modellname ist ein austauschbarer Vorschlag. KI-Antworten können falsch sein. Nicht öffentlich hosten. Keine Sicherheitsprüfung für Produktivbetrieb. Keine Lizenzentscheidung für diesen Code getroffen.

## Roadmap
- Freiwillige, authentifizierte Rechnerverbindungen und Ressourcenlimits.
- Verifizierbare Rechenaufgaben und echte Netzwerkstatistik.
- Sprachkommunikation, vollständige Übersetzung, Sicherheitsprüfung.
