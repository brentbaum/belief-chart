#!/usr/bin/env python3
"""Render chart/chart.json to an Obsidian canvas, a text outline, or the open queue.

Usage:
  python3 render.py            # write chart/chart.canvas
  python3 render.py --outline  # print chains as text
  python3 render.py --open     # print the open-thread queue
  python3 render.py --check    # validate chart.json
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHART = ROOT / "chart" / "chart.json"
CANVAS = ROOT / "chart" / "chart.canvas"

TYPES = {"action", "white", "grey", "basic_goal", "attainment", "injected", "note"}
KINDS = {"instrumental", "sideline", "analytic", "annotates"}
REPORTS = {"match", "clash", "neutral", "mixed", "unchecked"}
PREFIX = {
    "action": "",
    "white": "[good to] ",
    "grey": "[can't] ",
    "basic_goal": "◆ ",
    "attainment": "[can't have it be other than] ",
    "injected": "[can't believe other than] ",
    "note": "✎ ",
}
MARK = {"match": "✓", "clash": "✗", "neutral": "~", "mixed": "±", "unchecked": "?"}
COLOR = {
    "grey": "#9e9e9e",
    "attainment": "#5a5a5a",
    "injected": "#1a1a1a",
    "basic_goal": "6",
    "note": "3",
}
W, H, GAP_X, GAP_Y = 300, 110, 60, 70


def load():
    return json.loads(CHART.read_text())


def check(chart):
    errs = []
    ids = set()
    for n in chart["nodes"]:
        if n["id"] in ids:
            errs.append(f"duplicate id {n['id']}")
        ids.add(n["id"])
        if n.get("type") not in TYPES:
            errs.append(f"{n['id']}: bad type {n.get('type')}")
        if n.get("report", "unchecked") not in REPORTS:
            errs.append(f"{n['id']}: bad report {n.get('report')}")
        if not n.get("text"):
            errs.append(f"{n['id']}: empty text")
    for e in chart["edges"]:
        for end in ("from", "to"):
            if e[end] not in ids:
                errs.append(f"edge {e['from']}->{e['to']}: unknown node {e[end]}")
        if e.get("kind") not in KINDS:
            errs.append(f"edge {e['from']}->{e['to']}: bad kind {e.get('kind')}")
    return errs


def label(n, with_mark=True):
    mark = f"{MARK[n.get('report', 'unchecked')]} " if with_mark else ""
    ctx = f" ⟨{n['context']}⟩" if n.get("context") else ""
    upd = " 🟩" if n.get("updated") else ""
    flags = "".join(f" #{f}" for f in n.get("flags", []))
    return f"{mark}{PREFIX[n['type']]}{n['text']}{ctx}{upd}{flags}"


def vertical(chart):
    return [e for e in chart["edges"] if e["kind"] in ("instrumental", "sideline")]


def layout(chart):
    nodes = {n["id"]: n for n in chart["nodes"]}
    vert = vertical(chart)
    parents = defaultdict(list)
    children = defaultdict(list)
    for e in vert:
        children[e["from"]].append(e["to"])
        parents[e["to"]].append(e["from"])

    depth = {}

    def d(nid, seen=()):
        if nid in depth:
            return depth[nid]
        if nid in seen:
            return 0
        ps = parents[nid]
        depth[nid] = 0 if not ps else 1 + max(d(p, seen + (nid,)) for p in ps)
        return depth[nid]

    for nid in nodes:
        d(nid)

    # side nodes (analytic / annotates) sit at their neighbour's depth
    side = defaultdict(list)
    for e in chart["edges"]:
        if e["kind"] in ("analytic", "annotates"):
            a, b = e["from"], e["to"]
            if not parents[a] and not children[a]:
                depth[a] = depth.get(b, 0)
                side[b].append(a)
            elif not parents[b] and not children[b]:
                depth[b] = depth.get(a, 0)
                side[a].append(b)

    # connected components over all edges
    adj = defaultdict(set)
    for e in chart["edges"]:
        adj[e["from"]].add(e["to"])
        adj[e["to"]].add(e["from"])
    comp_of, comps = {}, []
    for n in chart["nodes"]:
        if n["id"] in comp_of:
            continue
        stack, members = [n["id"]], []
        comp_of[n["id"]] = len(comps)
        while stack:
            cur = stack.pop()
            members.append(cur)
            for nb in adj[cur]:
                if nb not in comp_of:
                    comp_of[nb] = len(comps)
                    stack.append(nb)
        comps.append(members)

    pos, x0 = {}, 0
    order = {n["id"]: i for i, n in enumerate(chart["nodes"])}
    for members in comps:
        rows = defaultdict(list)
        for m in sorted(members, key=order.get):
            rows[depth[m]].append(m)
        width = max(len(r) for r in rows.values())
        for dep, row in rows.items():
            for i, m in enumerate(row):
                pos[m] = (x0 + i * (W + GAP_X), dep * (H + GAP_Y))
        x0 += width * (W + GAP_X) + GAP_X * 2
    return pos


def canvas(chart):
    pos = layout(chart)
    out_nodes = []
    for n in chart["nodes"]:
        x, y = pos[n["id"]]
        node = {
            "id": n["id"],
            "type": "text",
            "text": label(n),
            "x": x,
            "y": y,
            "width": W,
            "height": H,
        }
        color = "4" if n.get("updated") else COLOR.get(n["type"])
        if color:
            node["color"] = color
        out_nodes.append(node)
    out_edges = []
    for i, e in enumerate(chart["edges"]):
        horiz = e["kind"] in ("analytic", "annotates")
        edge = {
            "id": f"e{i}",
            "fromNode": e["from"],
            "toNode": e["to"],
            "fromSide": "right" if horiz else "bottom",
            "toSide": "left" if horiz else "top",
            "toEnd": "none" if e["kind"] == "annotates" else "arrow",
        }
        if e["kind"] == "sideline":
            edge["label"] = "without"
        if e["kind"] == "analytic":
            edge["label"] = "analytic"
        out_edges.append(edge)
    return {"nodes": out_nodes, "edges": out_edges}


def outline(chart):
    nodes = {n["id"]: n for n in chart["nodes"]}
    vert = vertical(chart)
    children = defaultdict(list)
    has_parent = set()
    for e in vert:
        children[e["from"]].append((e["to"], e["kind"]))
        has_parent.add(e["to"])
    side = defaultdict(list)
    for e in chart["edges"]:
        if e["kind"] in ("analytic", "annotates"):
            side[e["to"]].append((e["from"], e["kind"]))
    parents = defaultdict(list)
    for e in vert:
        parents[e["to"]].append((e["from"], e["kind"]))
    side_ids = {s for v in side.values() for s, _ in v}
    greyish = {"grey", "attainment", "injected"}
    lines, seen = [], set()

    def emit(nid, indent, via):
        lines.append(f"{'  ' * indent}{via}{label(nodes[nid])}  [{nid}]")
        if nid in seen:
            return False
        seen.add(nid)
        for s, kind in side[nid]:
            lines.append(f"{'  ' * (indent + 1)}⇠ {kind}: {label(nodes[s])}  [{s}]")
            seen.add(s)
        return True

    def walk_down(nid, indent, via=""):  # white chains: action -> basic goal
        if emit(nid, indent, via):
            for c, _ in children[nid]:
                walk_down(c, indent + 1, "↳ ")

    def walk_up(nid, indent, via=""):  # grey chains: root <- because <- because
        if emit(nid, indent, via):
            for p, kind in parents[nid]:
                walk_up(p, indent + 1, "⤷ without that: " if kind == "sideline" else "⤷ because: ")

    for n in chart["nodes"]:
        nid = n["id"]
        if nid in seen or nid in side_ids:
            continue
        if n["type"] in greyish and not children[nid]:
            walk_up(nid, 0)
            lines.append("")
        elif n["type"] not in greyish and nid not in has_parent:
            walk_down(nid, 0)
            lines.append("")
    for n in chart["nodes"]:  # anything left (mixed chains, cycles)
        if n["id"] not in seen and n["id"] not in side_ids:
            walk_down(n["id"], 0)
            lines.append("")
    return "\n".join(lines)


def open_queue(chart):
    nodes = {n["id"]: n for n in chart["nodes"]}
    out_inst = {e["from"] for e in chart["edges"] if e["kind"] == "instrumental"}
    in_vert = {e["to"] for e in vertical(chart)}
    has_vert_in = defaultdict(int)
    for e in vertical(chart):
        has_vert_in[e["to"]] += 1
    q = []
    for n in chart["nodes"]:
        t, nid = n["type"], n["id"]
        if t in ("action", "white") and nid not in out_inst:
            q.append((1, f"extend white chain to a basic goal: {label(n)} [{nid}]"))
    for n in chart["nodes"]:
        if n["type"] in ("grey", "attainment", "injected") and not n.get("updated") and has_vert_in[n["id"]] == 0:
            q.append((2, f"extend grey leaf (what's bad about / why can't): {label(n)} [{n['id']}]"))
    for n in chart["nodes"]:
        if n.get("report", "unchecked") == "unchecked":
            q.append((3, f"belief report: {label(n)} [{n['id']}]"))
    for item in chart.get("open", []):
        q.append((4, item))
    return "\n".join(f"{p}. {t}" for p, t in sorted(q, key=lambda x: x[0])) or "(queue empty)"


def main():
    chart = load()
    errs = check(chart)
    if errs:
        print("chart.json problems:\n  " + "\n  ".join(errs))
        sys.exit(1)
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "--outline":
        print(outline(chart) or "(chart empty)")
    elif arg == "--open":
        print(open_queue(chart))
    elif arg == "--check":
        print(f"ok: {len(chart['nodes'])} nodes, {len(chart['edges'])} edges")
    else:
        CANVAS.write_text(json.dumps(canvas(chart), indent=1, ensure_ascii=False))
        print(f"wrote {CANVAS.relative_to(ROOT)} ({len(chart['nodes'])} nodes)")


if __name__ == "__main__":
    main()
