# Brief (the contract for every later stage)

Back to [SKILL.md](../SKILL.md). Read when writing, rewriting, or feeding the brief to a prompt or check.

## Contents (all required)

| Section | Holds |
|---|---|
| Source | ad type, style, what made it work |
| Cast per role | one named person per role (identity card: hair, skin tone, clothes, seat, role, feeling); background people too |
| Set + palette | the place, colours, light; written seat map for people ads |
| Product | name, shape sentence, which photos are views of the ONE product |
| Goal / platform / length | |
| Dialogue track | each line: start-end time, speaker, ON or OFF screen. A line may start before its speaker appears and cross a cut. Never one line per shot |
| Per-shot rows | what happens, **keep / change / never**, size (shot size, angle, lens), tone/feeling, lines in its window |
| Voice parts | the teardown marks which source parts carry a voice (measured speech, set by code). A REMADE voice part gets its source clip, with its audio, as a voice reference, so the new clip speaks the brief's line in that voice. No separate voiceover, TTS or sound-effect track |
| Never list | content the merchant excluded; no added text, captions, logos, labels, numbers or watermarks; the product keeps its own printed design (see P5 and storyboard.md Rules) |

## Rules

- **Each @Name is distinct and descriptive** (a person is a role plus look, a product is its real name), never numbered placeholders like Product1 or Person2. Write the short visual description where the name is defined, so the video model can tell references apart.
- **The agent decides which catalog product fills a hero slot.** Code only supplies the open hero rows and the organization's catalog facts (id, name, description, photo state); it never auto-fills a hero by word match.
- **A ready-ad run's needs come from the teardown's §9 entities.** One merchant row per need kind (all packs of a kind in one row, each @Name kept underneath), filled from the catalog first. The ad's person is kept unless the teardown marks it generate; everything else is "we make it". The needs writer's questions stay open, never required: ask only what cannot be found, once. No placeholder row and no fixed "which product goes in your video?" question.
- **Prominence is the teardown's judgment.** Every entity in §9 carries `prominence`: `hero` (every product the ad sells and the camera features; an ad may feature several, so there may be several heroes), `supporting` (used or worn on screen, not sold), or `background` (set dressing). Every hero product becomes a merchant need; only supporting and background entities are made by Yobo, unless the merchant keeps them. Never assume a single hero.
- **A template teardown (house org) never coins a merchant entity.** There is no merchant yet: each hero slot is one of the merchant's products (one or many). No "proposed replacement" or "merchant product" entity is written beside the ad's heroes.
- **Every need row offers Keep / Ignore** (product, person, prop, place), on the web Needs tab and through the agent's tool, both on the same API. Ignore = Yobo makes it or leaves it out; the run never waits on an ignored row.
- **Code never hides or filters entities on its own.** A misread is fixed in the teardown role or by the owner (`entities_set`), and measured by the entity eval set (re-run it after any teardown prompt or model change).
- **Each scene carries timed lines ("a–b s: what happens"), editable by the merchant.** They feed the storyboard sheet and the video prompt; a line is never written only into the video prompt.
- **The Product line's shape sentence comes from the approved product sheet, read once at sheet approval.** It holds pack type, material, colour, label text, what is inside, and real size if known. The brief carries it word for word, and so does every storyboard and video prompt. A brief written from the product's name alone guesses the vessel.
- **Cast follows the source, except an element a type rule requires in a shot.** A screens ad with no people gets one pair of hands only (no face or body) holding the phone; the brief lists it under Cast, and Never never forbids it.
- **The product is described only as its approved sheet shows it** (principle P5 in `../SKILL.md`).
- **The teardown works from the measured shot-list text, never the video.** The teardown agent does not open the source video. A failed fetch of the source link never shows in the brief, so judge a brief by its content, not by its source link.
- **Per-shot slice** = that shot's row + the brief's tone, set, colours, light, people and never list. The slice, not the
  whole brief, feeds (1) the storyboard prompt, (2) the video prompt, (3) the AI review of that shot. A brief that
  reaches only text steps steers nothing.
- The brief is drafted right after the reading, but the merchant's direction and answers come later. **Rewrite the
  remix section after the answers**: stamp it with the inputs it used; rewrite only when they change.
- Version the saved brief with the rules it was written under; a brief from older rules is never reused.
- Placeholders ("merchant to fill") never reach a model: fill from answers or drop before any paid request.
- A check needs a field the brief lacks (beat window, per-scene line)? Add the field to the brief. Checks never invent targets.
- The brief writer's input carries the teardown §1–7 (or a filled §8 draft). Output that asks for input or lacks §8 content is a failed step: retry once, then give the run's owner the fact. It is never stored as the brief and never becomes a code-written line to the merchant. Beats re-run after any brief change, before a storyboard starts.
- Ad notes (per source ad) and product notes (per merchant product) are saved after every remix and loaded into the
  brief next time. Ad- and product-specific detail lives only there, never in generic rules.
- A rule change to a writer that rewrites an ad for a merchant (brief, beats, needs, storyboard, video prompt) is a world-agnostic principle: no brand, product, food or object names in the rule, and examples only as three or more different pairs. Prove it with a cross-world matrix on real variables (several source-world to merchant-world pairs plus one same-world control), never one case. A row passes when no source-world prop is left, the actions are kept, and there is one product name and one person description.
- Keep the ad's idea; colour and variant shots follow the merchant's variants, asked once if missing (R33).

## Checks on the brief

- Checks on the brief writer's answer: the product description section is required. It may be one product line, a products line (inline or as a list), or one heading per product. A missing description is filled from the picked products' names and logged; the job never fails for it.
