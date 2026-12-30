# Mit Claude Code vom statischen Modell zur viersekündigen Standanimation

[English](README.md) · [简体中文](README.zh.md) · [繁體中文](README.zh-Hant.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Deutsch** · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Polski](README.pl.md) · [Bahasa Indonesia](README.id.md) · [ไทย](README.th.md)

Claude Code kann Rigging und Schnitt koordinieren. Im Beispiel lieferte Tripo Studio MCP über Codex das Rig und die Ruheanimation des Kuriers. Python erstellt die kürzere Schleife. Blender prüft beide Füße.

| [GLB · 15.33 s](examples/motion.glb) | [GLB · 4 s](examples/quiet.glb) |
| :---: | :---: |
| ![Original idle excerpt](docs/preview.gif) | ![Local four-second cycle](docs/quiet.gif) |
| [MP4 · 0–15.33 s](docs/motion.mp4) | [MP4 · 0–4 s](docs/quiet.mp4) |

[GLB · static](examples/static.glb) · [Python](scripts/quiet_loop.py)

## Beispiel lokal ausführen

Führe die Befehle im Projektordner getrennt mit Blender 5.2.2 aus. Der erste prüft die Beispieldatei. Der zweite simuliert einen Fehler im Speicher und soll fehlschlagen.

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file examples/quiet.glb
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file examples/quiet.glb --control
```

## Was du prüfen solltest

Die Figur verlagert im Original ihr Gewicht. Die größte horizontale Bewegung am Boden beträgt 9,36 % der Körperhöhe, in der lokalen Vier-Sekunden-Schleife 0,082 %. Auch gewollte Schritte können den Test auslösen.

![Motion measurements](docs/motion.svg)

[JSON · 15.33 s](docs/sample.json) · [JSON · 4 s](docs/quiet.json) · [JSON · +5%](docs/quiet-control.json)

[Messwerte](docs/results.md) · [Ablauf und Fehlerbehebung](docs/workflow.md) · [Anleitung für den Agenten](SKILL.md)

## Eigenes Modell erstellen

Nach der Einrichtung läuft das Beispiel offline. Für ein eigenes Modell kannst du Tripo Studio MCP in einem kompatiblen Agenten nutzen. Kopiere die folgende Anfrage nur, wenn die Verbindung noch fehlt.

```text
Install Tripo Studio MCP for me. Install the Skill from https://github.com/Tripo-Developer/Tripo-Studio-MCP and connect to https://msapi.tripo3d.ai/mcp using OAuth. Open the browser for sign-in, then verify the tools are available.
```

Melde dich im Browser an und prüfe die Werkzeuge. Bestätige Eingaben und geschätzte Credits vor dem Start eines Cloud-Auftrags. Teile keine Zugangsdaten im Chat.

[Tripo Studio MCP · Einrichtung](https://studio.tripo3d.ai/mcp?utm_source=github&utm_medium=referral&utm_campaign=geo_2027w01&utm_content=m40_b_readme_v1) · [KI-generiertes Beispiel](NOTICE.md) · [JSON](docs/run.json)
