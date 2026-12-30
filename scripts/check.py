"""Read a skinned, animated GLB in a fresh Blender process. No cloud calls."""
from pathlib import Path
import argparse
import json
import math
import sys

import bpy
import numpy as np


ROOT = Path(__file__).resolve().parents[1]


def bind(path):
    if not bpy.app.background or bpy.data.filepath:
        raise ValueError("Use a new background process with --factory-startup")
    if path.suffix.lower() != ".glb" or not path.is_file():
        raise ValueError("Expected one trusted .glb")
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.render.fps_base = 1
    previous = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()),import_pack_images=True,merge_vertices=False)
    imported = [o for o in bpy.data.objects if o not in previous]
    arms = [o for o in imported if o.type == "ARMATURE"]
    if len(arms) != 1:
        raise ValueError("Expected exactly one armature. Check the rig export.")
    arm = arms[0]
    meshes = [o for o in imported if o.type == "MESH" and any(
        m.type == "ARMATURE" and m.object == arm for m in o.modifiers)]
    if len(meshes) != 1:
        raise ValueError("Expected one mesh bound to the armature")
    if not arm.animation_data or not arm.animation_data.action:
        raise ValueError("Missing motion. Export the rig with the animation task selected.")
    action = arm.animation_data.action
    first,last = [round(x) for x in action.frame_range]
    if last<=first:
        raise ValueError("Missing motion interval")
    scene.frame_set(first)
    bones = {p.name.split(':')[-1]: p for p in arm.pose.bones}
    if len(bones) != len(arm.pose.bones):
        raise ValueError("Ambiguous bone names")
    return scene,arm,meshes[0],bones,first,last


def world_vertices(obj):
    active = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    co = np.empty(len(active.data.vertices)*3,dtype=np.float32)
    active.data.vertices.foreach_get("co",co)
    xf = np.asarray(active.matrix_world)
    return co.reshape(-1,3) @ xf[:3,:3].T + xf[:3,3]


def series(arm, bone):
    return np.asarray(arm.matrix_world @ bone.head)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--file",type=Path,default=ROOT/"examples/motion.glb")
    cli.add_argument("--control",action="store_true")
    cli.add_argument("--out",type=Path)
    opts = cli.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    scene,arm,mesh,bones,first,last = bind(opts.file)
    mesh.data.calc_loop_triangles()
    report = audit(scene,arm,mesh,bones,first,last,opts.control)
    report.update(control=opts.control, bones=len(bones), vertices=len(mesh.data.vertices),
                  triangles=len(mesh.data.loop_triangles),first_frame=first,last_frame=last,
                  clip_seconds=(last-first)/30, fps=30, frames=last-first+1)
    if opts.out:
        with opts.out.open("x",encoding="utf-8") as f:
            json.dump(report,f,allow_nan=False,indent=2)
            f.write("\n")
    print("RESULT",json.dumps({k:v for k,v in report.items()if k not in ("samples", "bone_map")},allow_nan=False))
    if not report["ok"]:
        raise RuntimeError("Rig review required. A deliberate --control is expected to fail.")



def audit(scene, arm, mesh, bones, first, last, control):
    # Follow an identical vertex set over time. Choosing a new lowest point each
    # frame would confuse a rolling heel with translation of the whole foot.
    initial = world_vertices(mesh)
    height = float(np.ptp(initial[:,2]))
    if height<1e-8:
        raise ValueError("No vertical extent")
    feet = {}
    for side in ("Left","Right"):
        names = [side+n for n in ("Foot","ToeBase","Toe_End")]
        if not all(name in bones for name in names[:2]):
            raise ValueError("Need Mixamo-style Foot and ToeBase joints")
        groups = {g.index for g in mesh.vertex_groups if g.name.split(":")[-1] in names}
        ids = np.asarray([v.index for v in mesh.data.vertices
            if sum(item.weight for item in v.groups if item.group in groups)>=.65],dtype=int)
        if len(ids)<8:
            raise ValueError("Too few weighted foot vertices")
        z = initial[ids,2]
        sole = ids[z<=z.min()+.008*height]
        if len(sole)<5:
            raise ValueError("Too few sole markers in the lower 0.8% band")
        feet[side] = sole
    history = {side:[] for side in feet}
    for frame in range(first,last+1):
        scene.frame_set(frame)
        coords = world_vertices(mesh)
        if control:
            # Shift every measured vertex by a total 5% of height over the clip.
            coords[:,0] += .05*height*(frame-first)/(last-first)
        for side, ids in feet.items():
            selected = coords[ids]
            history[side].append([*selected[:,:2].mean(axis=0),np.percentile(selected[:,2],5)])
    rows = [{"frame":frame} for frame in range(first,last+1)]
    report = {}
    for side,data in history.items():
        track = np.asarray(data)
        floor = track[:,2].min()
        planted = track[:,2] <= floor+.010*height
        # Reset the anchor after a lift. This is a quiet-idle test, never a walk gate.
        anchor, displacements, windows = None, [], 0
        for i,point in enumerate(track):
            key = side.lower()
            if not planted[i]:
                anchor = None
                rows[i][key]=None
                continue
            if anchor is None:
                anchor = point[:2]
                windows += 1
            d = float(np.linalg.norm(point[:2]-anchor)/height)
            rows[i][key]=round(d,7)
            displacements.append(d)
        report[side]={"sole_vertices":len(feet[side]),"contact_frames":int(planted.sum()),
            "contact_windows":windows, "max_drift_fraction":max(displacements),
            "p95_drift_fraction":float(np.percentile(displacements,95)),
            "contact_fraction":float(planted.mean())}
    limit = .01
    good = all(r["max_drift_fraction"]<=limit and r["contact_fraction"]>=.70 for r in report.values())
    return {"ok":good,"check":"quiet-idle","height":height,"max_drift_limit":limit,
            "min_contact_fraction":.70,"feet":report,"samples":rows}



if __name__ == "__main__":
    main()
