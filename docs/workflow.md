# From a static GLB to a planted idle

## Try the evidence first

Open [static.glb](../examples/static.glb) and [motion.glb](../examples/motion.glb) in separate empty Blender scenes. Set the frame rate to 30 before importing. Select the armature, enable **In Front** and play frames 0 to 460. The raw courier shifts weight. If a game needs a still pose, compare it with [quiet.glb](../examples/quiet.glb) at frames 0 to 120.

If your editor supports Claude Code with access to local files, point it to this folder. A short request is enough.

> Read SKILL.md. Check the original idle and the local four-second loop. Flag motion that exceeds one percent of body height while a foot stays near the floor. Keep the weight shift available as a separate take. Do not run any cloud jobs.

We used **Codex with Tripo Studio MCP** for the actual cloud jobs and **Blender 5.2.2** for verification. Claude Code is a suggested client. Running the example locally does not require an account. Use Python 3.10 or newer for the stand-alone scripts.

## Repeat with your own character

1. For the demo, start in the repository root with Blender 5.2.2 on your path. Run the positive sample and the intentional failure separately. Both are local.

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file examples/quiet.glb
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file examples/quiet.glb --control
```

2. For a new biped, check that the limbs are separated, the hands clear the hips and the character is upright with a visible sole on each foot. Reject props attached to the hands and meshes with a baked floor. Keep the original file. With permission, use `tripo_create_model_upload_grant` for a local GLB, upload to its supplied destination and run `tripo_import_model` with the returned resource key. For an existing Studio model, use its model ID directly. Our demo began with `tripo_text_to_model`. See the [exact prompt and settings](run.json).
3. Run `tripo_rig_model` with the static model as `source_model_id`, `topology=biped` and `spec=mixamo`. Wait for the rig task to succeed. Get its new model ID.
4. Use `tripo_list_motion_presets` for `biped`. Look up the currently available `idle` preset. Our run used `preset:biped:idle`. With approval run `tripo_retarget_model` with the rigged model as source, `motion_source=preset` and that motion ID.
5. After success, call `tripo_get_model_asset` for the rigged model and verify that its animations list contains the retarget task. Give `tripo_export_model` the rigged model ID and set `animations` to a one-element list containing the retarget **task ID**. Retrieve the GLB when the export succeeds. A preset name alone will not identify the finished clip.
6. Save a fresh file and run the Blender checker on that path. Expect a nonzero status on a failed check. Preserve the report even on failure.
7. A deliberate weight transfer can fail a planted-idle check. If the user needs a very still loop, work from a quiet interval. For this export, use `python3 scripts/quiet_loop.py --out my-loop.glb` on the bundled motion and rerun `scripts/check.py` with `--file my-loop.glb`. Inspect the seam in the target engine. The script supports only a narrow animation layout.

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file path/to/new-motion.glb --out check-01.json
```

Use a new report path. The checker refuses to overwrite an existing file. It expects one armature, one bound mesh and an active animated action. Use trusted files only. The [sample results](results.md) include the precise limits and failure examples.

## If the sample does not play

- **No armature** — inspect the GLB you exported. A static preview can look identical at frame zero.
- **No action** — check that you exported the rig with the completed retarget task selected. Inspect the rigged model’s list of animations.
- **Wrong scale or speed** — set the frame rate before importing, then compare the measured clip length and body height.
- **Different bone names** — this script strips prefixes ending in `:`. Map custom names explicitly before judging a different rig. Repeated suffixes are ambiguous.
- **Checker rejected the example** — verify the file name. The negative control always exits with an error. Only the shorter clip is expected to pass the planted-idle gate.

## Make the local four-second loop again

Run these commands in a clean checkout with a fresh output path.

```sh
python3 scripts/quiet_loop.py --out loop-01.glb
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --file loop-01.glb --out loop-01.json
```

The editor requires the animation channels to share a dedicated buffer view, with a single linear clip sampled at 30 fps. Use the included motion first. It does not fit a skeleton, retarget poses, or lock feet. Keep other files in their original format if the layout is rejected. Use your animation editor to choose a stationary segment. For a seamless preview, play frames 0 through 119, with frame 120 stored as the first pose of the next cycle.

## Using the task skill

Download this repository, or clone it into a new directory.

```sh
git clone https://github.com/lodi3d/claude-rig-stylized-skill.git
```

Open the folder in a coding agent that supports local files and ask it to read [SKILL.md](../SKILL.md) and run only the bundled sample first. To register it permanently, follow your client's skill installation instructions and keep the example files alongside the skill. The Studio connector and this local project are separate installations. A chat that cannot access local files can still help you follow the steps manually.
