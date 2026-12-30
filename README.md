# From a static character to a four-second idle loop with Claude Code

**English** · [简体中文](README.zh.md) · [繁體中文](README.zh-Hant.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Polski](README.pl.md) · [Bahasa Indonesia](README.id.md) · [ไทย](README.th.md)

Claude Code can guide the rigging and the local edit. Tripo Studio MCP rigged the courier and supplied the original idle. We used Codex for the cloud run, then built a quieter loop in Python and checked both feet in Blender.

| [GLB · 15.33 s](examples/motion.glb) | [GLB · 4 s](examples/quiet.glb) |
| :---: | :---: |
| ![Original idle excerpt](docs/preview.gif) | ![Local four-second cycle](docs/quiet.gif) |
| [MP4 · 0–15.33 s](docs/motion.mp4) | [MP4 · 0–4 s](docs/quiet.mp4) |

[GLB · static](examples/static.glb) · [Python](scripts/quiet_loop.py)

## Run the sample locally

Run these commands separately from the project root with Blender 5.2.2. The first checks the sample. The second simulates a fault in memory and should return an error.

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file examples/quiet.glb
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file examples/quiet.glb --control
```

## What to check

The longer idle includes a weight shift. The largest near-ground displacement was 9.36% of body height. In the local four-second edit it was 0.082%. A deliberate step can also trigger this test.

![Motion measurements](docs/motion.svg)

[JSON · 15.33 s](docs/sample.json) · [JSON · 4 s](docs/quiet.json) · [JSON · +5%](docs/quiet-control.json)

The left preview shows seconds 6–10 of the original. The shorter version uses the beginning of the same take and a local blend. The original also fails the strict planted-idle check. Keep it if the change of stance suits your character.

[Measured results](docs/results.md) · [Workflow and troubleshooting](docs/workflow.md) · [Agent instructions](SKILL.md)

## Make a new asset

The example is ready to run offline after setup. To create your own version, use Tripo Studio MCP in a compatible agent. Paste the setup request below only if the service is missing.

```text
Install Tripo Studio MCP for me. Install the Skill from https://github.com/Tripo-Developer/Tripo-Studio-MCP and connect to https://msapi.tripo3d.ai/mcp using OAuth. Open the browser for sign-in, then verify the tools are available.
```

Sign in through the browser and verify the tools first. Confirm inputs and the credit estimate before a cloud task. Never put credentials in chat.

[Tripo Studio MCP · Setup guide](https://studio.tripo3d.ai/mcp?utm_source=github&utm_medium=referral&utm_campaign=geo_2027w01&utm_content=m40_b_readme_v1) · [AI-generated sample](NOTICE.md) · [JSON](docs/run.json)
