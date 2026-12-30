"""Offline checks for the local edit. Run python3 scripts/test_loop.py."""
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

import quiet_loop

HERE = Path(__file__).resolve().parent
SAMPLES = HERE.parent / "examples"
SOURCE = (SAMPLES / "motion.glb").read_bytes()


def chunks(raw):
    length = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20+length])
    return doc, raw[28+length:]


class LoopTests(unittest.TestCase):
    def test_no_change_to_skin_mesh_or_images(self):
        old, a = chunks(SOURCE)
        new, b = chunks(quiet_loop.build(SOURCE))
        for key in ("skins", "meshes", "materials", "images", "nodes"):
            self.assertEqual(old.get(key), new.get(key))
        clip = old["animations"][0]
        self.assertEqual(len(old["bufferViews"]), len(new["bufferViews"]))
        anim = old["accessors"][clip["samplers"][0]["input"]]["bufferView"]
        for i, (x, y) in enumerate(zip(old["bufferViews"], new["bufferViews"])):
            if i == anim:
                continue
            u, v = x.get("byteOffset",0), y.get("byteOffset",0)
            self.assertEqual(a[u:u+x["byteLength"]], b[v:v+y["byteLength"]])

    def test_all_changing_tracks_close(self):
        new, b = chunks(quiet_loop.build(SOURCE))
        count = 0
        for channel in new["animations"][0]["samplers"]:
            acc = new["accessors"][channel["output"]]
            if acc["count"] == 1:
                continue
            self.assertEqual(acc["count"], 121)
            self.assertEqual(acc["componentType"], 5126)
            stride = {"VEC3":12, "VEC4":16}[acc["type"]]
            base = new["bufferViews"][acc["bufferView"]].get("byteOffset",0) + acc.get("byteOffset",0)
            self.assertEqual(b[base:base+stride], b[base+120*stride:base+121*stride])
            count += 1
        self.assertGreater(count, 0)

    def test_reject_static_short_or_malformed_input(self):
        with self.assertRaisesRegex(ValueError, "animation"):
            quiet_loop.build((SAMPLES/"static.glb").read_bytes())
        with self.assertRaisesRegex(ValueError, "short"):
            quiet_loop.build(SOURCE, length=600)
        with self.assertRaises(ValueError):
            quiet_loop.build(b"glTF")
        with self.assertRaises(ValueError):
            quiet_loop.build(SOURCE, fade=110)

    def test_refuse_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "original.glb"
            target.write_bytes(b"Keep this")
            result = subprocess.run([sys.executable, str(HERE/"quiet_loop.py"), "--out", str(target)],
                                    capture_output=True, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"fresh output", result.stderr)
            self.assertEqual(target.read_bytes(), b"Keep this")


if __name__ == "__main__":
    unittest.main()
