# -*- coding: utf-8 -*-
"""Сборка трёх финальных документов пакета «разбор отказа КСО».

1) Докладная_и_о_Ковалеву.docx — официальная, стиль build.py (A4, TNR 14, 1,5, 3/1,5/2/2)
2) Разбор_доводов_и_контрдоводов.docx — рабочий, TNR 12
3) Правки_проекта.md → docx — рабочий, TNR 12
"""
import re
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = "/home/user/porayonka/154/Problem/otvetKSO/Клод_финал/"
RIGHT_TAB = Cm(16.5)


def _font(run, size=14, bold=None, italic=None):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), "Times New Roman")


def new_doc(size=14, line=1.5):
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.left_margin, s.right_margin = Cm(3.0), Cm(1.5)
    s.top_margin, s.bottom_margin = Cm(2.0), Cm(2.0)
    st = d.styles["Normal"]
    _font_style(st, size)
    pf = st.paragraph_format
    pf.line_spacing = line
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    return d


def _font_style(st, size):
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), "Times New Roman")


def para(d, text, size=14, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=Cm(1.25),
         bold=False, bold_parts=None, line=None):
    p = d.add_paragraph()
    p.alignment = align
    if indent is not None:
        p.paragraph_format.first_line_indent = indent
    if line:
        p.paragraph_format.line_spacing = line
    if bold_parts:  # список (текст, жирный)
        for t, b in bold_parts:
            r = p.add_run(t)
            _font(r, size, bold=b)
    else:
        r = p.add_run(text)
        _font(r, size, bold=bold)
    return p


def bold_parse(text):
    """**жирный** → [(текст, bool), ...]"""
    parts = []
    for i, chunk in enumerate(re.split(r"\*\*", text)):
        if chunk:
            parts.append((chunk, i % 2 == 1))
    return parts or [("", False)]


# ---------------------------------------------------------------- докладная

def build_dokladnaya():
    d = new_doc(14, 1.5)
    # шапка адресата
    for ln in ("И.о. руководителя", "следственного управления",
               "Следственного комитета", "Российской Федерации",
               "по Ростовской области", "генерал-майору юстиции", "С.Ю. Ковалеву"):
        p = d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = p.add_run(ln)
        _font(r, 14)
    para(d, "", indent=None)
    para(d, "ДОКЛАДНАЯ ЗАПИСКА", align=WD_ALIGN_PARAGRAPH.CENTER, indent=None, bold=True)
    para(d, "о разногласиях при согласовании проекта приказа",
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=None)
    para(d, "", indent=None)

    body = [
        "Вашей резолюцией на рапорте отдела криминалистики подготовка проекта поручена отделу криминалистики (копия рапорта прилагается). Во исполнение поручения подготовлен проект приказа о разграничении компетенции контрольно-следственного отдела и отдела криминалистики на стадии предварительного следствия взамен приказов от 07.12.2023 № 154 и от 20.12.2023 № 160. При согласовании возникли разногласия, о которых докладываю в порядке абзаца третьего пункта 20 Регламента следственного управления, утверждённого приказом от 15.05.2023 № 52 (далее — Регламент).",
        "Письмом от 17.11.2026 № 213-22-26 проект на 16 листах направлен в контрольно-следственный отдел, первый и второй отделы по расследованию особо важных дел со сроком замечаний до 30.11.2026. Письмом от 26.11.2026 № 216-05-2026 контрольно-следственный отдел сообщил о невозможности согласования, замечаний к положениям проекта не изложив. Оба отдела по расследованию особо важных дел письмами от 30.11.2026 № 201-14-2026 и № 202-22-26 сообщили об отсутствии замечаний. Письмом от 04.12.2026 № 213-22-26 отдел изложил разбор замечаний, представив копию рапорта с Вашей резолюцией и заключения отделов. Письмом от 11.12.2026 № 216-05-2026 контрольно-следственный отдел отказал в визировании, изложив замечания по семи пунктам. Электронная версия при первоначальном направлении не передавалась, указание об этом в письме от 04.12.2026 ошибочно; [дата] она направлена в отдел с приложением № 1 и с регистрацией.",
    ]
    for t in body:
        para(d, t)
    para(d, "По существу замечаний позиция следующая.", indent=Cm(1.25))

    # матрица
    rows = [
        ("Пункт", "Решение", "Основание"),
        ("1", "Отклонить",
         "Требования о письменной мотивировке поручения руководителя Регламент не содержит: проект готовится во исполнение поручений руководства (абзац первый пункта 17). Приложение № 1 в проекте имеется; какие ещё приложения исключены, отдел не указал."),
        ("2", "Отклонить по существу, замечание к форме учесть",
         "Контроль за приостановлением не исключён, а распределён: по пункту 1 части 1 статьи 208 УПК РФ и по всем делам о преступлениях прошлых лет — в отдел криминалистики, по остальным основаниям — в контрольно-следственный отдел (пункт 3.18 проекта). Пункт 3.26 охватывает всю часть 1 статьи 208 УПК РФ, включая пункт 3.1. Отнесение дел к нераскрытым — категория статистического учёта, полномочий она не распределяет. Указание № 1/220 регулирует платные экспертизы. Скобочное пояснение в подпункте 2.3 переносится в его текст."),
        ("3", "Отклонить",
         "Абзац пятый пункта 17 Регламента требует нового единого документа при существенных изменениях и при нескольких документах по одному вопросу; действуют № 154 и № 160, а изменения в № 154 добавили бы третий. Отдел в пункте 1 сам оценил изменения как существенные. Уточнения пунктов 3.26 и 7.3 уже сделаны."),
        ("4", "Принять",
         "Руководители отделов по расследованию особо важных дел возвращаются в пункт 3 в пределах компетенции и с сохранением самостоятельного контроля по абзацу второму пункта 1."),
        ("5", "Отклонить",
         "Анализ практики уже возложен на отдел подпунктом 8 пункта 9 Инструкции, утверждённой приказом СК России от 29.04.2025 № 61, и в приказе о процессуальном контроле не дублируется. Три предложенные категории контроля выходят за пределы Вашего поручения и относятся к Вашей компетенции."),
        ("6", "Принять в части пункта 7.4",
         "Указание на конкретное должностное лицо исключается, полномочие определяется через распределение обязанностей. Целесообразность издания приказа входит в Вашу компетенцию."),
        ("7", "Факт признать",
         "Электронная версия своевременно не направлялась; [дата] направлена с регистрацией."),
    ]
    tbl = d.add_table(rows=len(rows), cols=3)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = (Cm(1.4), Cm(4.1), Cm(11.0))
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.width = widths[j]
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(val)
            _font(r, 12, bold=(i == 0))
            if i == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para(d, "", indent=None)

    for t in (
        "Предложения о возложении на отдел постоянного контроля за разрешением сообщений об обнаружении трупов с телесными повреждениями, за расследованием тяжких и особо тяжких преступлений в условиях неочевидности в трактовке отдела и за ятрогенными преступлениями при согласовании проекта не рассматривались. Если вопрос будет рассматриваться, прошу учесть: полномочия подразделений криминалистики определены пунктом 14 приказа СК России от 17.10.2014 № 89 и не включают дачу указаний об обвинении, квалификации и мере пресечения.",
        "Принятые правки проекта: подпункт 2.3 — критерий неочевидности переносится из скобок в текст подпункта (применяется пункт 3.6.4.4 Инструкции по делопроизводству); пункт 3 — возвращаются руководители отделов по расследованию особо важных дел; пункт 7.4 — через распределение обязанностей. Изменённые положения будут повторно направлены обоим отделам.",
        "Прошу принять решение по изложенным разногласиям и определить порядок дальнейшего согласования, направив проект на визирование заместителям следственного управления. При необходимости готов организовать обсуждение разногласий на оперативном совещании с участием контрольно-следственного отдела и обоих отделов по расследованию особо важных дел либо провести его под Вашим руководством.",
    ):
        para(d, t)

    para(d, "", indent=None)
    para(d, "Приложения: 1) проект приказа на 16 л.; 2) рапорт отдела с Вашей резолюцией «Крим — подготовить проект приказа» на 1 л.; 3) письмо контрольно-следственного отдела от 26.11.2026 № 216-05-2026 на 1 л.; 4) письмо того же отдела от 11.12.2026 № 216-05-2026 на 5 л.; 5) заключения первого и второго отделов по расследованию особо важных дел от 30.11.2026 № 201-14-2026 и № 202-22-26 на 2 л.; 6) письмо отдела криминалистики от 04.12.2026 № 213-22-26 на 3 л.; 7) перечень замечаний контрольно-следственного отдела с оценкой и обоснованием отклонения на ___ л.", size=14)
    para(d, "", indent=None)
    para(d, "«___» ____________ 2026 г.", align=WD_ALIGN_PARAGRAPH.LEFT, indent=None)
    para(d, "", indent=None)
    # подпись: должность слева, ФИО справа
    for left, right in (("Руководитель отдела криминалистики", "Т.А. Ватулян"),
                        ("следственного управления", "полковник юстиции")):
        p = d.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(RIGHT_TAB, WD_TAB_ALIGNMENT.RIGHT)
        p.paragraph_format.line_spacing = 1.5
        r = p.add_run(left + "\t" + right)
        _font(r, 14)

    # рабочие пометы — после разрыва, в печать не идут
    d.add_page_break()
    para(d, "РАБОЧИЕ ПОМЕТЫ К ДОКЛАДНОЙ (В ПОДПИСЫВАЕМЫЙ ДОКУМЕНТ НЕ ВХОДЯТ — СНЯТЬ ПЕРЕД ПЕЧАТЬЮ)", align=WD_ALIGN_PARAGRAPH.CENTER, indent=None, bold=True, size=13)
    notes = [
        "1. [дата] в абзаце о хронологии и в графе 7 матрицы. Заполнить фактической датой направления электронной версии после отправки; до отправки документ не подписывать — иначе подтвердится довод КСО о неполном комплекте по пункту 19.",
        "2. Дата совещания. В тексте её нет. Если совещание уже проведено — добавить в хронологию и сослаться на протокол в приложениях; если нет — просьба остаётся в нынешней редакции.",
        "3. Виза. Проверить действующее распределение обязанностей: чья виза требуется по абзацу третьему пункта 20. Если отдел курирует лично и.о. руководителя управления, визировать некому — указать это в докладной со ссылкой на абзац второй пункта 48 Регламента.",
        "4. Исходящий номер письма от 04.12.2026. По скану читается «213-22-26», как и у сопроводительного письма от 17.11.2026. Сверить с журналом регистрации исходящих; в докладной номер указан по скану.",
        "5. Рапорт с резолюцией. Дословный текст «Крим — подготовить проект приказа» приведён в перечне приложений. Дата резолюции в документах не зафиксирована и в докладной не указывается. Копия рапорта должна быть в комплекте — без неё абзац первый докладной повиснет.",
        "6. Количество листов приложений (1, 5, 2, 3, ___) проставлено по имеющимся экземплярам и требует сверки с подлинниками.",
        "7. Должность и звание адресата — «и.о. руководителя следственного управления, генерал-майор юстиции» — сверить с кадровыми актами на дату подписания.",
        "8. Даты писем ООВД. В докладной указано 30.11.2026 по обоим отделам — по проверенным материалам. На скане письма первого отдела день читается неуверенно («2».11.2026), у второго отдела дата в верхнем углу не читается. Перед подписанием сверить даты по подлинникам либо по журналу входящей корреспонденции.",
    ]
    for n in notes:
        para(d, n, size=12, indent=Cm(0.5), line=1.15)
    d.save(BASE + "Докладная_и_о_Ковалеву.docx")
    print("докладная готова")


# ------------------------------------------------------------- md → docx

def md_to_docx(src, dst, title_size=14):
    d = new_doc(12, 1.15)
    lines = open(src, encoding="utf-8").read().splitlines()
    i, n = 0, len(lines)
    while i < n:
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1
            continue
        if s == "---":
            i += 1
            continue
        if s.startswith("## "):
            para(d, s[3:], size=title_size, indent=None, bold=True,
                 align=WD_ALIGN_PARAGRAPH.LEFT)
            i += 1
            continue
        if s.startswith("### "):
            para(d, s[4:], size=12, indent=None, bold=True,
                 align=WD_ALIGN_PARAGRAPH.LEFT)
            i += 1
            continue
        if s.startswith("# "):
            para(d, s[2:], size=title_size + 1, indent=None, bold=True,
                 align=WD_ALIGN_PARAGRAPH.CENTER)
            i += 1
            continue
        if s.startswith("|"):
            # таблица
            tbl_lines = []
            while i < n and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            rows = []
            for tl in tbl_lines:
                if re.match(r"^\|[\s\-:|]+\|$", tl):
                    continue
                cells = [c.strip() for c in tl.strip("|").split("|")]
                rows.append(cells)
            if not rows:
                continue
            ncols = max(len(r) for r in rows)
            tbl = d.add_table(rows=len(rows), cols=ncols)
            tbl.style = "Table Grid"
            for ri, rvals in enumerate(rows):
                for ci in range(ncols):
                    val = rvals[ci] if ci < len(rvals) else ""
                    cell = tbl.cell(ri, ci)
                    p = cell.paragraphs[0]
                    p.paragraph_format.line_spacing = 1.0
                    p.paragraph_format.space_before = Pt(1)
                    p.paragraph_format.space_after = Pt(1)
                    for t, b in bold_parse(val):
                        if t:
                            r_ = p.add_run(t)
                            _font(r_, 10.5, bold=(b or ri == 0))
            para(d, "", indent=None, size=6)
            continue
        if s.startswith("> "):
            # цитата: собираем подряд
            q = []
            while i < n and lines[i].strip().startswith(">"):
                q.append(lines[i].strip().lstrip(">").strip())
                i += 1
            p = d.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Cm(0.75)
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            for t, b in bold_parse(" ".join(x for x in q if x)):
                if t:
                    r_ = p.add_run(t)
                    _font(r_, 12, bold=b)
            continue
        m = re.match(r"^(\d+)\.\s+(.*)$", s)
        if m:
            para(d, m.group(1) + ". " + m.group(2), size=12,
                 indent=Cm(0.75), align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                 bold_parts=bold_parse(m.group(1) + ". " + m.group(2)), line=1.15)
            i += 1
            continue
        if s.startswith("- ") or s.startswith("* "):
            para(d, "– " + s[2:], size=12, indent=Cm(0.75),
                 bold_parts=bold_parse("– " + s[2:]), line=1.15)
            i += 1
            continue
        # обычный абзац
        para(d, s, size=12, indent=Cm(1.0), bold_parts=bold_parse(s), line=1.15)
        i += 1
    d.save(dst)
    print("готов:", dst)


if __name__ == "__main__":
    build_dokladnaya()
    md_to_docx(BASE + "Разбор_доводов_и_контрдоводов.md",
               BASE + "Разбор_доводов_и_контрдоводов.docx")
    md_to_docx(BASE + "Правки_проекта.md", BASE + "Правки_проекта.docx")
