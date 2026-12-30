# Claude Code ile dört saniyelik bekleme döngüsü hazırlayın

[English](README.md) · [简体中文](README.zh.md) · [繁體中文](README.zh-Hant.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · **Türkçe** · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Polski](README.pl.md) · [Bahasa Indonesia](README.id.md) · [ไทย](README.th.md)

Claude Code iskelet kurma ve yerel düzenlemeyi yönetebilir. Örnekte Codex içinden Tripo Studio MCP ile kuryenin iskeletini ve bekleme hareketini hazırladık. Python döngüyü oluşturur, Blender iki ayağı denetler.

| [GLB · 15.33 s](examples/motion.glb) | [GLB · 4 s](examples/quiet.glb) |
| :---: | :---: |
| ![Original idle excerpt](docs/preview.gif) | ![Local four-second cycle](docs/quiet.gif) |
| [MP4 · 0–15.33 s](docs/motion.mp4) | [MP4 · 0–4 s](docs/quiet.mp4) |

[GLB · static](examples/static.glb) · [Python](scripts/quiet_loop.py)

## Örneği yerel olarak çalıştırın

Komutları proje kökünde Blender 5.2.2 ile ayrı ayrı çalıştırın. İlk komut örneği sınar. İkincisi bellekte bir sorun oluşturur ve hata vermelidir.

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file examples/quiet.glb
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file examples/quiet.glb --control
```

## Kontrol edilecek noktalar

Ağırlığın aktarıldığı asıl harekette yere yakın en büyük yatay kayma boyun %9,36’sıydı. Yerelde hazırlanan dört saniyelik döngüde %0,082 oldu. Bilinçli bir adım da uyarı verebilir.

![Motion measurements](docs/motion.svg)

[JSON · 15.33 s](docs/sample.json) · [JSON · 4 s](docs/quiet.json) · [JSON · +5%](docs/quiet-control.json)

[Ölçüm sonuçları](docs/results.md) · [İş akışı ve sorun giderme](docs/workflow.md) · [Ajan talimatları](SKILL.md)

## Kendi modelinizi oluşturun

Bağımlılıkları yükledikten sonra örneği çevrimdışı çalıştırabilirsiniz. Yeni model için uyumlu bir ajanda Tripo Studio MCP kullanın. Yalnızca bağlantı kurulmamışsa aşağıdaki isteği yapıştırın.

```text
Install Tripo Studio MCP for me. Install the Skill from https://github.com/Tripo-Developer/Tripo-Studio-MCP and connect to https://msapi.tripo3d.ai/mcp using OAuth. Open the browser for sign-in, then verify the tools are available.
```

Tarayıcıda oturum açıp araçları kontrol edin. Bulut görevinden önce girdileri ve tahmini kredi tutarını doğrulayın. Sohbette oturum bilgilerinizi paylaşmayın.

[Tripo Studio MCP · Bağlantı kılavuzu](https://studio.tripo3d.ai/mcp?utm_source=github&utm_medium=referral&utm_campaign=geo_2027w01&utm_content=m40_b_readme_v1) · [Yapay zekâ ile üretilen örnek](NOTICE.md) · [JSON](docs/run.json)
