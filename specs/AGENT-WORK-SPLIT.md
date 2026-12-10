# D9 Modular Generator — Agent Work Split

Locked Dec 6, 2026 (Deezil's direction): the full-functionality generator is
bigger than one agent. Four agents, four lanes, ONE spec
(`MODULAR-ENGINE-v2.md`), ONE manifest format, ONE canvas (1254×1254 native).

## The lanes

### Chat (ChatGPT) — ASSET PRODUCTION
Owns: generating every part variant as edits of the template bases
(hair back/front, brows, eyes, noses, lips, facial hair, expressions,
overlays), hard-clip extraction inputs, swap-matrix source images.
Why: its image generator is already in this loop and proven tonight —
pilot parts, stack proof, tone proof all came from Chat.
Delivers: zips with sources, deltas, masks, composites, contact sheets.
Does NOT: change engine code, change the spec, mark anything APPROVED.

### Claude Duet — ENGINE CORE
Owns: `part_extract.py`, `part_compositor.py`, manifest v2 handling,
global adjustments (skin tones 1–6 with brows/lashes/lips EXCLUDED from
the skin mask, 12 hair colors), QA harness, tests, repo integration,
live `render(config)` preview service core.
Why: sustained multi-file code work against the existing repo is its lane.
Delivers: code + passing tests + a runnable render endpoint/CLI.
Does NOT: generate art assets, redesign the part taxonomy.

### Gemini — STUDIO FRONT-END + INDEPENDENT CODE REVIEW
Owns: the customer studio UI (part pickers wired to the render config
JSON, live preview pane, Words lettering controls, backgrounds, price
logic), and a second-pass review of Claude Duet's engine code (edge cases,
mask/feather math, performance of the preview path).
Why: fresh eyes on code it didn't write + a whole UI surface that would
otherwise queue behind the engine work.
Delivers: studio UI code against the SAME config JSON schema; review
notes filed against specific files/lines.
Does NOT: invent its own config format — the schema is the contract.

### Muse / StarSeed (this agent) — SPEC, ORCHESTRATION, QA GATE
Owns: `MODULAR-ENGINE-v2.md` and this split, the asset make-lists,
intake audits of every delivery (visual seam checks, tone checks,
registration/purity numbers), sequencing, and the APPROVED gate.
Why: one checker with the full picture; Deezil approves on Muse's
verified report, not on any producer's claim.
Delivers: pass/fail verdicts with evidence, next-work briefs per agent.
Does NOT: mass-generate assets or write the production engine solo.

## Handoff rules (all agents)

1. The spec and manifest schema are the contract. If an agent thinks the
   contract is wrong, it says so and waits — it does not fork it.
   (Lesson of the 1600→1254 canvas fight: spec changed once, centrally,
   then every delivery matched.)
2. Every delivery is a zip/folder with: sources, outputs, a report
   (numbers, not adjectives), and visual proof (composites/contact
   sheets) for anything visual. Deliveries go to the shared Google
   Drive folder "D9 Expressions — Modular Generator"
   (https://drive.google.com/drive/folders/1Hn8ouHQHsktPRvwnZGCMtIv6kjRt_IOM):
   Chat → `01 Deliveries - Chat (Assets)`, Claude Duet → `02 Deliveries - Claude Duet (Engine)`, Gemini → `03 Deliveries - Gemini (Studio)`.
   Specs live in `00 Specs and Briefs`. Only Muse promotes files to
   `04 Approved Pool`. After uploading, the delivering agent emails
   theincomparable@muse.ai, subject `[D9] [<agent>] <template>
   <batch>` — email is the notification, Drive is the storage.
3. Nothing is APPROVED until Muse's visual QA passes it and Deezil
   gives the word. Producers mark their own work CANDIDATE at best.
4. Producers never grade their own homework: Chat's assets are QA'd by
   Muse; Claude Duet's engine renders are QA'd by Muse; Gemini reviews
   Claude's code; Muse's spec changes are visible to all three.
5. One fix per round, named plainly (e.g. "brows out of skin mask"),
   re-proven with the same test that caught it.

## Sequence from here

1. Chat: fix brows/lashes out of skin mask → re-prove tones 1/6 →
   then full 3D woman library (hair first).
2. Claude: harden extract/compositor from the pilot code in
   `intake/hard-clip/` into the production engine + tests; build the
   render(config) service.
3. Gemini: studio UI skeleton wired to the config schema using the
   pilot parts as placeholder data; code review of Claude's engine
   once it lands.
4. Muse: QA each delivery as it lands; maintain the make-list so the
   ~349-asset count stays the single source of truth.
