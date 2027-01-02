---
name: thwiki-translate
description: Bring an existing Thai Wikipedia article up to date or expand it from its English counterpart, using this repo's Gemini CLI or section-by-section agents for the translation and keeping the existing Thai text. Use for th.wiki suggested edits of type "update" or "expand", or when the owner names a Thai article to update from English, or to create a new Thai article from an English one. Also use when the owner asks to translate their own English draft (sandbox, user page or file) into Thai. Produces a merged wikitext draft and hands it to thwiki-review. Never edits Wikipedia.
---

# thwiki-translate

Load `thwiki-rules` first (`.claude/skills/thwiki-rules/SKILL.md`). This skill works inside
those limits: Gemini or section agents translate, you plan and assemble, the owner reviews and
publishes.

## Modes

| Mode | When | Status |
|---|---|---|
| update | Thai article exists, English is newer (Growth task `update`) | supported |
| expand | Thai article is a stub, English covers more (Growth task `expand`) | supported, same steps |
| new | no Thai article yet | supported: add `--source-title "<English title>"` (needs `--source-lang`). The owner picks the Thai title (`references/content.md` Titles). There is no Thai text to keep, so step 5 is a section list and step 6 adds only Thai categories, hatnote checks and the link check. Offer a redirect for the other common Thai name |
| section agents | the owner asks for agents per section, or the Gemini keys do not work and the owner agrees | supported: steps 1, 2, 4 and 5, then "Section agents" below instead of steps 3 and 6 |
| own draft | the owner wrote an English draft (sandbox, user page or file), no English article needed | supported: follow "Own draft" below instead of the numbered steps |
| Thai-only topic | no English article and no draft by the owner | not this skill |

## Token rules

- Never read the whole English article. Read outlines, then `--extract` only the sections you move.
- Read the whole Thai article you are editing when it is short (WP:CAREFUL asks for it). For a
  long one, read the sections you touch and their neighbours.
- Never read the `## Diff` part of `<slug>.review.md`: for an update it is a whole-article line diff, all noise. Read only the header above it.
- One plan, one owner approval. Do not iterate on wording here, that is `thwiki-review`.

## Steps

Workdir: `~/Documents/wiki-translations/<YYYY-MM-DD>/<slug>/`, the folder the CLI writes to.
`<slug>` is the Thai title with spaces turned into `-` (Thai characters kept).

1. **Rule freshness.** `python -X utf8 -I .claude/skills/thwiki-rules/scripts/check_sources.py`.
   Any `CHANGED` line: read only that diff link, tell the owner what changed, then continue.

2. **Pre-flight, no article text read.**
   - Wikidata MCP: the item for the Thai title. The biography-of-living-persons policy applies
     when P31 has Q5 (human) and either P569 (birth) is within the last 115 years with no P570
     (death), or P570 is within the last 2 years. Then tell the owner, keep every added
     sentence's reference, and add nothing contentious without an inline source.
   - Thai article via API (`prop=info&inprop=protection|talkid`, `prop=categories`):
     protected, in `หมวดหมู่:บทความคัดสรร` or `หมวดหมู่:บทความคุณภาพ`, or talk page edited in the
     last 30 days means careful mode: report it and ask before drafting (WP:CAREFUL).

3. **Start the translation in the background** (it takes minutes, Gemini quota, no Claude tokens):
   `PYTHONUTF8=1 uv run wiki-translate "<Thai title>" --source-lang en` with `run_in_background`.
   Do not pipe it through `tail` or similar: that hides the exit code. Without `PYTHONUTF8=1`
   Windows prints to a pipe in cp1252 and the CLI crashes on the Thai summary line after saving
   (`app/interfaces/cli/main.py:69`).
   Add `--glossary glossaries/<topic>.txt` when a topic glossary exists. The CLI lists the
   glossary terms each section contains in that section's prompt, so prose terms stay
   consistent (link targets come from th.wiki titles regardless). For a new topic, build the
   glossary first: Thai article titles of the concepts win, then the form most th.wiki
   articles use (search `totalhits`); terms with no settled Thai usage go to the owner.

4. **Outline both articles while it runs.**
   `python -X utf8 -I .claude/skills/thwiki-translate/scripts/outline.py th:<Thai title> en:<English title> --save <workdir>`
   Columns: section index, level, characters, `<ref>` count, latest year outside references.
   Note both revision ids from the header lines: the English one goes in the edit summary.

5. **Merge plan.** Write `<workdir>/<slug>.plan.md`, a short table:
   - each English section: covered by which Thai section, missing, or Thai outdated (year lags)
   - each Thai section: keep, extend, or replace (with the reason)
   Rules: keep every sourced Thai sentence. Where English has newer sourced facts that
   contradict Thai, add the newer fact and list the old sentence for the owner, never delete it
   silently. A removal the owner approves goes to a talk-page note (WP:CAREFUL). Skip sections
   that would add no value for Thai readers, and say which ones you skipped and why.
   Show the plan to the owner and wait for approval.

6. **Assemble.** When the CLI finishes, read the `<slug>.review.md` header (stop at `## Diff`)
   and the `WARNING` lines of the run log (key pool rests, `references were dropped`,
   `reference markers were not restored`). Gate `rejected_source`: stop and report the reasons.
   Otherwise outline the draft: `outline.py <workdir>/<slug>.wikitext`. Its sections follow the
   English order, so English section N maps to draft section N.
   Build `<workdir>/<slug>.merged.wikitext` from the saved current Thai wikitext, inserting or
   replacing whole sections with blocks from `outline.py <draft> --extract "<draft heading>"`.
   Move blocks, do not rewrite prose here. Keep the Thai article's existing infobox, categories,
   interlanguage and maintenance templates unless the plan says otherwise. Remove a maintenance
   template (such as the update notice) only when the plan covers what it asked for.
   After moving: every `<ref name=x/>` reuse needs its definition in the merged file. When the
   definition sits in a skipped section, or the LLM dropped its marker, put the full `<ref>`
   from the draft (else from the English wikitext) at the first reuse. Drop a `{{Main}}`,
   `{{Further}}` or `{{See also}}` hatnote whose target is missing on th.wiki.
   Link check: list link targets in the moved text that are missing on th.wiki (API
   `prop=info`, 50 titles a call) for the review packet.

7. **Hand off** to `thwiki-review` with the merged file, the saved English wikitext, and the
   plan. Record the English revision id, the Thai revision id the merged file was built on, and
   the model version for `thwiki-publish-prep`.

## Unsourced claims (all modes)

Do not put new citation-needed tags in a draft unless the owner asks for them. List each claim
with no source in the chat, with a keep or cut suggestion and the reason. Carry over a tag the
English article has only when the owner keeps the claim.

## Section agents

The owner's method. Each step writes a file in the workdir that the next one reads.

- Every agent prompt sets a tool-call limit (25 was enough for translators, editors and a
  recheck), allows one attempt per address, bans sleeping, and says to save partial results
  early. Running workflow agents take no messages, and stopping one loses its unsaved work.
- Do not hold finished work for the slowest agent. Draft the headings while the source checks
  run and show them with the decisions so far. Translate each section as soon as its own sources
  are checked and the owner has approved the headings.

1. **Terms first.** Settle the Thai terms and name spellings before anyone translates: existing
   th.wiki titles, then the Royal Society and Thai specialist sources, then th.wiki usage. Save
   them as one term sheet with the evidence, and mark the ones with no Thai source.
2. **Headings file.** The whole article skeleton with every heading translated (heading rule in
   `references/style.md` of `thwiki-rules`), hatnotes, categories and end sections. Show the
   headings to the owner before translating.
3. **References.** Per section, open the English article's sources and check that they support the
   sentence, because English articles carry wrong years, misquotations and misread sources. A
   second agent reopens what the first one found. Mark a source seen only in search snippets,
   give no page number nobody saw, and list it for the owner to borrow. Keep the definitions in
   `work/th/*.refs.wikitext` and cite by name, so the prose stays readable.
4. **Per section**: one translator, then a separate Thai editor who reads the Thai before the
   English. Each section has its own file, `work/th/<name>.wikitext`, so no two agents write to
   the same one.
5. **Assemble** (the script's docstring gives the skeleton markers):
   `python -X utf8 -I .claude/skills/thwiki-translate/scripts/assemble_sections.py <workdir>/work <workdir>/<slug>.merged.wikitext`
   It writes nothing when a section or reference is missing, and needs `--force` to replace a
   file. Use `--force` only before the owner has opened the draft. Edit once for consistency
   across sections, then hand off to `thwiki-review` with the model that translated.

Report the English errors found and what the Thai does about each one.

## Own draft

No wiki community has checked this English text, so its claims and citations get checked here.

1. Do step 1 (rule freshness), then settle the connection question in `thwiki-rules`
   ("Connected to the subject"). Ask whether the owner wrote the English themselves: translating
   an AI-written draft is still an AI-written new article, which is banned.
2. Read the draft wikitext (API, with its revision id) and save it as `<workdir>/<slug>.en.wikitext`.
   Record the page and revision id. The owner picks the Thai title.
3. Open every cited source and check that it supports the sentence it is attached to. Fix wrong
   titles, dates and dead links. Leave an unsupported claim out of the Thai and list it for the
   owner. A source that could not be opened is listed as unchecked.
4. Translate the draft yourself into `<workdir>/<slug>.merged.wikitext`, following
   `references/style.md` in `thwiki-rules`, including its section measured against บทความคัดสรร.
   Use th.wiki's own templates and check that link targets exist. Add no fact the draft does not
   have: when research finds something new, the owner writes that sentence first.
5. Always hand off to `thwiki-review`, then `thwiki-publish-prep`, with the draft's page and
   revision id, the revision id of the page being replaced, and the model that translated.
