"""Rank routed nets by total track length and sample the longest new branches."""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
import pcbnew as k
from r6 import require, sha

def review(path):
    report = json.loads((path.parent.parent / "host10-check.json").read_text())
    require(sha(path) == report["candidate_sha256"], "check report mismatch")
    board = k.LoadBoard(str(path))
    planes = {layer: [z for z in board.Zones() if z.GetNetname() == "/GND"
                     and z.IsOnLayer(layer) and z.HasFilledPolysForLayer(layer)]
              for layer in (k.In1_Cu, k.In2_Cu)}
    require(all(planes.values()), "missing inner ground fill")
    nets = defaultdict(lambda: dict(mm=0, vias=0, widths_mm=set()))
    for item in board.GetTracks():
        net = nets[item.GetNetname()]
        if isinstance(item, k.PCB_VIA):
            net["vias"] += 1
        else:
            net["mm"] += item.GetLength() / 1e6
            net["widths_mm"].add(item.GetWidth() / 1e6)
    for net in nets.values():
        net["mm"] = round(net["mm"], 3)
        net["widths_mm"] = sorted(net["widths_mm"])
    names = {"/Z_UDS_N", "/Z_LDS_N", "/Z_AS_N", "/WAIT_SINK", "/TX_LO_N",
             "/ACK_REQ", "/Z_READ", "/A500 socket and input buffers/AMIGA_AS_N"}
    gaps = {}
    for stage in ("08", "09", "10"):
        plan = Path(__file__).with_name("host" + stage + "-routes.json")
        for name, sections in json.loads(plan.read_text())["routes"].items():
            if name not in names or name in gaps or (stage == "09" and name == "/ACK_REQ"):
                continue
            require(len(sections) == 1, name)
            points = sections[0][1]
            spans = []
            active = None
            for (x, y, side), (u, v, end_side) in zip(points, points[1:]):
                if side != end_side:
                    active = None
                    continue
                layer = (k.In1_Cu, k.In2_Cu)[side]
                length = math.hypot(u-x, v-y)
                count = math.ceil(length / .025)
                for i in range(count):
                    fraction = (i + .5) / count
                    xy = (x + fraction*(u-x), y + fraction*(v-y))
                    point = k.VECTOR2I(*(round(a*1e6) for a in xy))
                    if any(z.HitTestFilledArea(layer, point) for z in planes[layer]):
                        active = None
                        continue
                    if active is None:
                        active = dict(mm=0, start=xy, side=("F.Cu","B.Cu")[side])
                        spans.append(active)
                    active["mm"] += length/count
                    active["end"] = xy
            gaps[name] = dict(total_mm=round(sum(s["mm"] for s in spans),3),
                              longest=sorted(spans, key=lambda s:s["mm"], reverse=True)[:3])
    require(set(gaps) == names, "missing route")
    return dict(copper_by_net=dict(sorted(nets.items(), key=lambda item:-item[1]["mm"])),
                branch_ground_gaps=gaps)
if __name__ == "__main__":
    print(json.dumps(review(Path(sys.argv[1])), indent=2))
