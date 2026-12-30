"""Make a four-second quiet cycle from the included moving idle, without re-rigging.

Standard library only. One dense 30 fps, single-skin, single-clip GLB with a
dedicated animation buffer view is required. Refuse layouts we cannot preserve.
"""
import argparse
import json
import math
from pathlib import Path
import struct


def require(value, message):
    if not value:
        raise ValueError(message)


def unit(quat):
    length = math.sqrt(sum(c*c for c in quat))
    require(length > .1, "Zero quaternion")
    return tuple(c/length for c in quat)


def mix(a, b, t):
    if len(a)==3:
        return tuple((1-t)*x+t*y for x,y in zip(a,b))
    a,b = unit(a),unit(b)
    dot = sum(x*y for x,y in zip(a,b))
    if dot < 0:
        b = tuple(-k for k in b)
        dot = -dot
    if dot>.9995:
        return unit([(1-t)*x+t*y for x,y in zip(a,b)])
    angle = math.acos(dot)
    left,right = math.sin((1-t)*angle)/math.sin(angle), math.sin(t*angle)/math.sin(angle)
    return unit([left*x+right*y for x,y in zip(a,b)])


def cycle(rows, length, fade):
    # Start inside the clip. Crossfade its tail into the lead-in, preserving
    # the motion of the frame just before and after the loop point.
    result = []
    for i in range(length+1):
        current = i+fade
        if current <= length:
            pose = rows[current]
        else:
            n = current-length
            q = n/fade
            pose = mix(rows[current], rows[n], q*q*(3-2*q))
        if len(pose)==4:
            pose = unit(pose)
            if result and sum(a*b for a,b in zip(result[-1],pose))<0:
                pose = tuple(-k for k in pose)
        result.append(pose)
    require(max(abs(a-b) for a,b in zip(result[0],result[-1])) < .0001,
            "Unexpected multi-turn joint. Choose a different interval.")
    result[-1] = result[0]
    return result


def build(raw, length=120, fade=18):
    require(2<=fade<length//2, "Overlap must be at least two frames and below half a cycle")
    require(len(raw) >= 28, "The selected file is too short to be a GLB")
    magic,ver,total,n,typ = struct.unpack_from("<4sIII4s",raw)
    require(magic==b"glTF" and ver==2 and total==len(raw) and typ==b"JSON","Use GLB 2.0")
    require(n <= len(raw)-28, "Invalid metadata length")
    meta = json.loads(raw[20:20+n])
    size,kind = struct.unpack_from("<I4s",raw,20+n)
    require(kind==b"BIN\0" and len(raw)==n+28+size,"Expected a single binary chunk")
    require(len(meta.get("animations",[])) == 1, "Export the rig with exactly one animation selected")
    require(len(meta.get("skins",[])) == 1, "Expected one skin")
    require(len(meta.get("buffers",[])) == 1 and "uri" not in meta["buffers"][0], "Use one embedded buffer")
    require(0 <= size-meta["buffers"][0]["byteLength"] <= 3, "Buffer length does not match the binary chunk")
    binary = raw[28+n:28+n+meta["buffers"][0]["byteLength"]]
    clip = meta["animations"][0]
    require(clip.get("channels") and clip.get("samplers"), "Expected a populated animation")
    require(all(c["target"]["path"] in {"rotation","translation"} for c in clip["channels"]),
            "Only skeletal translations and rotations are supported")
    tracks = set()
    for sampler in clip["samplers"]:
        inp, out = sampler["input"],sampler["output"]
        count = meta["accessors"][inp]["count"]
        require(count==meta["accessors"][out]["count"],"Mismatched buffers")
        require(sampler.get("interpolation","LINEAR")=="LINEAR" or
                (sampler.get("interpolation")=="STEP" and count==1),"Dense linear keys only")
        tracks.update((inp,out))
    views = {meta["accessors"][i]["bufferView"] for i in tracks}
    require(len(views)==1,"Animation must have its own shared view")
    slot = views.pop()
    require(tracks=={i for i,a in enumerate(meta["accessors"]) if a.get("bufferView")==slot},
            "Another accessor uses the animation view")
    view = meta["bufferViews"][slot]
    require("byteStride" not in view and "extensions" not in view,"No interleaved or compressed keys")
    begin = view.get("byteOffset",0)
    end = begin+view["byteLength"]
    require(begin%4==end%4==0,"Expected padded animation view")
    replacement = bytearray()
    for index in sorted(tracks):
        acc = meta["accessors"][index]
        require("sparse" not in acc,"Sparse keys not supported")
        components = {"SCALAR":1,"VEC3":3,"VEC4":4}[acc["type"]]
        typename = acc["componentType"]
        require(typename==5126 or (typename==5122 and acc.get("normalized") and components==4),
                "Use float keys or normalized signed short quaternions")
        layout = struct.Struct("<"+("f" if typename==5126 else "h")*components)
        start = begin+acc.get("byteOffset",0)
        count = acc["count"]
        require(start>=begin and start+layout.size*count<=end,"Key data out of bounds")
        if count==1:
            encoded = binary[start:start+layout.size]
        else:
            require(count>length+fade, "Clip is too short")
            rows = [layout.unpack_from(binary,start+layout.size*i) for i in range(count)]
            if components==1:
                require(all(abs(row[0]-i/30)<.0001 for i,row in enumerate(rows)),"Expected 30 fps")
                fitted = [(i/30,) for i in range(length+1)]
            else:
                fitted = cycle(rows,length,fade)
            fmt = struct.Struct("<"+"f"*components)
            encoded = b"".join(fmt.pack(*row) for row in fitted)
            acc.update(componentType=5126,count=len(fitted))
            acc.pop("normalized",None)
            if components==1:
                acc.update(min=[0],max=[length/30])
            else:
                acc.pop("min",None)
                acc.pop("max",None)
        acc["byteOffset"] = len(replacement)
        replacement.extend(encoded)
        replacement.extend(b"\0"*((-len(replacement))%4))

    for i, other in enumerate(meta["bufferViews"]):
        if i==slot:
            continue
        start = other.get("byteOffset",0)
        require("extensions" not in other and (start+other["byteLength"]<=begin or start>=end),
                "Expected non-overlapping uncompressed views")
        if start>=end:
            other["byteOffset"] = start+len(replacement)-view["byteLength"]
    view["byteLength"] = len(replacement)
    clip["name"] = "QuietIdle"
    payload = binary[:begin]+bytes(replacement)+binary[end:]
    meta["buffers"][0]["byteLength"] = len(payload)
    text = json.dumps(meta,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
    text += b" "*(-len(text)%4)
    payload += b"\0"*(-len(payload)%4)
    return (struct.pack("<4sIII4s",b"glTF",2,28+len(text)+len(payload),len(text),b"JSON")
            +text+struct.pack("<I4s",len(payload),b"BIN\0")+payload)


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--file",type=Path,default=Path(__file__).resolve().parents[1]/"examples/motion.glb")
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--frames",type=int,default=120)
    cli.add_argument("--fade",type=int,default=18)
    args = cli.parse_args()
    try:
        data = build(args.file.read_bytes(),args.frames,args.fade)
        with args.out.open("xb") as out:
            out.write(data)
    except FileExistsError:
        cli.error("Choose a fresh output path. Existing files are left untouched.")
    except (ValueError, OSError, struct.error) as err:
        cli.error(str(err))
    except (TypeError, KeyError, IndexError, OverflowError):
        cli.error("Unsupported animation layout. Try the bundled motion.glb first.")
    print("Saved a derived quiet loop. Recheck foot contact before use.")
