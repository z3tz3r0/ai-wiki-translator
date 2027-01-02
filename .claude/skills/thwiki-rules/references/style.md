# Thai Wikipedia style, for writing and reviewing Thai text

From วิกิพีเดีย:คู่มือการเขียน (rev 13162846) and its tutorial วิธีใช้:สอนคู่มือการเขียน/1 to /6.
Paraphrased. When a rule here and the page disagree, the page wins: run `check_sources.py`.
Principles from the tutorial: consistent within an article, stable (do not restyle text that
already follows the guide), clear, and every fact verifiable from its reference.

## Layout

- Lead first, no heading. 1 to 4 paragraphs that summarise the article on their own. The first
  sentence defines the subject and says why it matters. Hatnotes at the very top, infobox
  before the lead text. Infoboxes and lead images sit on the right.
- Headings start at `==`, at most `=====`, never `=`. Do not skip a level (`==` then `====`).
  Headings are short and unique, do not repeat the article title, and hold no links, `<ref>`,
  images or questions.
- Choose each heading from what featured and good articles use as a heading
  (`หมวดหมู่:บทความคัดสรร`, `หมวดหมู่:บทความคุณภาพ`), not from how often the phrase occurs in
  th.wiki text. Counted over all 434 of them (2026-12-31): Etymology is `ศัพทมูลวิทยา` (10, next
  `นิรุกติศาสตร์` 6, `ที่มาของคำ` 0), Classification `การจำแนกประเภท`, Present day `ปัจจุบัน`
  (owner's choice), Criticism `ข้อวิจารณ์` or `การวิพากษ์วิจารณ์`, a book list `บรรณานุกรม`.
- Sections read best at 1 to 4 paragraphs.
- End sections, in order: `ดูเพิ่ม`, `อ้างอิง`, `แหล่งข้อมูลอื่น` ("External links" is always
  `แหล่งข้อมูลอื่น`). External links never go in the prose.
- Keep the article's existing citation style, do not mix styles. `<ref>` goes straight after
  the punctuation mark, no space before it.
- Images: thumbnail, right-aligned by default, with a caption that adds context. Spread them
  out, do not stack many in a short section.

## Language

- No first or second person (ผม, ฉัน, คุณ, ผู้อ่าน) outside quotations and titles. No
  instruction phrasing (สังเกตว่า, ควรทราบว่า, พึงตระหนักว่า). Avoid แน่นอน, ในความเป็นจริง,
  ชัดเจนว่า, and do not present a fact with อ้างว่า.
- Pronouns: เขา or เธอ for people, พระองค์ for royalty, มัน for animals.
- Nationalities and languages follow the country name (ชาวสวีเดน, not ชาวสวีดิช), except
  established dictionary forms (เยอรมัน, กรีก, อังกฤษ, อเมริกัน).
- "United States" is สหรัฐ. "List" is รายการ, รายชื่อ, รายพระนาม or รายพระนามและชื่อ.
- Emphasis: italics, sparingly, never bold. Bold is for the title words in the lead. An article
  with two names, such as a translated subject, bolds both.
- Translating a foreign quotation yourself: write natural modern Thai and always include the
  original text, in italics.

## Foreign terms and transliteration

- Use as few foreign terms as possible. Order of authority for a transliteration: Thai
  Wikipedia consensus (คำทับศัพท์ในวิกิพีเดีย), then dictionaries, then the Royal Society's
  rules (ราชบัณฑิตยสภา). An official Thai spelling beats the rules.
- No tone marks on loanwords, except Chinese and Vietnamese, dictionary words and registered names.
- A multi-word foreign name transliterates as one unbroken word (เซาท์พาร์ก), except a
  person's given name and surname, and a maker plus product (ไมโครซอฟท์ วินโดวส์).
- First mention: Thai term, then the original in parentheses, as th.wiki articles do:
  `โอเพนด็อกคิวเมนต์ (อังกฤษ: OpenDocument)`. Tag foreign text with `{{lang|<code>|...}}`.
- First use of an abbreviation: full term, then the abbreviation in parentheses. Never invent a
  Thai abbreviation for a translated organisation name, keep the official one. After the first
  use, the abbreviation alone (`OASIS`, not `โอเอซิส (OASIS)` again).
- Royal Institute English rules (หลักเกณฑ์การทับศัพท์ภาษาอังกฤษ, royin.go.th, read from the
  2009 web.archive.org copy, pages 1 to 14), used when consensus and dictionaries are silent:
  - Transliterate by pronunciation through the vowel and consonant tables, not by spelling.
  - Thanthakhat (ทัณฑฆาต) on a silent consonant (horn ฮอร์น), on the last of several final
    consonants only (Barents แบเร็นตส์), and drop a silent consonant before the final one
    (world เวิลด์). A final consonant after ไ or ใ takes it too (night ไนต์, type ไทป์).
  - Mai taikhu (ไม้ไต่คู้) only to tell the word from a Thai word or to show syllables (log ล็อก).
  - No tone marks, unless the plain form clashes with a Thai word (coke โค้ก).
  - Double final consonant: drop one in everyday words (football ฟุตบอล), keep both with
    thanthakhat in technical terms and proper names (cell เซลล์).
  - Hyphenated compounds are written together (cross-stitch ครอสสติตช์), except technical
    terms and proper names (cobalt-60 โคบอลต์-60).
  - An adjective made from a noun takes the noun form (electronic charge ประจุอิเล็กตรอน), with
    เชิง, แบบ or ทาง when the sense is "related to".
  - Worked example: Uniform Type Identifier = ยูนิฟอร์มไทป์ไอเดนทิไฟเออร์ (U ยู, or ออ+ร์,
    y ไอ, I ไอ, i อิ, fi ไฟ, er เออ+ร์, written as one word).

## Numbers, dates, units

- Years: `พ.ศ. 2547`, `ค.ศ. 1999`, a space after the era, never `ปี พ.ศ.` or `ปี ค.ศ.`.
  Decades without ที่ (`พุทธทศวรรษ 2550`).
- Arabic numerals. Commas every three digits, except in years. A space before and after a
  number in running Thai text. "billion" becomes พันล้าน, หมื่นล้าน or แสนล้าน.
- Write `ที่ 1`, never `#1`.
- Times `hh:mm น.`, or `hh:mm:ss` without น.
- In sentences, avoid words that go stale (ปัจจุบัน, ล่าสุด): give the year ("ณ ค.ศ. 2025").
  `ปัจจุบัน` as a section heading is fine.
- Maintenance tags (`{{ต้องการอ้างอิง}}`, `{{ลิงก์เสีย}}`): `date=` is the month the tag
  reaches th.wiki, Thai month plus common-era year (`พฤศจิกายน 2026`). Never carry the English
  tag date over and never use พ.ศ. here. The template adds the hidden "Articles with invalid
  date parameter in template" category until that month's tracking category page exists,
  which clears by itself (verified with the parse API, 2026-11-09).
- Citation dates copied from English (`3 November 2007`) render in Thai but add one hidden
  "CS1 maint: date auto-translated" notice per citation, shown to editors in preview as
  คำเตือนสคริปต์. These are not errors.
- SI units. Write ต่อ, not `/` (เมตรต่อวินาที). Drop non-SI units carried over from English
  (ไมล์, ปอนด์) when they add nothing. Join a number to its unit symbol with `{{nbsp}}`.

## Punctuation and spacing

- Straight quotes `"` and `'`, never curly quotes, guillemets or backticks. Double outside,
  single inside.
- Italics for major works (books, films, TV series, games, albums, paintings) and scientific
  names. Quotation marks for short works (articles, chapters, songs, episodes, poems).
- Quotes over 40 words or several paragraphs go in `{{quote}}` without quotation marks.
- Quotations need not copy the source's typography. Quote marks, dashes, underlining and
  letter spacing may be conformed to th.wiki style without comment when the meaning stays the
  same (MOS ความสอดคล้องทางไทโปกราฟี). Do not wrap a plain term in quotation marks just
  because a source did.
- Spaces outside parentheses, none inside. Spaces before and after ๆ unless punctuation
  follows. A space after ฯ. No commas in Thai lists or in place names
  (กรุงเทพมหานคร ประเทศไทย), but use a comma where a reader could misparse the sentence.
- Minus sign `−` (U+2212), not a hyphen.
- **Dashes (owner decision A, 2026-11-09).** In article text, follow the guide for ranges and
  pairs: an en dash (U+2013) with no spaces between numbers or years (ค.ศ. 1953, en dash,
  2008; หน้า 14, en dash, 21) and between paired names (นิวยอร์ก, en dash, ลอนดอน). When
  either side of a range has a space (23 กรกฎาคม ค.ศ. 1790 to 1 ธันวาคม ค.ศ. 1791), join
  with `{{snd}}`. Never a dash together with ระหว่าง, ตั้งแต่ or จาก ... ถึง: write the word
  instead (ตั้งแต่ ค.ศ. 1961 ถึง 1964). Use ถึง for ranges with negative numbers. Never a
  hyphen in place of a dash, and never change hyphens in file names, URLs or templates.
  No dash inside a sentence: rephrase with a comma, parentheses or a new sentence.
  MOS:DASH itself allows an unspaced em dash or a spaced en dash there (one style per
  article), so decision A is stricter than the guide: th.wiki's AI-signs page lists em dashes
  as a chatbot tell. A dash inside a verbatim official title (an ISO standard name) may stay.
  The owner's no-dash rule covers chat and repo files, not article text.
- Prevent a bad line break with `{{nowrap}}` or `{{ไม่ตัดคำ}}`.

## Links

- Link a key term on its first mention in a topic, when a reader would want that article or the
  term needs explaining. Do not over-link, and prefer a short explanation in parentheses to a
  string of links.
- External links only in `แหล่งข้อมูลอื่น`, and only when highly relevant or adding detail the
  article has no room for. Links that support a statement are references, in `อ้างอิง`.

## Natural Thai, measured against บทความคัดสรร (2026-11-10)

Baseline: 24 featured explanatory articles (science, technology, explainers translated from
English), 835K Thai characters. Rates per 1,000 Thai characters, featured vs the first
ลายมือชื่อดิจิทัล draft (Gemini 3.8 Flash): ถูก passive 0.5 vs 1.2, ได้รับการ 0.1 vs 0.8,
สามารถ 1.2 vs 2.1, การ 8.9 vs 11.8, โดย 1.6 vs 2.2, ทำให้ 0.9 vs 0.5, mean clause between spaces
36 vs 41 characters. Featured articles name the actor, use plain verbs, and keep clauses short.

Rewrite rules, each from a real sentence in that draft (literal → natural):
- English passive becomes an active clause with the real actor, or a verb that already carries
  the sense: สามารถถูกคัดลอกและวางลงบนข้อความปลอมแปลงได้ → คัดลอกไปวางในข้อความปลอมได้,
  อาจถูกดัดแปลงระหว่างทาง → อาจเกิดการดัดแปลงระหว่างทาง. Keep ถูก for adverse events only.
- "can" is verb + ได้. Write สามารถ only when capability itself is the point.
- A nominalized result becomes a verb clause: ส่งผลให้การปลอมแปลง…เป็นสิ่งที่ไม่อาจทำได้ในทางปฏิบัติ
  → จึงเป็นไปไม่ได้ในทางปฏิบัติที่ผู้ใดจะปลอมแปลง….
- Do not translate connectives word for word. "In contrast, X…" folds into the sentence before:
  ต่างจาก X ที่…. Not ในทางตรงกันข้าม.
- Break possessive chains: กุญแจส่วนตัวของกุญแจสาธารณะนั้น → กุญแจส่วนตัวที่คู่กัน.
- Pick the sense, not the first dictionary entry: legitimate message = ข้อความจริง (not
  ข้อความที่ถูกต้อง), selective modification = การดัดแปลงเฉพาะจุด (not แบบเลือกได้).
- "Not all X do Y" names the subset: ลายมือชื่ออิเล็กทรอนิกส์บางประเภทไม่ได้ใช้ลายมือชื่อดิจิทัล.
  "…ไม่ได้ใช้…ทั้งหมด" is ambiguous.
