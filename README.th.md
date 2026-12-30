# สร้างท่ายืนนิ่งวนซ้ำสี่วินาทีด้วย Claude Code

[English](README.md) · [简体中文](README.zh.md) · [繁體中文](README.zh-Hant.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Polski](README.pl.md) · [Bahasa Indonesia](README.id.md) · **ไทย**

Claude Code ช่วยจัดการการริกและตัดต่อในเครื่องได้ ตัวอย่างนี้ใช้ Tripo Studio MCP ผ่าน Codex เพื่อสร้างโครงกระดูกและท่าพักของพนักงานส่งของ จากนั้นใช้ Python ทำลูปและตรวจเท้าทั้งสองข้างใน Blender

| [GLB · 15.33 s](examples/motion.glb) | [GLB · 4 s](examples/quiet.glb) |
| :---: | :---: |
| ![Original idle excerpt](docs/preview.gif) | ![Local four-second cycle](docs/quiet.gif) |
| [MP4 · 0–15.33 s](docs/motion.mp4) | [MP4 · 0–4 s](docs/quiet.mp4) |

[GLB · static](examples/static.glb) · [Python](scripts/quiet_loop.py)

## รันตัวอย่างบนเครื่อง

ใช้ Blender 5.2.2 รันทีละคำสั่งจากโฟลเดอร์หลัก คำสั่งแรกตรวจไฟล์ตัวอย่าง คำสั่งที่สองจำลองข้อผิดพลาดในหน่วยความจำและควรแจ้งข้อผิดพลาด

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file examples/quiet.glb
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file examples/quiet.glb --control
```

## สิ่งที่ต้องตรวจสอบ

ท่าเดิมมีการถ่ายน้ำหนัก เท้าที่อยู่ใกล้พื้นเคลื่อนในแนวราบสูงสุด 9.36% ของความสูง ลูปสี่วินาทีที่ตัดต่อในเครื่องมีค่า 0.082% การตั้งใจก้าวเท้าก็อาจทำให้แจ้งเตือนได้

![Motion measurements](docs/motion.svg)

[JSON · 15.33 s](docs/sample.json) · [JSON · 4 s](docs/quiet.json) · [JSON · +5%](docs/quiet-control.json)

[ผลการวัด](docs/results.md) · [ขั้นตอนและการแก้ปัญหา](docs/workflow.md) · [คำแนะนำสำหรับเอเจนต์](SKILL.md)

## สร้างโมเดลของคุณเอง

เมื่อติดตั้งเครื่องมือแล้วจะรันตัวอย่างแบบออฟไลน์ได้ หากต้องการสร้างโมเดลใหม่ ให้ใช้ Tripo Studio MCP ในเอเจนต์ที่รองรับ วางคำขอด้านล่างเฉพาะเมื่อยังไม่ได้เชื่อมต่อ

```text
Install Tripo Studio MCP for me. Install the Skill from https://github.com/Tripo-Developer/Tripo-Studio-MCP and connect to https://msapi.tripo3d.ai/mcp using OAuth. Open the browser for sign-in, then verify the tools are available.
```

เข้าสู่ระบบผ่านเบราว์เซอร์แล้วตรวจสอบรายการเครื่องมือ ยืนยันข้อมูลนำเข้าและจำนวนเครดิตโดยประมาณก่อนเริ่มงานบนคลาวด์ อย่าส่งข้อมูลเข้าสู่ระบบในแชต

[Tripo Studio MCP · วิธีเชื่อมต่อ](https://studio.tripo3d.ai/mcp?utm_source=github&utm_medium=referral&utm_campaign=geo_2027w01&utm_content=m40_b_readme_v1) · [ตัวอย่างที่สร้างด้วย AI](NOTICE.md) · [JSON](docs/run.json)
