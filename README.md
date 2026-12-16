# Belief chart

Daily 30-minute interviews that build a chart of the chartee's consciously accessible goal system, using Leverage's belief reporting and charting methods.

Start a session: type `/belief-chart` in Claude Code from the vault root.

| Path | What |
|---|---|
| `protocol.md` | The method: belief reporting, chart elements, elicitation moves, interviewer rules, safety, session shape |
| `interviewer-notes.md` | Session-start interviewer notes, source synthesis, and concise end-of-session self-reflections |
| `chart/chart.json` | The chart itself, the only source of truth |
| `chart/chart.canvas` | Rendered view; open in Obsidian. Regenerated after each session |
| `sessions/YYYY-MM-DD.md` | One log per session: what was asked, reports, flips, open threads |
| `add.py` | Batch-add nodes/edges, log re-reports, flips, calibration, and open items |
| `render.py` | `python3 render.py` writes the canvas; `--outline` prints chains; `--open` prints the open queue; `--check` validates |
| `visualize.py` | `python3 visualize.py` writes Leverage-style `chart/chart.svg` and zoomable `chart/chart.html` |
| `sources/` | The six Leverage / Paradigm PDFs the protocol is drawn from |

## chart.json

```json
{
  "nodes": [
    {"id": "w12", "type": "white", "text": "have my teammate see the work is solid",
     "report": "match", "created": "2026-12-15", "session": "2026-12-15",
     "context": null, "flags": [], "updated": null,
     "history": [{"date": "2026-12-15", "report": "match"}]}
  ],
  "edges": [{"from": "a3", "to": "w12", "kind": "instrumental"}],
  "open": ["free-text threads to return to"],
  "calibration": {"intention_phrase": "tell the truth", "match_signals": [], "clash_signals": [], "calibrated_on": null}
}
```

- `type`: `action`, `white`, `grey`, `basic_goal`, `attainment`, `injected`, `note`
- `report`: `match`, `clash`, `neutral`, `mixed`, `unchecked`
- `kind`: `instrumental` (A → B, A serves or is required for B), `sideline` ("B without A" → B in a grey chain), `analytic` (a belief forcing a plan or inability), `annotates` (note → box)
- `updated`: `{"session": date, "by": what preceded the flip}` when a grey box flips during a session
- `flags`: free tags such as `redirect` (possible attentional redirect) or `resistance` (left alone on purpose)
- Ids: `a` actions, `w` white, `g` grey, `b` basic goals, `r` attainment, `i` injected, `t` notes, numbered in order created. Never reuse an id.

Grey chain arrows point *down toward the root*: if you can't go to the movies because you can't eat popcorn, the edge is `eat popcorn → go to the movies`.

## Parked

A revealed map inferred from personal notes/transcripts and journaling. Parked in favor of the live interviews. If it's ever built, keep it sealed from the interviews until a comparison is chosen on purpose, so the stated chart stays the chartee's own reports.
