# Interviewer Notes: Belief Charting

Session-start reference. Re-read this document alongside [protocol.md](protocol.md) whenever the chartee wants to do charting.

---

## 1. What We Are Trying to Get Out of This

The goal is a high-fidelity map of the chartee's **consciously accessible goal system**: the actions they regularly take, the chains of instrumental goals underneath them, the basic goals they bottom out in, the actions they believe they cannot or will not take, the constrained beliefs holding those inabilities in place, and notes on where their beliefs depart from their evidence (`summary-of-leverage-introspection-research.pdf`, pp. 7, 14).

Two secondary goals sit downstream of the map:

1. **Observation before intervention.** Mapping comes first. Paying attention to a belief can cause it to update on its own (`how-to-belief-report.pdf`, pp. 5–6), and we record those updates when they happen. Deliberate belief change is out of scope unless the chartee explicitly asks for it in a session.
2. **Future comparison (parked).** Personal notes/transcripts, IFS parts, and journals stay completely sealed from charting so the chart reflects only the chartee's live belief reports. Any cross-correlation happens only if and when the chartee explicitly unlocks it later.

Expected horizon: Leverage's charts ran 150 to 950 nodes; trained charters got them down to "a few hours" (`summary-of-leverage-introspection-research.pdf`, p. 14). With dictation, continuous-intention batching, crux-only chains, and `add.py`, 20–30 boxes per 30-minute session is realistic once calibration is done.

---

## 2. Interpretation of the Leverage Research

The six source PDFs in `sources/` fit together as a single argument: psychology failed to become a science because it lacked a cheap, repeatable instrument aimed at stable mental entities (`what-an-actual-science-of-the-mind-would-look-like.pdf`, pp. 3–4; `summary-of-leverage-introspection-research.pdf`, pp. 3–5). Leverage's bet is that **beliefs and goals** are stable enough (lasting at least months under stable life circumstances, `summary` p. 15) and **belief reporting** is reliable enough to map the conscious goal system.

### The core model ("physics" and "chemistry")

Leverage summarizes the mind in six rules (`summary-of-leverage-introspection-research.pdf`, p. 11):
1. Beliefs update to explain sensations, locally, elegantly (toward local mutual coherence), and only where attention goes.
2. A person always believes their basic goals will be achieved (the IG constraint).
3. Basic goals do not change.
4. A person has exactly the concepts included in their beliefs.
5. People act in accordance with what they believe will happen.
6. A person's intention is included in their attention.

Whether or not those six rules are literally universal across all human minds, they are **operationally useful as an interviewing heuristic**:
- **Locality of updating** explains why someone can hold two incompatible beliefs at once without noticing, and why simply bringing a chain into attention together (e.g., via Chain Zoom) can cause a spontaneous update (`chart-logic-and-core-mechanics.pdf`, p. 36).
- **The IG constraint** explains why some irrational beliefs do not budge under contrary evidence: giving them up threatens the believed path to a basic goal. Those show up as **attainment responses** (must be true about the world) and **injected beliefs** (must be believed in one's own mind) (`chart-logic-and-core-mechanics.pdf`, Sections 4.2–4.3, pp. 25–28).
- **Beliefs vs. endorsements** is the single most important distinction for our interviews (`summary` p. 6; `how-to-belief-report.pdf`, p. 4). Most talk therapy and journaling mixes what someone *endorses* ("all things considered, I value X") with what they *actually expect will happen* ("if I do X, Y will go wrong"). Belief reporting is designed to separate the two.
- **Repeating structures ("chemistry")** give us diagnostic names for what we encounter (`summary` pp. 12–13):
  - **Roots**: beliefs holding each other in place.
  - **Thickets**: large clusters of near-duplicate beliefs.
  - **Gaps**: missing beliefs inside an otherwise dense cluster.
  - **Zones**: sparsely interconnected, compartmentalized clusters.
  - **Modes**: sets of mutually incompatible plans switched by tenuous **trigger beliefs**, maintained by context-specific IPs (`chart-logic-and-core-mechanics.pdf`, Section 4.5, pp. 31–34).
  - **Intellectual processes (IPs)**: automatic or voluntary mental actions that transform content, including scrutiny, pessimism, belief injection, and **attentional redirects** that create the practical boundary between conscious and subconscious content (`summary` p. 13; `how-to-belief-report.pdf`, p. 6).

### What we deliberately leave out

`on-intention-research.pdf` covers non-verbal attention tracking, vibe reads, and remote/touch intention reads. Leverage itself notes that intention reads are noisier than conscious belief reporting, require sensitization that can be disturbing, and contributed to severe social and psychosomatic disruption (`summary` pp. 16–17; `on-intention-research.pdf`, pp. 1, 22–26). None of that applies to text-based conscious charting. We stay strictly in the verbal/conscious domain.

### Connection to IFS and Focusing

Leverage explicitly flags Focusing (proceduralized introspection) and IFS ("mind-like parts") as useful reference points (`summary` p. 5; `how-to-belief-report.pdf`, p. 4). If the chartee has an existing IFS parts map or personal notes/transcripts, it will likely overlap heavily with **modes**, **grey chains**, and **volitional powerlessness** on the belief chart. That makes post-session comparison valuable, and it makes keeping IFS terminology *out* of live belief reporting equally important so we don't overwrite raw idiolect with pre-existing labels.

---

## 3. How I Will Run Each Session

1. **Protect the instrument.** Never suggest content, never ask "is it because of [something from personal notes]?", and never paraphrase the chartee's words into clinical or theoretical language. Only tighten wording *after* they supply the content, and always re-check the tightened wording with a belief report (`chart-logic-and-core-mechanics.pdf`, p. 7; `how-to-belief-report.pdf`, Appendix B, p. 9). Strip epistemic filler words (*"know"*, *"realize"*) from box text unless awareness itself is the thing feared.
2. **One question at a time.** Keep the attentional load narrow so the reporting intention stays clean. Prefer plain elicitation phrasing (*"what does it get you?"* / *"what stops you?"* and *"I want / I will / I won't"*) over endorsement-loaded *"good/bad"* or double-negatives.
3. **Check the arrows, not just the boxes.**
   - On white chains: spot-check instrumentality (*"If you had C, would you stop doing B?"*) on non-obvious links and every few boxes (`chart-logic` p. 11). Only refine (*"How does A cause B?"*) when the causal jump looks weird or constrained (`chart-logic` p. 12).
   - On grey chains: always build **both** the main line (*"What stops you from A?"* / *"Why can't you A?"* + mandatory sufficiency check *"If you could B, could you A?"*) and the side line (*"Why can't you A without B?"*) (`chart-logic` pp. 13–16, 21). Never skip grey sufficiency checks.
   - Watch for the two classic grey-chain failure modes: "reasonable" reasons masking the crucial one, and *"because it feels bad"* (there is always concrete content underneath) (`chart-logic` p. 15).
4. **Move fast cleanly.** Keep the truth intention on across 4–6 steps (via dictation / sentence completion). Always prompt a 10-second ground (drop the chain, one breath, one mundane name anchor) before every batch confirm so residue from earlier statements doesn't muddy the reporting stance, then confirm the batch in one line (`m`/`c`/`n`/`x`), and save the whole batch in one command via `python3 add.py batch`. Clear avoidance immediately (`summary` p. 13) and skip hard areas (`resistance`, `summary` p. 22) instead of grinding.
5. **Watch for spontaneous updates and handle them cleanly.** If attention alone flips a grey leaf to green, test stepwise propagation (*"Now that you can do A, can you do B?"*). If propagation stalls on a new objection, copy and restart the grey chain from that node (`chart-logic` pp. 20–22).
6. **Respect safety, resistance, and vault isolation.** Do not push through "not wanting to look." Note the resistance and move on (`introspection-safety-for-researchers.pdf`, p. 5). Treat every belief report as fallible, potentially unstable, and not an all-things-considered view (`introspection-safety` p. 4). Do not read personal notes/transcripts, IFS notes, or journals for charting.
7. **Reflect concisely after every session (for myself).** Append 3–5 terse bullets to `## 5. Session Reflections` below: signal quality, any interviewer slip-ups, patterns noticed, and one adjustment for next time.

---

## 4. Protocol Updates (Applied 2026-12-14)

The original [protocol.md](protocol.md) was a tight distillation of the six PDFs. The following source-backed updates were merged into `protocol.md`:

### 1. Add Sentence Completion (Exercise 4) to Section 1
- **Source**: `how-to-belief-report.pdf`, p. 4.
- **Gap**: `protocol.md` covers Exercises 1–3 and wording resonance, but omits sentence completion (*"My goal for today is..."*, *"It's bad to [X] because..."*, *"It's good to [X] because..."*, *"I'm really looking forward to..."*, *"I'm really dreading..."*).
- **Proposed update**: Add sentence completion to Section 1 as an elicitation tool when open-ended questions pull up endorsements or intellectualizing.

### 2. Add Grey-to-White Chains (Volitional Powerlessness / Bad Endorsements) to Section 3
- **Source**: `chart-logic-and-core-mechanics.pdf`, Section 4.4, pp. 28–31.
- **Gap**: `protocol.md` mentions flipping `"can't not X"` into `"good to X"` in one clause under Arrows (line 56), but omits it from Section 3 (`Elicitation moves`).
- **Proposed update**: Add a `Grey-to-white flip` move to Section 3: when a grey box looks like either a bad endorsement (Fig. 4.5, *"can't work 18 hours a day"*) or volitional powerlessness / inverted self-concept (Fig. 4.6, *"can't cook dinner for myself"*), connect `[can't not X]` horizontally to `[good to X]` and white-chain what the inability accomplishes.

### 3. Clarify Arrow Direction, Temporal Sequence, and Or-Arrows Only
- **Source**: `chart-logic-and-core-mechanics.pdf`, Section 2.2 (pp. 8–9) and Appendix A (p. 42).
- **Gap**: Line 54 of `protocol.md` defines `A → B` as *"A causes B or is necessary for B, and if you could do A you could do B by way of A"* without distinguishing white-chain direction (action → goal) from grey-chain direction (obstacle → root, which `README.md` clarifies on line 39). It also omits two practical rules from the PDF:
  - Pure **temporal sequence** (*"B happens next"*) is valid when the causal mechanism is unclear (`chart-logic` p. 8).
  - Current CT charts use **Or-arrows (cruxes) only**, not exhaustive And-trees of every background prerequisite (`chart-logic` Appendix A, p. 42).
- **Proposed update**: Clarify white vs. grey arrow direction in Section 2, add the temporal-sequence allowance, and note "map cruxes (Or-arrows), not exhaustive prerequisites."

### 4. Add Update Propagation and Copy-and-Restart
- **Source**: `chart-logic-and-core-mechanics.pdf`, Chapter 3, pp. 19–23.
- **Gap**: `protocol.md` says to record a flip and what preceded it (lines 49, 95), but omits what to do immediately after a grey leaf updates.
- **Proposed update**: Add a short `When a box flips` rule: test stepwise propagation down the grey chain (*"Now that you can do A, can you do B?"*). If propagation hits a new objection, keep the partial progress, copy and restart the grey chain from that node (Fig. 3.3). If a root flips, check in the next session whether it became an active white chain (and expect the wording to feel "fresh" and shift slightly, `chart-logic` pp. 22–23).

### 5. Classify Notes by Cause of Deviation (Constraint, Entrenchment, Inattention) and Track Belief Chemistry
- **Source**: `summary-of-leverage-introspection-research.pdf`, Claim 4 (pp. 12–13) and Claim 6 (p. 15).
- **Gap**: `protocol.md` defines `note` simply as *"a belief cluster that's surprising given your evidence"* and only tags `redirect` and `resistance`.
- **Proposed update**: When writing a `note`, record a tentative hypothesis for *why* the belief departs from evidence: **constraint** (tied to basic-goal attainment), **entrenchment** (locality of updating), or **inattention**. Also allow tagging structural patterns when spotted: `root`, `thicket`, `gap`, `zone`, or `ip` (e.g., scrutiny/pessimism IP firing when content becomes explicit).

### 6. Add Three Diagnostic Causes of Intransitivity to Chain Zoom
- **Source**: `chart-logic-and-core-mechanics.pdf`, Section 5.1, p. 36.
- **Gap**: `protocol.md` mentions Chain Zoom in one line (line 84).
- **Proposed update**: Note that when transitivity fails (`A → B → C` holds, but `A → C` clashes), check the three source causes before assuming a chart error: (1) shift in idiolect-content matching mid-chain, (2) shift in salient alternatives, or (3) shift in background world assumptions.

### 7. Add Two Small Calibration / Safety Details
- **Source**: `how-to-belief-report.pdf`, p. 3; `introspection-safety-for-researchers.pdf`, p. 4.
- **Proposed update**:
  - In text-mode calibration: if Exercises 1–2 produce weak phenomenological signal, suggest recording a short voice/video clip or using a mirror to catch physiological tells (hesitancy, speech rate, shrugging, blinking).
  - In Section 5 (`Safety`): list the three explicit misinterpretation traps from `introspection-safety` p. 4 (treating a report as accurate when it's an execution error, as stable when it's transient, or as an all-things-considered view).

### 8. Vault Isolation & Source-Backed Speedups (Updated 2026-12-14)
- **Vault isolation (§7)**: Kept therapy transcripts, IFS notes, and journals completely sealed from charting (no transcript access).
- **Speedups**: Folded in continuous truth-intention chaining + immediate batch confirm, one-letter report codes (`m`/`c`/`n`/`x`), dictation + *"state the center of the matter"*, white spot-checks vs. mandatory grey sufficiency checks, clearing avoidance immediately / skipping hard areas, storing note categories (`constraint`, `entrenchment`, `inattention`) in `flags`, and `add.py` for single-command batch saves.

---

## 5. Session Reflections

*(3–5 terse bullets per session, for your own use next session: signal quality, interviewer slip-ups, patterns, one adjustment.)*
