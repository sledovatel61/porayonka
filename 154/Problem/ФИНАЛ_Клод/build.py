# -*- coding: utf-8 -*-
"""Сборка финальных документов из текстовых источников.

Источник — .src.txt, каждая строка начинается с маркера:
  #B            пустая строка
  #H  текст     шапка адресата (справа, без отступа)
  #T  текст     заголовок по центру, полужирный
  #P  текст     абзац с красной строки, по ширине
  #P0 текст     абзац без красной строки, по ширине
  #PB текст     абзац с красной строки, полужирный
  #D  дата|№     дата слева, номер справа (табуляция к правому полю)
  #S  должность|звание|подпись~ФИО
Формат: A4, TNR 14, интервал 1,5, поля 3/1,5/2/2 см.
"""
import os
import sys
import docx
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml.ns import qn

AMAP = {"just": WD_ALIGN_PARAGRAPH.JUSTIFY, "left": WD_ALIGN_PARAGRAPH.LEFT,
        "right": WD_ALIGN_PARAGRAPH.RIGHT, "center": WD_ALIGN_PARAGRAPH.CENTER}
RIGHT_TAB = Cm(16.5)


def _fix_font(run):
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), "Times New Roman")


def new_doc():
    d = docx.Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.left_margin, s.right_margin = Cm(3.0), Cm(1.5)
    s.top_margin, s.bottom_margin = Cm(2.0), Cm(2.0)
    st = d.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(14)
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), "Times New Roman")
    pf = st.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    return d


def add(d, text, align="just", indent=False, bold=False, tab_right=False,
        space_before=0, keep_next=False):
    p = d.add_paragraph()
    p.alignment = AMAP[align]
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(0)
    pf.keep_with_next = keep_next
    pf.first_line_indent = Cm(1.25) if indent else Cm(0)
    if tab_right:
        pf.tab_stops.add_tab_stop(RIGHT_TAB, WD_TAB_ALIGNMENT.RIGHT)
    r = p.add_run(text)
    _fix_font(r)
    r.bold = bold


def build(src_txt, out_docx):
    d = new_doc()
    rows = []

    def flush_table():
        if not rows:
            return
        n = max(len(r) for r in rows)
        t = d.add_table(rows=len(rows), cols=n)
        t.style = "Table Grid"
        t.autofit = False
        for i, row in enumerate(rows):
            tr = t.rows[i]
            trPr = tr._tr.get_or_add_trPr()
            cant = trPr.makeelement(qn("w:cantSplit"), {})
            trPr.append(cant)
            if i == 0:
                hdr = trPr.makeelement(qn("w:tblHeader"), {})
                trPr.append(hdr)
            for j in range(n):
                cell = t.cell(i, j)
                cell.text = ""
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_after = Pt(0)
                r = p.add_run(row[j] if j < len(row) else "")
                r.font.name = "Times New Roman"
                r.font.size = Pt(9)
                r.bold = (i == 0)
        rows.clear()


    for raw in open(src_txt, encoding="utf-8").read().splitlines():
        if not raw.strip():
            continue
        tag, _, body = raw.partition(" ")
        body = body.rstrip()
        if tag == "#TB":
            rows.append([c.strip() for c in body.split("|")])
            continue
        flush_table()
        if tag == "#B":
            add(d, "")

        elif tag == "#H":
            add(d, body, "right")
        elif tag == "#T":
            add(d, body, "center", bold=True)
        elif tag == "#P":
            add(d, body, indent=True)
        elif tag == "#P0":
            add(d, body)
        elif tag == "#PB":
            add(d, body, indent=True, bold=True, space_before=8)
        elif tag == "#D":
            left, _, right = body.partition("|")
            add(d, left + "\t" + right, "left", tab_right=True)
        elif tag == "#S":
            parts = body.split("|")
            for x in parts[:-1]:
                if x.strip():
                    add(d, x.strip(), "left", keep_next=True)
            mark, _, fio = parts[-1].partition("~")
            add(d, mark.strip() + "\t" + fio.strip(), "left", tab_right=True)
        elif tag == "#KN":                   # абзац, не отрываемый от следующего
            add(d, body, indent=(False if body.startswith(("Приложен", "Прошу")) else True),
                keep_next=True)
        else:
            raise SystemExit("unknown tag: " + tag)
    flush_table()
    d.save(out_docx)
    print("ok:", os.path.basename(out_docx))

if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
