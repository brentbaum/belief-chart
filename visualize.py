#!/usr/bin/env python3
"""Render chart/chart.json to a Leverage / Paradigm-style SVG and standalone HTML viewer.

Matches the visual language of Brian Burns & James Dama, Chart Logic & Core Mechanics:
  - White boxes: planned actions & instrumental goals (bold top border on regular actions)
  - Basic goals: double-bordered white boxes with warm gold accent
  - Grey boxes: unplanned / avoided actions ([can't])
  - Dark grey boxes: attainment responses (white text)
  - Black boxes: injected beliefs (white text)
  - Yellow sticky boxes: notes / concept cleanups
  - Green corner badge: updated / flipped box
  - Downward solid arrows: instrumental implication
  - Downward dashed arrows ("without"): grey-chain sideline
  - Horizontal arrows ("analytic"): analytic implication / grey-to-white flip

Usage:
  python3 visualize.py
"""
import html
import json
import textwrap
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHART = ROOT / "chart" / "chart.json"
SVG_OUT = ROOT / "chart" / "chart.svg"
HTML_OUT = ROOT / "chart" / "chart.html"

BOX_W = 220
GAP_X = 48
GAP_Y = 64
PAD = 48
LINE_H = 16
FONT_SIZE = 12.5

STYLES = {
    "action": {"fill": "#ffffff", "stroke": "#1f2937", "stroke_w": 2.2, "text": "#111827", "prefix": ""},
    "white": {"fill": "#ffffff", "stroke": "#374151", "stroke_w": 1.3, "text": "#111827", "prefix": ""},
    "basic_goal": {"fill": "#fffdf5", "stroke": "#b45309", "stroke_w": 2.0, "text": "#111827", "prefix": "◆ "},
    "grey": {"fill": "#d4d4d8", "stroke": "#3f3f46", "stroke_w": 1.3, "text": "#18181b", "prefix": "[can't] "},
    "attainment": {"fill": "#4b5563", "stroke": "#1f2937", "stroke_w": 1.5, "text": "#ffffff", "prefix": "[must be] "},
    "injected": {"fill": "#111827", "stroke": "#000000", "stroke_w": 1.5, "text": "#ffffff", "prefix": "[must believe] "},
    "note": {"fill": "#fef9c3", "stroke": "#ca8a04", "stroke_w": 1.2, "text": "#422006", "prefix": "✎ "},
}
MARK = {"match": "✓", "clash": "✗", "neutral": "~", "mixed": "±", "unchecked": "?"}


def wrap_node(n):
    st = STYLES[n["type"]]
    full = st["prefix"] + n["text"]
    lines = textwrap.wrap(full, width=28) or [full]
    h = max(56, 26 + len(lines) * LINE_H + (14 if n.get("flags") or n.get("context") else 0))
    return lines, h


def compute_layout(chart):
    nodes = {n["id"]: n for n in chart["nodes"]}
    vert = [e for e in chart["edges"] if e["kind"] in ("instrumental", "sideline")]
    horiz = [e for e in chart["edges"] if e["kind"] in ("analytic", "annotates")]

    parents = defaultdict(list)
    children = defaultdict(list)
    for e in vert:
        children[e["from"]].append(e["to"])
        parents[e["to"]].append(e["from"])

    # Assign vertical layers (longest path from roots)
    layer = {}

    def get_layer(nid, seen=()):
        if nid in layer:
            return layer[nid]
        if nid in seen:
            return 0
        ps = parents[nid]
        layer[nid] = 0 if not ps else 1 + max(get_layer(p, seen + (nid,)) for p in ps)
        return layer[nid]

    for nid in nodes:
        get_layer(nid)

    # Align horizontal neighbors (analytic / annotates) to same layer when one side has no vertical parents
    for e in horiz:
        a, b = e["from"], e["to"]
        if not parents[a] and not children[a]:
            layer[a] = layer[b]
        elif not parents[b] and not children[b]:
            layer[b] = layer[a]
        elif e["kind"] == "analytic":
            # Pull analytic target to match source layer if it has no vertical parents
            if not parents[b]:
                layer[b] = layer[a]

    # Connected components across all edges
    adj = defaultdict(set)
    for e in chart["edges"]:
        adj[e["from"]].add(e["to"])
        adj[e["to"]].add(e["from"])

    comp_of, comps = {}, []
    for n in chart["nodes"]:
        nid = n["id"]
        if nid in comp_of:
            continue
        stack, members = [nid], []
        comp_of[nid] = len(comps)
        while stack:
            cur = stack.pop()
            members.append(cur)
            for nb in adj[cur]:
                if nb not in comp_of:
                    comp_of[nb] = len(comps)
                    stack.append(nb)
        comps.append(members)

    # Measure boxes
    lines_map, h_map = {}, {}
    for n in chart["nodes"]:
        lines_map[n["id"]], h_map[n["id"]] = wrap_node(n)

    order = {n["id"]: i for i, n in enumerate(chart["nodes"])}

    # Layout each connected component with simple barycenter ordering per layer
    pos = {}
    x_offset = PAD
    max_y = 0

    for members in comps:
        by_layer = defaultdict(list)
        for m in sorted(members, key=order.get):
            by_layer[layer[m]].append(m)

        # 3 passes of barycenter sorting to reduce edge crossings
        for _ in range(3):
            for l in sorted(by_layer):
                if l == min(by_layer):
                    continue
                prev_pos = {}
                for pl in by_layer:
                    for idx, nid in enumerate(by_layer[pl]):
                        prev_pos[nid] = idx

                def key_fn(nid):
                    ps = [prev_pos[p] for p in parents[nid] if p in prev_pos]
                    return (sum(ps) / len(ps) if ps else 1e9, order[nid])

                by_layer[l].sort(key=key_fn)

        # Keep analytic / annotates pairs adjacent when in same layer
        for e in horiz:
            a, b = e["from"], e["to"]
            if a in members and b in members and layer[a] == layer[b]:
                row = by_layer[layer[a]]
                if a in row and b in row:
                    row.remove(b)
                    idx = row.index(a)
                    row.insert(idx + 1, b)

        max_cols = max(len(r) for r in by_layer.values())
        comp_w = max_cols * BOX_W + (max_cols - 1) * GAP_X

        y_cursor = PAD + 70  # room for title & legend
        for l in sorted(by_layer):
            row = by_layer[l]
            row_w = len(row) * BOX_W + (len(row) - 1) * GAP_X
            row_x = x_offset + (comp_w - row_w) / 2
            row_h = max(h_map[m] for m in row)
            for i, m in enumerate(row):
                x = row_x + i * (BOX_W + GAP_X)
                y = y_cursor + (row_h - h_map[m]) / 2
                pos[m] = (x, y, BOX_W, h_map[m])
            y_cursor += row_h + GAP_Y
        max_y = max(max_y, y_cursor)
        x_offset += comp_w + GAP_X * 2.2

    total_w = max(980, int(x_offset + PAD))
    total_h = int(max_y + PAD)
    return pos, lines_map, total_w, total_h


def build_svg(chart):
    pos, lines_map, W, H = compute_layout(chart)
    nodes = {n["id"]: n for n in chart["nodes"]}
    out = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}" style="background:#fafafa;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Inter,sans-serif;">'
    )
    out.append(
        """<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#374151"/>
  </marker>
  <marker id="arrow-analytic" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#2563eb"/>
  </marker>
  <filter id="shadow" x="-5%" y="-5%" width="110%" height="115%">
    <feDropShadow dx="0" dy="1.5" stdDeviation="2" flood-color="#000000" flood-opacity="0.08"/>
  </filter>
</defs>"""
    )

    # Title & legend bar
    out.append(
        f'<text x="{PAD}" y="38" font-size="18" font-weight="700" fill="#111827">'
        f'Belief Chart — {len(chart["nodes"])} nodes, {len(chart["edges"])} edges</text>'
    )
    out.append(
        f'<text x="{PAD}" y="58" font-size="11.5" fill="#6b7280">'
        f'Leverage / Paradigm Chart Logic style  ·  ✓ match  ± mixed  ✗ clash  ? unchecked</text>'
    )

    legend_items = [
        ("White (action/goal)", "#ffffff", "#374151", "#111827"),
        ("Basic goal", "#fffdf5", "#b45309", "#111827"),
        ("Grey ([can't])", "#d4d4d8", "#3f3f46", "#18181b"),
        ("Note", "#fef9c3", "#ca8a04", "#422006"),
    ]
    lx = W - PAD - 470
    for label, fill, stroke, tcol in legend_items:
        out.append(
            f'<rect x="{lx}" y="22" width="108" height="24" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
        )
        out.append(
            f'<text x="{lx + 54}" y="38" text-anchor="middle" font-size="10.5" fill="{tcol}">{html.escape(label)}</text>'
        )
        lx += 118

    # Edges (draw beneath boxes)
    for e in chart["edges"]:
        x1, y1, w1, h1 = pos[e["from"]]
        x2, y2, w2, h2 = pos[e["to"]]
        kind = e["kind"]
        if kind in ("analytic", "annotates"):
            # Connect horizontally side-to-side
            if x1 < x2:
                sx, sy, tx, ty = x1 + w1, y1 + h1 / 2, x2, y2 + h2 / 2
            else:
                sx, sy, tx, ty = x1, y1 + h1 / 2, x2 + w2, y2 + h2 / 2
            mx = (sx + tx) / 2
            stroke = "#2563eb" if kind == "analytic" else "#ca8a04"
            dash = ' stroke-dasharray="5,4"' if kind == "annotates" else ""
            marker = ' marker-end="url(#arrow-analytic)"' if kind == "analytic" else ""
            out.append(
                f'<path d="M {sx:.1f} {sy:.1f} C {mx:.1f} {sy:.1f}, {mx:.1f} {ty:.1f}, {tx:.1f} {ty:.1f}" '
                f'fill="none" stroke="{stroke}" stroke-width="1.6"{dash}{marker}/>'
            )
            if kind == "analytic":
                out.append(
                    f'<text x="{mx:.1f}" y="{(sy + ty)/2 - 6:.1f}" text-anchor="middle" '
                    f'font-size="10" fill="#2563eb" font-weight="600">analytic</text>'
                )
        else:
            sx, sy = x1 + w1 / 2, y1 + h1
            tx, ty = x2 + w2 / 2, y2
            dy = max(24, abs(ty - sy) * 0.45)
            dash = ' stroke-dasharray="5,4"' if kind == "sideline" else ""
            out.append(
                f'<path d="M {sx:.1f} {sy:.1f} C {sx:.1f} {sy + dy:.1f}, {tx:.1f} {ty - dy:.1f}, {tx:.1f} {ty:.1f}" '
                f'fill="none" stroke="#4b5563" stroke-width="1.4"{dash} marker-end="url(#arrow)"/>'
            )
            if kind == "sideline":
                out.append(
                    f'<text x="{(sx + tx)/2:.1f}" y="{(sy + ty)/2 - 4:.1f}" text-anchor="middle" '
                    f'font-size="10" fill="#6b7280" font-style="italic">without</text>'
                )

    # Nodes
    for n in chart["nodes"]:
        nid = n["id"]
        x, y, w, h = pos[nid]
        st = STYLES[n["type"]]
        lines = lines_map[nid]
        rx = 6 if n["type"] != "note" else 3
        dash = ' stroke-dasharray="4,3"' if n.get("report") == "mixed" else ""
        out.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{st["stroke_w"]}"{dash} filter="url(#shadow)"/>'
        )
        if n["type"] == "basic_goal":
            out.append(
                f'<rect x="{x + 4:.1f}" y="{y + 4:.1f}" width="{w - 8}" height="{h - 8}" rx="4" '
                f'fill="none" stroke="{st["stroke"]}" stroke-width="1"/>'
            )
        if n.get("updated"):
            out.append(f'<rect x="{x + w - 16:.1f}" y="{y + 4:.1f}" width="12" height="12" rx="2" fill="#22c55e"/>')

        # ID + report badge in top corners
        mark = MARK.get(n.get("report", "unchecked"), "?")
        badge_col = "#9ca3af" if n["type"] in ("attainment", "injected") else "#6b7280"
        out.append(
            f'<text x="{x + 8:.1f}" y="{y + 14:.1f}" font-size="9.5" font-weight="600" fill="{badge_col}">'
            f'{html.escape(nid)} {mark}</text>'
        )

        # Wrapped text
        ty = y + 30
        for line in lines:
            out.append(
                f'<text x="{x + w / 2:.1f}" y="{ty:.1f}" text-anchor="middle" '
                f'font-size="{FONT_SIZE}" fill="{st["text"]}">{html.escape(line)}</text>'
            )
            ty += LINE_H

        # Flags / context footer
        tags = []
        if n.get("context"):
            tags.append(f"⟨{n['context']}⟩")
        for fl in n.get("flags", []):
            tags.append(f"#{fl}")
        if tags:
            out.append(
                f'<text x="{x + w / 2:.1f}" y="{y + h - 8:.1f}" text-anchor="middle" '
                f'font-size="10" font-weight="600" fill="#b45309">{html.escape(" ".join(tags))}</text>'
            )

    out.append("</svg>")
    return "\n".join(out)


def build_html(svg_text):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Belief Chart (Leverage Style)</title>
<style>
  html, body {{ margin: 0; padding: 0; height: 100%; background: #fafafa; font-family: -apple-system, sans-serif; }}
  .bar {{ position: fixed; top: 10px; right: 14px; z-index: 10; display: flex; gap: 6px; }}
  .bar button {{ background: #fff; border: 1px solid #d1d5db; border-radius: 6px; padding: 5px 10px; cursor: pointer; font-size: 12px; }}
  .bar button:hover {{ background: #f3f4f6; }}
  #wrap {{ width: 100%; height: 100%; overflow: auto; display: flex; justify-content: flex-start; align-items: flex-start; }}
  #stage {{ transform-origin: 0 0; transition: transform 0.1s ease; }}
</style>
</head>
<body>
<div class="bar">
  <button onclick="zoom(1.15)">+</button>
  <button onclick="zoom(0.87)">−</button>
  <button onclick="resetZoom()">100%</button>
</div>
<div id="wrap"><div id="stage">{svg_text}</div></div>
<script>
let s = 1;
const st = document.getElementById('stage');
function zoom(f) {{ s = Math.max(0.3, Math.min(3, s * f)); st.style.transform = `scale(${{s}})`; }}
function resetZoom() {{ s = 1; st.style.transform = 'scale(1)'; }}
</script>
</body>
</html>
"""


def main():
    chart = json.loads(CHART.read_text())
    svg = build_svg(chart)
    SVG_OUT.write_text(svg, encoding="utf-8")
    HTML_OUT.write_text(build_html(svg), encoding="utf-8")
    print(f"wrote {SVG_OUT.relative_to(ROOT)} and {HTML_OUT.relative_to(ROOT)} ({len(chart['nodes'])} nodes)")


if __name__ == "__main__":
    main()
