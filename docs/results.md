# Which idle fits a character who should stay planted?

For a courier waiting in a menu, use the [four-second loop](../examples/quiet.glb). For a character shifting weight in a scene, keep the [original take](../examples/motion.glb). Both share the same skeleton and geometry. Tripo Studio MCP produced the original. The edited take uses [a local Python blend](../scripts/quiet_loop.py).

| Measure in Blender 5.2.2 | Original | Local loop | Loop with artificial translation |
| :--- | ---: | ---: | ---: |
| Duration at 30 fps | 15.33 s | 4 s | 4 s |
| Sampled poses, endpoints included | 461 | 121 | 121 |
| Left foot near the floor | 461/461 | 121/121 | 121/121 |
| Right foot near the floor | 443/461 | 121/121 | 121/121 |
| Left peak horizontal displacement | 7.484% | 0.0818% | 5.000% |
| Right peak horizontal displacement | 9.356% | 0.0784% | 5.000% |
| Planted-idle check | Review | Pass | Review |
| Full measurements | [Raw](sample.json) | [Loop](quiet.json) | [Control](quiet-control.json) |

![Motion within each continuous contact interval](motion.svg)

The lower plot zooms in vertically by a factor of 100. A gap in the upper plot is a break in contact. The right foot begins a new interval when it returns to the floor. Review the movement in the [full take](motion.mp4) and the [edited loop](quiet.mp4). The full MP4 holds the last pose for one frame, so its file duration is 15.367 seconds. The looping MP4 omits the repeated end pose. Regenerate this chart from the project root with `python3 scripts/chart.py`.

## How the estimate works

1. Import the GLB at 30 fps. Both takes have 65 bones, 16,300 vertices and 27,980 triangles. Measure standing height at the initial pose.
2. Keep vertices whose combined weight on the foot and toe joints is at least 0.65. Select the bottom 0.8% of body height on each side and follow the same vertex indices through the clip.
3. Estimate sole elevation with the fifth percentile of those vertices. Count contact while it remains within 1% of body height above that foot’s lowest elevation in the clip. Each clip uses its own starting stance and ground estimate.
4. Measure horizontal displacement of the sole centroid from the first pose of each continuous contact interval. Reset the anchor after a lift. Require at least 70% contact and at most 1% peak displacement for **each** foot.
5. Test the checker by adding 5% of body height in horizontal translation to the sampled coordinates over time. The model on disk is untouched. The [control on the full take](control.json) is also provided. Since that take already exceeds the limit, the edited clip gives the useful pass-to-fail comparison.

## Why the new loop stays quieter

The first 4.6 seconds have little foot travel. The script takes frames 18 through 138 and blends the last 18 transitions into frames 1–18. Rotations follow the short arc between normalized quaternions. Translations interpolate linearly using the same eased blend weight. The last key repeats the first pose. This trims away the large shift instead of changing the original binding. It is not a general foot-lock solver.

The contact estimate can flag a deliberate pivot or miss a heel rolling. Check both shoes in a fixed camera before accepting a loop. The unrigged input correctly fails the armature check. Khronos glTF Validator 2.0.0-dev.3.10 found no errors in the two animated clips. It warns about a parent above the skinned mesh and renderer-dependent tangent generation.

[Original static GLB](../examples/static.glb) · [Cloud settings](run.json) · [Validation code](../scripts/check.py)

## Offline regression checks

Run `python3 scripts/test_loop.py` at the project root. The [four tests](../scripts/test_loop.py) compare the non-animation data with the input, check the first and last key of each moving track, reject invalid input and verify that the editor preserves existing output files.
