#!/usr/bin/python3
"""Read-only native KiCad checks plus full S-expression object comparisons.

No CAD serialization or routing. Run with system Python (pcbnew).
"""
import collections
import decimal
import hashlib
import json
import math
import re
import sys
from pathlib import Path

import pcbnew as k


def tree(path):
    tokens = iter(re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', path.read_text()))
    def read(first):
        if first != '(':
            try:
                return str(decimal.Decimal(first).normalize())
            except decimal.InvalidOperation:
                return first
        result = []
        for token in tokens:
            if token == ')':
                return result
            result.append(read(token))
        raise ValueError('Unclosed expression')
    return read(next(tokens))


def objects(path):
    result = collections.defaultdict(collections.Counter)
    for child in tree(path)[1:]:
        if isinstance(child, list):
            result[child[0]][json.dumps(child)] += 1
    return result


def segments(board, net):
    return [t for t in board.GetTracks() if t.GetNetname() == net]


def metrics(board, nets):
    tracks = [segments(board, net) for net in nets]
    lengths = {net: sum(k.ToMM(t.GetLength()) for t in ts)
               for net, ts in zip(nets, tracks)}
    # Independent parallel-segment overlap, including only exact requested
    # spacing. Endpoint fan-out and corners are intentionally excluded.
    overlaps = []
    for a in tracks[0]:
        ax, ay = k.ToMM(a.GetStart()); bx, by = k.ToMM(a.GetEnd())
        length = math.hypot(bx-ax, by-ay)
        if not length:
            continue
        ux, uy = (bx-ax)/length, (by-ay)/length
        for b in tracks[1]:
            cx, cy = k.ToMM(b.GetStart()); dx, dy = k.ToMM(b.GetEnd())
            if abs((dx-cx)*uy-(dy-cy)*ux) > 0.00001:
                continue
            lo, hi = sorted(((cx-ax)*ux+(cy-ay)*uy, (dx-ax)*ux+(dy-ay)*uy))
            overlap = min(length, hi)-max(0, lo)
            if overlap > 0.00001:
                gap = abs((cx-ax)*uy-(cy-ay)*ux)-k.ToMM(a.GetWidth()+b.GetWidth())/2
                overlaps.append({'overlap_mm': overlap, 'edge_gap_mm': gap})
    return {'lengths_mm': lengths, 'skew_mm': abs(lengths[nets[0]]-lengths[nets[1]]),
            'widths_mm': sorted({k.ToMM(t.GetWidth()) for ts in tracks for t in ts}),
            'layers': sorted({board.GetLayerName(t.GetLayer()) for ts in tracks for t in ts}),
            'vias': sum(isinstance(t, k.PCB_VIA) for ts in tracks for t in ts),
            'parallel_overlaps': overlaps}


def main():
    before, after = map(Path, sys.argv[1:3]); nets = sys.argv[3:5]
    a, b = objects(before), objects(after)
    # Metadata may identify the writer; all non-copper design objects must stay.
    excluded = {'generator', 'generator_version', 'version', 'segment', 'arc', 'via'}
    changed = [key for key in a.keys() | b.keys() if key not in excluded and a[key] != b[key]]
    ba, bb = k.LoadBoard(str(before)), k.LoadBoard(str(after))
    def copper(board):
        return sorted((t.m_Uuid.AsString(), t.GetNetname(), tuple(t.GetStart()),
                       tuple(t.GetEnd()), t.GetWidth(), t.GetLayer(), t.IsLocked())
                      for t in board.GetTracks() if t.GetNetname() not in nets)
    pa, pb = (json.loads(p.with_suffix('.kicad_pro').read_text()) for p in (before, after))
    project_changed = sorted(key for key in pa.keys() | pb.keys() if pa.get(key) != pb.get(key))
    report = {'before_sha256': hashlib.sha256(before.read_bytes()).hexdigest(),
              'after_sha256': hashlib.sha256(after.read_bytes()).hexdigest(),
              'changed_nonrouting_sections': sorted(changed),
              'unselected_copper_unchanged': copper(ba) == copper(bb),
              'project_changed_keys': project_changed,
              'footprints': len(list(bb.GetFootprints())), 'groups': len(list(bb.Groups())),
              'true_unconnected_before': ba.GetConnectivity().GetUnconnectedCount(False),
              'true_unconnected_after': bb.GetConnectivity().GetUnconnectedCount(False),
              'pair': metrics(bb, nets)}
    print(json.dumps(report, indent=2))
    if changed or copper(ba) != copper(bb) or set(project_changed)-{'kicad_routing_tools'}:
        sys.exit(1)


if __name__ == '__main__':
    main()
