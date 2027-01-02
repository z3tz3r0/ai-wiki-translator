---
name: thwiki-review
description: Review a Thai Wikipedia draft before the owner publishes it. Runs mechanical wikitext checks, sends English and Thai section pairs to the independent wiki-reviewer agent, applies Thai style and manual-of-style fixes, and writes a short packet listing only what needs the owner's decision. Use after thwiki-translate, or on any Thai wikitext the owner wants checked.
---

# thwiki-review

Load `thwiki-rules` first. The packet you write does not replace the owner reading the diff
before publishing (thwiki-publish-prep shows it). It cuts the owner's reading to the spots
that need a decision.

## Inputs

From `thwiki-translate`: `<workdir>/<slug>.merged.wikitext`, the saved English wikitext, the
draft `<slug>.wikitext`, and `<slug>.plan.md` (which sections were translated).
Own draft mode has no plan and no CLI draft: the whole `<slug>.en.wikitext` and
`<slug>.merged.wikitext` are one pair.

## Steps

1. **Pair the translated sections.** For each section the plan inserted or replaced, write
   `<workdir>/review/<n>.en.wikitext` and `<n>.th.wikitext` with
   `python -X utf8 -I .claude/skills/thwiki-translate/scripts/outline.py <file> --extract "<heading>"`.
   Review only new text. Existing Thai text was already on the wiki.

2. **Mechanical checks**, per pair and once on the merged file:
   `python -X utf8 -I .claude/skills/thwiki-review/scripts/check_wikitext.py <th> --source <en>`
   On the merged file, run it without `--source` (the number check only makes sense per pair).
   It reports markup balance, named refs used but never defined, em dashes, en dashes outside ranges,
   Markdown leftovers, untranslated English lines, phrases from `ai_signs_th.txt`, numbers
   lost in translation, and the reference counts on each side.
   Then preview the merged file:
   `python -X utf8 -I .claude/skills/thwiki-rules/scripts/wiki.py render <merged> "<Thai title>"`
   It saves nothing and lists citation errors, red links and missing templates.

3. **Independent review.** One reviewer, given only the pair files: no plan, no notes, no opinion
   of your own, so it is not anchored on how the draft was made.
   On Linux: the `wiki-reviewer` agent. `codex-task` there wants a repo and a plan file, so it
   does not fit this review.
   Default on Windows (zero Claude quota, a model family different from the Gemini translator): copy the
   pairs to an ASCII-only directory (Thai paths get mangled in argv), write the body of
   `.claude/agents/wiki-reviewer.md` plus the pair list to a prompt file, and run
   `& ~/.claude/scripts/codex-delegate.ps1 -Prompt (Get-Content -Raw -Encoding utf8 <file>) -Task review -Effort high -Workdir <ascii dir> -TimeoutSec 1500`
   in the background. Tell it that BE years are correct and red links are expected.
   Fallback on Windows when codex is unavailable: the `wiki-reviewer` agent.
   Verify every finding against the pair files before applying it. Findings about text the
   plan left out on purpose (dropped hatnotes, a heading of a section appended to Thai) are
   not errors.

4. **Style pass** on the lines the checks or the reviewer flagged, not the whole text.
   Use `thai-humanizer` pattern sections 1 to 17 and `references/banned-words-th.md`, plus the
   style rules in `thwiki-rules`. Formal encyclopedic register. Never use thai-humanizer's
   personality section or its draft, "what still looks AI", final output format: they break
   neutrality. Never add a claim, never change meaning, never drop a `<ref>` or template.

5. **Apply** to `<slug>.merged.wikitext`:
   - mechanical fixes (markup, Markdown, curly quotes, era words, units) directly
   - reviewer MUST-FIX items when the fix is unambiguous
   - everything else goes to the packet
   A fix may narrow a sentence, drop it, or move a reference to the clause it supports. It may not
   add a name, date, example or explanation that the English does not have, even from the cited
   source. Corrections of English errors are listed for the owner.
   Then re-run check 2 on the merged file. It must show balance ok, no undefined named refs,
   no Markdown, no STRONG hits, no em dashes, no en dashes outside ranges (rephrase those as
   `references/style.md` says: owner decision A keeps en dashes only in ranges and pairs).

6. **Additions audit**, after the last fix and never before it, because fixing is where added
   facts get in. A fresh `wiki-reviewer` takes the final Thai one sentence at a time and names the
   English sentence it comes from. Give it only the two texts and the list of corrections the
   owner has seen. Any Thai claim with no English counterpart comes out. Run it again if that
   changes more than wording.

7. **Packet**: in the chat, at most about 40 lines. The owner reads and edits
   `<slug>.merged.wikitext` in Zed, so do not write a Markdown packet or review copy:
   - header: Thai title, mode, English title and revision id, sections changed, BLP yes or no,
     owner connected to the subject yes or no
   - **Decide**: at most five, the ones that change meaning or risk a revert. Settle smaller
     wording yourself. Items only the owner can settle (meaning doubts, terms, removed or contradicted
     Thai sentences from the plan), each one line with the merged-file line number
   - **Applied**: one line per change made in step 5
   - **Checks**: the final check_wikitext summary lines
   When the owner approves, hand off to `thwiki-publish-prep`.

8. **After the owner edits `<slug>.merged.wikitext`**, that file is the master copy. Back it up,
   and never rebuild it from section files or an older draft. Diff it against the last draft, run
   check 2, and report only real problems: a changed quotation, a claim now stronger than its
   source, broken markup. Leave the wording alone, and change the file only when the owner agrees.
