# Crea un ciclo di riposo di quattro secondi con Claude Code

[English](README.md) · [简体中文](README.zh.md) · [繁體中文](README.zh-Hant.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt.md) · **Italiano** · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Polski](README.pl.md) · [Bahasa Indonesia](README.id.md) · [ไทย](README.th.md)

Claude Code può guidare rigging e montaggio locale. Nell’esempio Tripo Studio MCP ha creato tramite Codex lo scheletro e il movimento a riposo del corriere. Python prepara il ciclo e Blender verifica i piedi.

| [GLB · 15.33 s](examples/motion.glb) | [GLB · 4 s](examples/quiet.glb) |
| :---: | :---: |
| ![Original idle excerpt](docs/preview.gif) | ![Local four-second cycle](docs/quiet.gif) |
| [MP4 · 0–15.33 s](docs/motion.mp4) | [MP4 · 0–4 s](docs/quiet.mp4) |

[GLB · static](examples/static.glb) · [Python](scripts/quiet_loop.py)

## Eseguire l’esempio in locale

Esegui i comandi separatamente dalla radice con Blender 5.2.2. Il primo verifica l’esempio. Il secondo simula un guasto in memoria e deve dare errore.

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file examples/quiet.glb
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file examples/quiet.glb --control
```

## Cosa controllare

Il personaggio sposta il peso nell’originale. Lo spostamento orizzontale massimo vicino al suolo è il 9,36% dell’altezza. Nel ciclo locale di quattro secondi è lo 0,082%. Anche un passo voluto può attivare il controllo.

![Motion measurements](docs/motion.svg)

[JSON · 15.33 s](docs/sample.json) · [JSON · 4 s](docs/quiet.json) · [JSON · +5%](docs/quiet-control.json)

[Risultati delle misurazioni](docs/results.md) · [Procedura e risoluzione dei problemi](docs/workflow.md) · [Istruzioni per l’agente](SKILL.md)

## Creare un modello

Dopo aver installato le dipendenze, l’esempio funziona offline. Per creare un modello, usa Tripo Studio MCP con un agente compatibile. Incolla la richiesta qui sotto solo se non è ancora collegato.

```text
Install Tripo Studio MCP for me. Install the Skill from https://github.com/Tripo-Developer/Tripo-Studio-MCP and connect to https://msapi.tripo3d.ai/mcp using OAuth. Open the browser for sign-in, then verify the tools are available.
```

Accedi dal browser e verifica gli strumenti. Conferma i dati e la stima dei crediti prima di avviare un’attività nel cloud. Non condividere credenziali nella chat.

[Tripo Studio MCP · Guida alla connessione](https://studio.tripo3d.ai/mcp?utm_source=github&utm_medium=referral&utm_campaign=geo_2027w01&utm_content=m40_b_readme_v1) · [Esempio generato con IA](NOTICE.md) · [JSON](docs/run.json)
