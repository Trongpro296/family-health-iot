# Execution contract
Reference: C:/Users/Admin/Desktop/bao-cao-IoT.docx
SHA256: 31ab96625a38f4a21334ea4ce0f862377064327d56b2080d9b2db2dd47c02853
Reference render: reference-render; 11 pages; 2 sections.
Preserve all package parts byte-for-byte except word/document.xml and word/settings.xml. Preserve body prefix through chapter 1, and tail from TAI LIEU THAM KHAO onward. No front matter, references, lists or cover authorship.
Page system: preserve sectPr elements exactly (A4 portrait; margins top/bottom1134, right1021, left1418 twips; existing footer links).
Styles: existing CTDT-H1 chapters, CTDT-H2 section headings, CTDT-H3 subheadings, CTDT-Text body, CTDT-Bullet2 list. No additions or changes to styles, numbering, headers, footers, tables or media. TNR body13pt with source first-line454twips, before120twips.
Editable slots: document.xml body starting original paragraph121 chapter2, ending before original paragraph151 references. Expand chapter2-5 and append agreed chapter6. Original chapter1 retained. Use existing automatic multilevel numbering numId5. Chapter start pageBreakBefore and heading keepNext are local flow safeguards.
No test performance, medical accuracy, hardware pass results or credentials invented. Report only seven existing pipeline unit tests executed, and describe unverified hardware scenarios explicitly.
Fidelity gates: source hash unchanged; same styles/numbering/sections/tail/prefix; all content readable; no headings stranded or unexpected blank pages. Source front matter retains pre-existing Moodle placeholders and broken cross references; out of edit scope.
Rendering: bundled renderer failed because no LibreOffice; Word hidden COM PDF export used as native fallback, then bundled pypdfium2 PNG rasterization.

QA deviation within authorized chapters: original chapter-one headings receive local keepNext to avoid stranded headings; original text and styles remain unchanged. Chapters4-5 shortened to remove two-line overflow pages.

Update 2026-11-02: same original reference hash; update chapter-one scope and chapters2-6 according to commit2d28146; retain all front matter and reference-list content. Add external source hyperlinks by editing document.xml.rels using existing Hyperlink character style only when present. No changes to styles/numbering/headers/footers/section geometry. Prior reference render retained. Unit25+UI passed. Native Word export remains the verified rendering fallback.
