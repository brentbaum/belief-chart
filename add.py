#!/usr/bin/env python3
"""Batch-edit chart/chart.json without manual JSON edits.

Usage:
  # Add a batch of nodes and edges from stdin (supports $ref temp IDs and m/c/n/x report codes):
  python3 add.py batch <<'EOF'
  {
    "nodes": [
      {"ref": "$a", "type": "action", "text": "answer Slack first thing", "report": "m"},
      {"ref": "$w1", "type": "white", "text": "have nothing urgent slip", "report": "m"},
      {"ref": "$w2", "type": "white", "text": "have people trust me", "report": "m", "flags": ["ip"]}
    ],
    "edges": [
      {"from": "$a", "to": "$w1", "kind": "instrumental"},
      {"from": "$w1", "to": "$w2", "kind": "instrumental"}
    ]
  }
  EOF

  # Record stability re-reports (id=code pairs, e.g. w1=m g2=c):
  python3 add.py report w1=m w2=c

  # Mark a node updated (flipped) or edit its text/flags/report:
  python3 add.py update g3 --report m --updated "noticing X didn't follow" --add-flag constraint

  # Save calibration details:
  python3 add.py calibrate --phrase "tell the truth" --match "smooth, easy" --clash "tight chest, pause"

  # Manage open queue items:
  python3 add.py open --add "action: answer Slack first thing"
  python3 add.py open --remove 0

Add --dry-run to validate without writing chart.json.
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHART = ROOT / "chart" / "chart.json"

sys.path.insert(0, str(ROOT))
import render  # noqa: E402

PREFIX_FOR_TYPE = {
    "action": "a",
    "white": "w",
    "grey": "g",
    "basic_goal": "b",
    "attainment": "r",
    "injected": "i",
    "note": "t",
}
REPORT_MAP = {
    "m": "match",
    "match": "match",
    "c": "clash",
    "clash": "clash",
    "n": "neutral",
    "neutral": "neutral",
    "x": "mixed",
    "mixed": "mixed",
    "?": "unchecked",
    "unchecked": "unchecked",
}


def norm_report(val):
    key = (val or "unchecked").strip().lower()
    if key not in REPORT_MAP:
        raise ValueError(f"bad report code: {val!r} (use m/c/n/x/? or full name)")
    return REPORT_MAP[key]


def next_id(chart, node_type, pending_ids):
    prefix = PREFIX_FOR_TYPE[node_type]
    pat = re.compile(rf"^{re.escape(prefix)}(\d+)$")
    used = [n["id"] for n in chart["nodes"]] + list(pending_ids)
    nums = [int(m.group(1)) for nid in used if (m := pat.match(nid))]
    return f"{prefix}{(max(nums) if nums else 0) + 1}"


def save_chart(chart, dry_run=False):
    errs = render.check(chart)
    if errs:
        print("validation failed:\n  " + "\n  ".join(errs), file=sys.stderr)
        sys.exit(1)
    if dry_run:
        print("dry-run ok (not written)")
        return
    CHART.write_text(json.dumps(chart, indent=1, ensure_ascii=False) + "\n")


def cmd_batch(args, chart):
    today = args.date or dt.date.today().isoformat()
    raw = args.json if args.json else sys.stdin.read()
    payload = json.loads(raw)

    ref_map = {}
    added_ids = []
    for item in payload.get("nodes", []):
        ntype = item["type"]
        if ntype not in PREFIX_FOR_TYPE:
            raise ValueError(f"bad node type: {ntype!r}")
        nid = item.get("id") or next_id(chart, ntype, added_ids)
        if "ref" in item:
            ref_map[item["ref"]] = nid
        rep = norm_report(item.get("report", "unchecked"))
        node = {
            "id": nid,
            "type": ntype,
            "text": item["text"].strip(),
            "report": rep,
            "created": item.get("created", today),
            "session": item.get("session", today),
            "context": item.get("context", None),
            "flags": list(item.get("flags", [])),
            "updated": item.get("updated", None),
            "history": item.get("history", [{"date": today, "report": rep}]),
        }
        chart["nodes"].append(node)
        added_ids.append(nid)

    added_edges = 0
    for edge in payload.get("edges", []):
        src = ref_map.get(edge["from"], edge["from"])
        dst = ref_map.get(edge["to"], edge["to"])
        kind = edge.get("kind", "instrumental")
        chart["edges"].append({"from": src, "to": dst, "kind": kind})
        added_edges += 1

    for text in payload.get("open_add", []):
        if text not in chart["open"]:
            chart["open"].append(text)

    save_chart(chart, dry_run=args.dry_run)
    for nid in added_ids:
        node = next(n for n in chart["nodes"] if n["id"] == nid)
        print(f"+ [{nid}] ({node['type']}, {node['report']}): {node['text']}")
    if added_edges:
        print(f"+ {added_edges} edge(s)")


def cmd_report(args, chart):
    today = args.date or dt.date.today().isoformat()
    by_id = {n["id"]: n for n in chart["nodes"]}
    for pair in args.pairs:
        if "=" not in pair:
            raise ValueError(f"expected id=code, got {pair!r}")
        nid, code = pair.split("=", 1)
        if nid not in by_id:
            raise ValueError(f"unknown node id: {nid}")
        rep = norm_report(code)
        node = by_id[nid]
        old = node.get("report")
        node["report"] = rep
        node.setdefault("history", []).append({"date": today, "report": rep})
        print(f"~ [{nid}] {old} -> {rep}")
    save_chart(chart, dry_run=args.dry_run)


def cmd_update(args, chart):
    today = args.date or dt.date.today().isoformat()
    by_id = {n["id"]: n for n in chart["nodes"]}
    if args.id not in by_id:
        raise ValueError(f"unknown node id: {args.id}")
    node = by_id[args.id]
    if args.text is not None:
        node["text"] = args.text.strip()
    if args.report is not None:
        rep = norm_report(args.report)
        node["report"] = rep
        node.setdefault("history", []).append({"date": today, "report": rep})
    if args.context is not None:
        node["context"] = None if args.context == "" else args.context
    if args.updated is not None:
        node["updated"] = {"session": today, "by": args.updated}
    for flag in args.add_flag or []:
        if flag not in node.setdefault("flags", []):
            node["flags"].append(flag)
    for flag in args.remove_flag or []:
        if flag in node.get("flags", []):
            node["flags"].remove(flag)
    save_chart(chart, dry_run=args.dry_run)
    print(f"updated [{args.id}]: {render.label(node)}")


def cmd_calibrate(args, chart):
    today = args.date or dt.date.today().isoformat()
    cal = chart.setdefault("calibration", {})
    if args.phrase is not None:
        cal["intention_phrase"] = args.phrase
    if args.match is not None:
        cal["match_signals"] = [s.strip() for s in args.match.split(",") if s.strip()]
    if args.clash is not None:
        cal["clash_signals"] = [s.strip() for s in args.clash.split(",") if s.strip()]
    cal["calibrated_on"] = today
    save_chart(chart, dry_run=args.dry_run)
    print(f"calibration saved ({today}): {cal}")


def cmd_open(args, chart):
    q = chart.setdefault("open", [])
    for item in args.add or []:
        if item not in q:
            q.append(item)
    for idx in sorted(args.remove or [], reverse=True):
        if 0 <= idx < len(q):
            q.pop(idx)
    save_chart(chart, dry_run=args.dry_run)
    for i, item in enumerate(q):
        print(f"[{i}] {item}")


def main():
    p = argparse.ArgumentParser(description="Batch-edit chart/chart.json")
    p.add_argument("--dry-run", action="store_true", help="Validate without writing")
    p.add_argument("--date", help="Override YYYY-MM-DD date")
    sub = p.add_subparsers(dest="cmd", required=True)

    pb = sub.add_parser("batch", help="Add nodes and edges from JSON (stdin or --json)")
    pb.add_argument("--json", help="Inline JSON payload instead of stdin")
    pb.set_defaults(func=cmd_batch)

    pr = sub.add_parser("report", help="Record stability re-reports (id=code ...)")
    pr.add_argument("pairs", nargs="+", help="Pairs like w1=m g2=c")
    pr.set_defaults(func=cmd_report)

    pu = sub.add_parser("update", help="Update an existing node")
    pu.add_argument("id", help="Node id")
    pu.add_argument("--text", help="New text")
    pu.add_argument("--report", help="New report code (m/c/n/x/?)")
    pu.add_argument("--context", help="Context label (empty string clears)")
    pu.add_argument("--updated", help="Mark node flipped, with what preceded it")
    pu.add_argument("--add-flag", action="append", help="Add a flag")
    pu.add_argument("--remove-flag", action="append", help="Remove a flag")
    pu.set_defaults(func=cmd_update)

    pc = sub.add_parser("calibrate", help="Save calibration settings")
    pc.add_argument("--phrase", help="Working reporting intention phrase")
    pc.add_argument("--match", help="Comma-separated match signals")
    pc.add_argument("--clash", help="Comma-separated clash signals")
    pc.set_defaults(func=cmd_calibrate)

    po = sub.add_parser("open", help="Add or remove items in the open queue")
    po.add_argument("--add", action="append", help="Add an open item")
    po.add_argument("--remove", type=int, action="append", help="Remove item by 0-based index")
    po.set_defaults(func=cmd_open)

    args = p.parse_args()
    chart = render.load()
    args.func(args, chart)


if __name__ == "__main__":
    main()
