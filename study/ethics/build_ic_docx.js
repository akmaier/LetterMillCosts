// Builds the participant information and consent as Word files for the ethics submission:
//   IC_tracked.docx — every study-specific passage as a tracked insertion, highlighted yellow
//                     (the committee's "IC tracked changes" convention from eTIC)
//   IC_clean.docx   — the same text without revision marks or highlighting ("IC clean")
// Source: study/ethics/04_Teilnehmerinformation_Einwilligung.md (simple Markdown: #/##/### headings,
// "- " bullets, **bold**, paragraphs, "---" separators). Usage:
//   NODE_PATH=~/.cache/lmc-docx/node_modules node study/ethics/build_ic_docx.js <out_dir>
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, InsertedTextRun, HeadingLevel, AlignmentType, Header, Footer,
  PageNumber, LevelFormat, BorderStyle,
} = require("docx");

const SRC = path.join(__dirname, "04_Teilnehmerinformation_Einwilligung.md");
const OUT = process.argv[2] || ".";
const VERSION = "Version 1.0 vom 06.12.2026";
const AUTHOR = "Andreas Maier";
const DATE = "2026-12-06T00:00:00Z";

function parse(md) {
  const lines = md.split("\n");
  // drop the drafting note at the top (title + "Draft ..." paragraph) — the title is set separately
  let i = lines.findIndex((l) => l.startsWith("## "));
  const blocks = [];
  let para = [];
  const flush = () => { if (para.length) { blocks.push({ type: "p", text: para.join(" ") }); para = []; } };
  for (; i < lines.length; i++) {
    const l = lines[i];
    if (!l.trim()) { flush(); continue; }
    if (l.trim() === "---") { flush(); blocks.push({ type: "rule" }); continue; }
    const h = l.match(/^(#{1,3}) (.*)$/);
    if (h) { flush(); blocks.push({ type: "h" + h[1].length, text: h[2] }); continue; }
    const b = l.match(/^- (.*)$/);
    if (b) { flush(); blocks.push({ type: "li", text: b[1] }); continue; }
    const n = l.match(/^(\d+)\. (.*)$/);
    if (n) { flush(); blocks.push({ type: "ol", text: n[2] }); continue; }
    if (/^\*\*[^*]+:\*\*/.test(l)) { flush(); }                            // "**Label:** ..." starts a new line
    if (/^ {2,}\S/.test(l) && blocks.length && ["li", "ol"].includes(blocks[blocks.length - 1].type) && !para.length) {
      blocks[blocks.length - 1].text += " " + l.trim(); continue;          // continuation of a bullet
    }
    para.push(l.trim());
  }
  flush();
  return blocks;
}

function runs(text, tracked, extra = {}) {
  // split on **bold** markers; every run is a tracked insertion (yellow) or plain text
  const parts = text.split(/(\*\*[^*]+\*\*)/).filter(Boolean);
  let id = runs.id || 1;
  const out = parts.map((p) => {
    const bold = p.startsWith("**");
    const t = bold ? p.slice(2, -2) : p;
    const opts = { text: t, bold: bold || extra.bold, font: "Arial", size: extra.size || 22 };
    if (!tracked) return new TextRun(opts);
    return new InsertedTextRun({ ...opts, highlight: "yellow", id: id++, author: AUTHOR, date: DATE });
  });
  runs.id = id;
  return out;
}

function build(tracked) {
  const blocks = parse(fs.readFileSync(SRC, "utf8"));
  const children = [
    new Paragraph({ heading: HeadingLevel.TITLE, children: runs("LetterMillCosts — Participant information and consent / Teilnehmerinformation und Einwilligung", tracked, { bold: true, size: 30 }) }),
    new Paragraph({ children: runs(VERSION, tracked, { size: 20 }), spacing: { after: 200 } }),
  ];
  for (const b of blocks) {
    if (b.type === "rule") {
      children.push(new Paragraph({ border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "999999", space: 1 } }, children: [] }));
    } else if (b.type === "h2") {
      children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: runs(b.text, tracked, { bold: true, size: 28 }) }));
    } else if (b.type === "h3") {
      children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs(b.text, tracked, { bold: true, size: 24 }) }));
    } else if (b.type === "li" && b.text.startsWith("☐")) {          // consent checkbox: no bullet
      children.push(new Paragraph({ indent: { left: 540, hanging: 270 }, spacing: { after: 60 }, children: runs(b.text, tracked) }));
    } else if (b.type === "li") {
      children.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: runs(b.text, tracked) }));
    } else if (b.type === "ol") {
      children.push(new Paragraph({ numbering: { reference: "steps", level: 0 }, children: runs(b.text, tracked) }));
    } else if (b.type === "p") {
      children.push(new Paragraph({ children: runs(b.text, tracked), spacing: { after: 120 } }));
    }
  }
  return new Document({
    creator: AUTHOR,
    title: "LetterMillCosts — Teilnehmerinformation und Einwilligung",
    styles: {
      default: { document: { run: { font: "Arial", size: 22 } } },
      paragraphStyles: [
        { id: "Title", name: "Title", basedOn: "Normal", run: { font: "Arial", size: 30, bold: true }, paragraph: { spacing: { before: 0, after: 120 }, keepNext: true } },
        { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: "Arial", size: 28, bold: true }, paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 0 } },
        { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: "Arial", size: 24, bold: true }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 1 } },
      ],
    },
    numbering: { config: [{ reference: "steps", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] }, { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] }] },
    sections: [{
      properties: { page: { margin: { top: 1300, bottom: 1300, left: 1300, right: 1300 } } },
      headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: "Friedrich-Alexander-Universität Erlangen-Nürnberg · Lehrstuhl für Mustererkennung", font: "Arial", size: 16, color: "555555" })] })] }) },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: `LetterMillCosts · Teilnehmerinformation und Einwilligung · ${VERSION} · Seite `, font: "Arial", size: 16, color: "555555" }), new TextRun({ children: [PageNumber.CURRENT], font: "Arial", size: 16, color: "555555" })] })] }) },
      children,
    }],
  });
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  for (const [name, tracked] of [["IC_tracked.docx", true], ["IC_clean.docx", false]]) {
    fs.writeFileSync(path.join(OUT, name), await Packer.toBuffer(build(tracked)));
    console.log("wrote", path.join(OUT, name));
  }
})();
