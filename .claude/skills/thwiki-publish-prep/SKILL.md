---
name: thwiki-publish-prep
description: Stage a reviewed Thai Wikipedia edit in the owner's Chrome for the owner to publish. Writes the attribution and LLM-disclosure edit summary, pastes the approved wikitext into the th.wikipedia.org edit form, opens the diff, and stops before saving. Then offers the talk-page translation notice and logs the edit. Use after thwiki-review, when the owner has approved the review packet.
---

# thwiki-publish-prep

Load `thwiki-rules` first. Hard limits for this skill:

- **Never save.** Never click `wpSave`, never call the edit API, never use a bot. The owner
  reads the diff and presses เผยแพร่ (publish) themselves.
- Never revert a revert. If the edit was undone, open the talk page and report, do not redo it.
- Start only when the owner has said the review packet is approved.

Browser: the `chrome-kittipan` MCP (the owner's logged-in Chrome on CDP port 9223,
started with `cdp-chrome kittipan`).

## 1. Edit summary (one line, Thai)

Fill in, keep it under one line, never vague (วิธีใช้:ความย่อการแก้ไข):

| Edit | Summary |
|---|---|
| whole article translated | `การแก้ไขนี้เป็นการแปลบทความวิกิพีเดียภาษาอังกฤษ [[:en:{EN}]] รุ่น {EN_REVID}; เครดิตดูที่หน้าประวัติ · ใช้ {TOOLS} ช่วยแปล ตรวจทานโดยผู้แก้ไข` |
| some sections translated (update, expand) | `ปรับปรุงเนื้อหา โดยบางส่วนแปลจากบทความวิกิพีเดียภาษาอังกฤษ [[:en:{EN}]] รุ่น {EN_REVID}; เครดิตดูที่หน้าประวัติ · ใช้ {TOOLS} ช่วยแปล ตรวจทานโดยผู้แก้ไข` |
| owner's own draft translated | `แปลจากร่างภาษาอังกฤษของผู้แก้ไขเอง (รุ่น {DRAFT_REVID} ของ [[{DRAFT_PAGE}]]) · ใช้ {MODEL} ช่วยแปล ตรวจทานโดยผู้แก้ไข` |

Owner connected to the subject: add ` · ผู้แก้ไขมีส่วนเกี่ยวข้องกับหัวข้อนี้ (ผลประโยชน์ทับซ้อน)` to any row.

`{TOOLS}` names what did the translating, and nothing that did not run. For the CLI:
`Gemini ({MODEL}) และ MinT`, with the model it ran with (`gemini-flash-lite-latest` unless the
owner pinned one). For section agents: the model alone, such as `Claude Opus 5.6`. `{MODEL}` in an
own draft is the model that translated it.
The first row is the wording วิกิพีเดีย:การแปลภาษา recommends, plus the revision id and the
LLM disclosure วิกิพีเดีย:แบบจำลองภาษาขนาดใหญ่ asks for ("ควรระบุ").

**Before staging, get the owner's OK on the summary.** Quote the exact text in chat, not a
description of it. Say that it is public, that it cannot be edited after saving, and that it names
the AI model (and the connection, when there is one). If the owner does not want the disclosure,
do not stage the edit and do not quietly drop it.

## 2. Stage the edit (no article text printed into the conversation)

1. Open `https://th.wikipedia.org/w/index.php?title=<Thai title>&action=edit` in a new tab, so the
   owner's open tabs stay as they are.
2. `evaluate_script`: return `wgUserName`, `wgPageName` and `wgCurRevisionId` from `mw.config`.
   - Not the owner's account, or not the right page: stop.
   - `wgCurRevisionId` is not the revision the draft was built on (0 for a page that does not
     exist yet): stop. Someone, often the owner, edited the page meanwhile, and MediaWiki gives no
     conflict warning for an edit made before the form was opened. Diff the two revisions, rebuild
     the draft on the live one, re-run the `thwiki-review` checks, then start this section again.
3. Fill the edit box.
   - Linux, or wherever a script can read the file and call `evaluate_script`: run
     `await mw.loader.using('jquery.textSelection')`, then
     `$('#wpTextbox1').textSelection('setContents', <file text as a JSON string>)`. Pass the text
     from a variable and do not print it.
   - Windows: PowerShell
     `Set-Clipboard -Value (Get-Content -Raw -Encoding UTF8 '<workdir>\<slug>.merged.wikitext')`
     and tell the owner this replaced their clipboard. Focus the edit box with `evaluate_script`
     (`document.getElementById('wpTextbox1').focus()`, or the CodeMirror content element when
     syntax highlighting is on), then `press_key` `Control+A`, then `press_key` `Control+V`.
4. `evaluate_script`: set `#wpSummary` to the approved summary, then click `#wpDiff` (show changes).
5. `evaluate_script`: return the length of the edit box text, the summary and the diff table row
   count. Report them. If the length is far from the file size, say so, the fill may have failed.
6. Tell the owner: the diff is open, read it, press เผยแพร่ if it looks right.

## 3. After the owner publishes

- Get the new Thai revision id (API `prop=revisions` on the title, with the comment and content).
  Compare the live text and summary with what was staged. If the summary no longer names the LLM,
  say so once and suggest naming it in the next edit's summary: a saved summary cannot be changed.
- Offer the talk-page notice (same staging steps, prepend to `พูดคุย:<Thai title>`):
  `{{หน้าที่ถูกแปล|en|{EN}|version={EN_REVID}|insertversion={TH_REVID}}}`, add `|partial=yes`
  for an update or expand. Summary: `เพิ่มแม่แบบหน้าที่ถูกแปล`.
- New article only: offer the redirects the owner approved (same staging steps), and link the
  Wikidata item to the new Thai page, using the Wikidata MCP to find the item and the owner's
  Chrome to add the sitelink.
- Append one line to `~/Documents/wiki-translations/ledger.tsv` (create with a header if absent):
  `date	thai_title	mode	en_title	en_revid	th_revid	model`. A later skill learns from the
  edits other people make to these articles.
