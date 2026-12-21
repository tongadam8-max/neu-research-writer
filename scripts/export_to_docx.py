import os
import re
import sys

import markdown
from bs4 import BeautifulSoup
from bs4.element import NavigableString, Tag
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


LATEX_MAPPING = [
    (r'$\beta$', 'β'),
    (r'$p$', 'p'),
    (r'$t$', 't'),
    (r'$R^2$', 'R²'),
    (r'$f^2$', 'f²'),
    (r'$\alpha$', 'α'),
    (r'$\rho$', 'ρ'),
    (r'$\rho_c$', 'ρc'),
    (r'$\rho_a$', 'ρa'),
    (r'$\rightarrow$', '→'),
    (r'$\times$', '×'),
    (r'$N$', 'N'),
    (r'$100\%$', '100%'),
    (r'$\le$', '≤'),
    (r'$\ge$', '≥'),
    (r'$\neq$', '≠'),
    (r'\beta', 'β'),
    (r'\alpha', 'α'),
    (r'\rho_c', 'ρc'),
    (r'\rho_a', 'ρa'),
    (r'\rho', 'ρ'),
    (r'\rightarrow', '→'),
    (r'\times', '×'),
    (r'\le', '≤'),
    (r'\ge', '≥'),
    (r'\neq', '≠'),
    (r'\%', '%'),
    ('—', '-'),
    ('–', '-'),
]

BANNED_QUOTED_TERMS = [
    r'Mua trước trả sau',
    r'Hiểu biết tài chính',
    r'Mua sắm bốc đồng',
    r'chiếc phanh',
    r'chiếc phanh nhận thức',
    r'nỗi đau thanh toán',
    r'không ma sát',
    r'hệ thống phản chiếu',
    r'hệ thống bốc đồng',
]

ASCII_BLOCK_RE = re.compile(
    r'(?:^[ \t]*(?:\+[-=+]{2,}|[-=]{3,}\+|\|[^\n]*\|)[ \t|/\\+=\-<>^vA-Za-z0-9()]*\n){2,}',
    flags=re.MULTILINE,
)

INLINE_MATH_RE = re.compile(r'(?<!\d)\$(?!\s)([^$\n]+?)(?<!\s)\$(?!\d)')
REF_HEADING_RE = re.compile(r'^(?:\d+\.?\s*)?TÀI LIỆU THAM KHẢO\s*$', re.IGNORECASE)
APPENDIX_HEADING_RE = re.compile(r'^PHỤ LỤC(?:\s+\d+)?(?:[:.\s-]|$)', re.IGNORECASE)
CAPTION_RE = re.compile(r'^(Bảng|Hình|Sơ đồ)\s+\d+(?:\.\d+)*[:.]', re.IGNORECASE)
SOURCE_RE = re.compile(r'^\(?\s*Nguồn\s*[:\-]', re.IGNORECASE)
REF_SUBHEADING_RE = re.compile(r'^(Tài liệu\s+tiếng\s+.+|Vietnamese|English)\s*:?$', re.IGNORECASE)


def set_font_family(rpr, font_name='Times New Roman'):
    """Đảm bảo Word/LibreOffice áp dụng đúng font cho cả tiếng Việt (ascii/hAnsi/eastAsia/cs)."""
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.insert(0, rfonts)
    for attr in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        rfonts.set(qn(attr), font_name)


def apply_run_style(run, font_name='Times New Roman', size_pt=None, bold=None, italic=None, color_rgb=None):
    run.font.name = font_name
    set_font_family(run._element.get_or_add_rPr(), font_name)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color_rgb is not None:
        run.font.color.rgb = color_rgb


def clean_latex_and_text(text, strip_outer=True):
    # Chuyển đổi \text{...} và \sqrt{...} trước khi thay ký hiệu đơn lẻ
    text = re.sub(r'\\text\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\sqrt\{([^}]*)\}', r'√\1', text)

    for k, v in LATEX_MAPPING:
        text = text.replace(k, v)

    # Chỉ gỡ dấu $ bao quanh biểu thức toán, tránh làm hỏng ký hiệu tiền tệ như $100
    text = INLINE_MATH_RE.sub(lambda m: m.group(1), text)

    # Chuyển đổi số mũ toán học R^2, f^2, ^3
    text = text.replace('^2', '²').replace('^3', '³')

    # Ép chuẩn Smart Quotes (không ảnh hưởng dấu nháy sở hữu như Cronbach's)
    text = re.sub(r'"([^"]*)"', r'“\1”', text)
    text = re.sub(r"(^|\s|[(\[])'([^']*)'(?=\s|[.,;:!?)\]]|$)", r'\1“\2”', text)

    # Chỉ gỡ bỏ ngoặc kép ở các thuật ngữ chuyên môn và ẩn dụ bị cấm theo QA Gate
    for term in BANNED_QUOTED_TERMS:
        text = re.sub(rf'[“"\'‘]({term})[”"\'’]', lambda m: m.group(1), text, flags=re.IGNORECASE)

    return text.strip() if strip_outer else text


def replace_ascii_block(match):
    block = match.group(0)
    # Không thay thế bảng Markdown hợp lệ
    if re.search(r'^\s*\|[\s:-]+\|', block, flags=re.MULTILINE):
        return block
    # Phải có ít nhất một dấu nối hộp ASCII (+-- hoặc --> hoặc <-- hoặc |..|)
    if re.search(r'(?:\+[-=]{2,}|[-=]{2,}\+|-->|<--)', block):
        return '\n[CHÈN HÌNH ẢNH ĐỒ THỊ TỪ PHẦN MỀM VÀO ĐÂY]\n'
    return block


def replace_ascii_code_blocks(match):
    block = match.group(0)
    # Không biến bảng Markdown nằm trong code block thành placeholder đồ thị
    is_md_table = bool(re.search(r'^\s*\|[\s:-]+\|', block, flags=re.MULTILINE))
    if not is_md_table and re.search(r'(?:\+[-=]{2,}|[-=]{2,}\+|[-|+/\\]{4,})', block):
        return '\n[CHÈN HÌNH ẢNH ĐỒ THỊ TỪ PHẦN MỀM VÀO ĐÂY]\n'
    return ''


def collect_inline_segments(node, bold=False, italic=False):
    """Thu thập các đoạn văn bản kèm định dạng bold/italic từ cây HTML."""
    segments = []
    if isinstance(node, NavigableString):
        text = str(node)
        if text:
            segments.append((text, bold, italic))
        return segments

    if not isinstance(node, Tag):
        return segments

    if node.name == 'br':
        segments.append(('\n', bold, italic))
        return segments

    if node.name in ('ul', 'ol'):
        return segments

    next_bold = bold or node.name in ('strong', 'b')
    next_italic = italic or node.name in ('em', 'i')
    for child in node.children:
        segments.extend(collect_inline_segments(child, next_bold, next_italic))
    return segments


def split_segments_by_line(segments):
    """Tách danh sách (text, bold, italic) thành từng dòng riêng biệt."""
    lines = [[]]
    for text, bold, italic in segments:
        parts = text.split('\n')
        for idx, part in enumerate(parts):
            if part:
                lines[-1].append((part, bold, italic))
            if idx < len(parts) - 1:
                lines.append([])
    return lines


def normalize_line_segments(line_segments, strip_bullet=True, strip_number=False):
    """Làm sạch text từng đoạn nhưng giữ nguyên bold/italic và không xóa số đầu câu văn."""
    full_raw = ''.join(seg[0] for seg in line_segments)
    if not full_raw.strip():
        return []

    prefix_pattern = r'^\s*[-•]\s*' if strip_bullet else ''
    cleaned_segments = []
    is_first = True

    for text, bold, italic in line_segments:
        part = clean_latex_and_text(text, strip_outer=False)
        if is_first:
            part = part.lstrip()
            if prefix_pattern:
                part = re.sub(prefix_pattern, '', part)
            if strip_number:
                part = re.sub(r'^\s*\d+[.)]\s+', '', part)
            if part:
                is_first = False
        if part:
            cleaned_segments.append((part, bold, italic))

    if cleaned_segments:
        last_text, last_bold, last_italic = cleaned_segments[-1]
        last_text = last_text.rstrip()
        if last_text:
            cleaned_segments[-1] = (last_text, last_bold, last_italic)
        else:
            cleaned_segments.pop()

    return cleaned_segments


def add_runs_from_segments(paragraph, segments, size_pt=13, force_bold=None, force_italic=None, color_rgb=None):
    for text, bold, italic in segments:
        run = paragraph.add_run(text)
        apply_run_style(
            run,
            font_name='Times New Roman',
            size_pt=size_pt,
            bold=bold if force_bold is None else force_bold,
            italic=italic if force_italic is None else force_italic,
            color_rgb=color_rgb,
        )


def iter_list_items(list_tag, is_in_reference_section):
    """Duyệt đệ quy danh sách ul/ol không bị lặp nội dung khi có list lồng nhau."""
    items = []
    for li in list_tag.find_all('li', recursive=False):
        inline_segs = collect_inline_segments(li)
        for line_segs in split_segments_by_line(inline_segs):
            normalized = normalize_line_segments(
                line_segs,
                strip_bullet=True,
                strip_number=not is_in_reference_section,
            )
            if normalized:
                items.append(normalized)
        for child in li.children:
            if isinstance(child, Tag) and child.name in ('ul', 'ol'):
                items.extend(iter_list_items(child, is_in_reference_section))
    return items


def has_doc_content(doc):
    return len(doc.paragraphs) > 0 or len(doc.tables) > 0


def set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.find(qn('w:tcMar'))
    if tc_mar is not None:
        tc_pr.remove(tc_mar)
    tc_mar = OxmlElement('w:tcMar')
    for m, val in (('top', top), ('bottom', bottom), ('left', left), ('right', right)):
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def set_table_borders(table, color='000000', sz='4'):
    """Áp dụng viền nét đơn mảnh (0.5 pt = sz 4) đồng bộ cho toàn bộ bảng."""
    tbl_pr = table._tbl.tblPr
    existing = tbl_pr.find(qn('w:tblBorders'))
    if existing is not None:
        tbl_pr.remove(existing)
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), sz)
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), color)
        borders.append(el)
    tbl_pr.append(borders)


def set_row_flags(row, cant_split=True, is_header=False):
    tr_pr = row._tr.get_or_add_trPr()
    if cant_split and tr_pr.find(qn('w:cantSplit')) is None:
        tr_pr.append(OxmlElement('w:cantSplit'))
    if is_header and tr_pr.find(qn('w:tblHeader')) is None:
        tr_pr.append(OxmlElement('w:tblHeader'))


def add_page_number_header(section, font_name='Times New Roman', size_pt=12):
    """Thêm số trang tự động (PAGE field) căn giữa ở đầu trang."""
    header = section.header
    p = header.paragraphs[0]
    p.clear()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    run_begin = p.add_run()
    apply_run_style(run_begin, font_name=font_name, size_pt=size_pt, color_rgb=RGBColor(0, 0, 0))
    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')
    run_begin._element.append(fld_begin)

    run_instr = p.add_run()
    apply_run_style(run_instr, font_name=font_name, size_pt=size_pt, color_rgb=RGBColor(0, 0, 0))
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = ' PAGE '
    run_instr._element.append(instr)

    run_sep = p.add_run()
    apply_run_style(run_sep, font_name=font_name, size_pt=size_pt, color_rgb=RGBColor(0, 0, 0))
    fld_sep = OxmlElement('w:fldChar')
    fld_sep.set(qn('w:fldCharType'), 'separate')
    run_sep._element.append(fld_sep)

    run_val = p.add_run('1')
    apply_run_style(run_val, font_name=font_name, size_pt=size_pt, color_rgb=RGBColor(0, 0, 0))

    run_end = p.add_run()
    apply_run_style(run_end, font_name=font_name, size_pt=size_pt, color_rgb=RGBColor(0, 0, 0))
    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')
    run_end._element.append(fld_end)


def set_body_paragraph_format(p, first_line_indent_cm=1.27, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
                              space_before_pt=0, space_after_pt=3):
    pf = p.paragraph_format
    pf.alignment = alignment
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.3
    pf.first_line_indent = Cm(first_line_indent_cm)
    pf.space_before = Pt(space_before_pt)
    pf.space_after = Pt(space_after_pt)


def create_neu_standard_doc(input_folder, output_file="BaoCaoTongKet.docx"):
    doc = Document()

    # Chuẩn khổ giấy A4 và căn lề học thuật (Trên 2cm, Dưới 2cm, Trái 3cm, Phải 2cm)
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(3.0)
        section.right_margin = Cm(2.0)
        section.header_distance = Cm(1.27)
        section.footer_distance = Cm(1.27)
        add_page_number_header(section)

    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(13)
    set_font_family(style._element.get_or_add_rPr(), 'Times New Roman')
    style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    style.paragraph_format.line_spacing = 1.3
    style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    style.paragraph_format.space_before = Pt(0)
    style.paragraph_format.space_after = Pt(3)

    if not os.path.isdir(input_folder):
        print(f"Không tìm thấy thư mục {input_folder}")
        return

    all_md = sorted(f for f in os.listdir(input_folder) if f.endswith('.md'))
    md_files = [f for f in all_md if not f.startswith('test-')]
    if not md_files:
        md_files = all_md

    for md_file in md_files:
        md_path = os.path.join(input_folder, md_file)
        with open(md_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Càn quét đồ thị ASCII (giữ nguyên bảng Markdown và các dòng trống có khoảng trắng)
        content = re.sub(r'```.*?```', replace_ascii_code_blocks, content, flags=re.DOTALL)
        content = ASCII_BLOCK_RE.sub(replace_ascii_block, content)
        # Tránh việc thư viện markdown hiểu nhầm năm ở đầu dòng (vd: "2023. ...") thành thẻ <ol start="2023">
        content = re.sub(r'^((?:19|20)\d{2})\.(\s+)', r'\1\\.\2', content, flags=re.MULTILINE)

        html = markdown.markdown(content, extensions=['tables'])
        soup = BeautifulSoup(html, 'html.parser')

        is_in_reference_section = False
        ref_counter = 1

        for element in soup.children:
            if not isinstance(element, Tag):
                continue

            if element.name in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
                raw_title = clean_latex_and_text(element.get_text())
                if not raw_title:
                    continue

                # Bỏ qua tiêu đề phân nhóm PHẦN KẾT để tránh tạo trang trắng mồ côi
                if 'PHẦN KẾT' in raw_title.upper() and element.name == 'h1':
                    continue

                # Bắt tiêu đề TÀI LIỆU THAM KHẢO
                if REF_HEADING_RE.match(raw_title):
                    is_in_reference_section = True
                    ref_counter = 1
                    if has_doc_content(doc):
                        doc.add_page_break()
                    p = doc.add_paragraph()
                    set_body_paragraph_format(
                        p,
                        first_line_indent_cm=0,
                        alignment=WD_ALIGN_PARAGRAPH.CENTER,
                        space_before_pt=12,
                        space_after_pt=6,
                    )
                    p.paragraph_format.keep_with_next = True
                    run = p.add_run(raw_title.upper())
                    apply_run_style(run, size_pt=14, bold=True, italic=False, color_rgb=RGBColor(0, 0, 0))
                    continue

                level = min(int(element.name[1]), 4)
                is_appendix = bool(APPENDIX_HEADING_RE.match(raw_title))

                # Rời khỏi phần tài liệu tham khảo khi sang phụ lục hoặc chương mới
                if is_appendix or level == 1:
                    is_in_reference_section = False

                if (level == 1 or is_appendix) and has_doc_content(doc):
                    doc.add_page_break()

                display_title = raw_title.upper() if (level == 1 or is_appendix) else raw_title
                heading = doc.add_heading(display_title, level=level)
                heading.paragraph_format.keep_with_next = True
                heading.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
                heading.paragraph_format.line_spacing = 1.3
                heading.paragraph_format.first_line_indent = Cm(0)
                if level == 1 or is_appendix:
                    font_size = 14
                    is_italic = False
                    heading.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    heading.paragraph_format.space_before = Pt(12)
                    heading.paragraph_format.space_after = Pt(6)
                elif level == 2:
                    font_size = 13
                    is_italic = False
                    heading.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    heading.paragraph_format.space_before = Pt(6)
                    heading.paragraph_format.space_after = Pt(3)
                elif level == 3:
                    font_size = 13
                    is_italic = True
                    heading.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    heading.paragraph_format.space_before = Pt(3)
                    heading.paragraph_format.space_after = Pt(0)
                else:
                    font_size = 13
                    is_italic = True
                    heading.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    heading.paragraph_format.space_before = Pt(0)
                    heading.paragraph_format.space_after = Pt(0)
                for run in heading.runs:
                    apply_run_style(
                        run,
                        size_pt=font_size,
                        bold=True,
                        italic=is_italic,
                        color_rgb=RGBColor(0, 0, 0),
                    )

            elif element.name in ('p', 'ul', 'ol', 'blockquote'):
                if element.name in ('ul', 'ol'):
                    lines_segments = iter_list_items(element, is_in_reference_section)
                elif element.name == 'blockquote':
                    lines_segments = []
                    for child in element.children:
                        if isinstance(child, Tag) and child.name == 'p':
                            for lsegs in split_segments_by_line(collect_inline_segments(child)):
                                norm = normalize_line_segments(lsegs, strip_bullet=True, strip_number=False)
                                if norm:
                                    lines_segments.append(norm)
                else:
                    lines_segments = []
                    for lsegs in split_segments_by_line(collect_inline_segments(element)):
                        # Với thẻ đoạn văn thông thường (p), chỉ gỡ bỏ gạch đầu dòng nếu có,
                        # KHÔNG xóa số đầu câu ngoài vùng TLTK để tránh mất năm hoặc số liệu.
                        norm = normalize_line_segments(
                            lsegs,
                            strip_bullet=True,
                            strip_number=is_in_reference_section,
                        )
                        if norm:
                            lines_segments.append(norm)

                for line_segs in lines_segments:
                    line = ''.join(seg[0] for seg in line_segs).strip()
                    if not line:
                        continue

                    if 'CHÈN HÌNH ẢNH ĐỒ THỊ' in line:
                        p = doc.add_paragraph()
                        set_body_paragraph_format(
                            p,
                            first_line_indent_cm=0,
                            alignment=WD_ALIGN_PARAGRAPH.CENTER,
                            space_before_pt=6,
                            space_after_pt=6,
                        )
                        run = p.add_run('[CHÈN HÌNH ẢNH ĐỒ THỊ TỪ PHẦN MỀM VÀO ĐÂY]')
                        apply_run_style(run, size_pt=13, italic=True, color_rgb=RGBColor(0, 0, 255))
                    elif is_in_reference_section:
                        p = doc.add_paragraph()
                        if REF_SUBHEADING_RE.match(line):
                            set_body_paragraph_format(
                                p,
                                first_line_indent_cm=0,
                                alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
                                space_before_pt=6,
                                space_after_pt=3,
                            )
                            p.paragraph_format.keep_with_next = True
                            add_runs_from_segments(p, line_segs, size_pt=13, force_bold=True)
                        else:
                            set_body_paragraph_format(
                                p,
                                first_line_indent_cm=-1.27,
                                alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
                                space_before_pt=0,
                                space_after_pt=3,
                            )
                            p.paragraph_format.left_indent = Cm(1.27)
                            num_run = p.add_run(f'{ref_counter}. ')
                            apply_run_style(num_run, size_pt=13)
                            add_runs_from_segments(p, line_segs, size_pt=13)
                            ref_counter += 1
                    else:
                        is_caption = bool(CAPTION_RE.match(line))
                        is_source = bool(SOURCE_RE.match(line))
                        p = doc.add_paragraph()
                        if is_caption:
                            set_body_paragraph_format(
                                p,
                                first_line_indent_cm=0,
                                alignment=WD_ALIGN_PARAGRAPH.CENTER,
                                space_before_pt=6,
                                space_after_pt=3,
                            )
                            p.paragraph_format.keep_with_next = True
                            add_runs_from_segments(p, line_segs, size_pt=12, force_bold=True)
                        elif is_source:
                            set_body_paragraph_format(
                                p,
                                first_line_indent_cm=0,
                                alignment=WD_ALIGN_PARAGRAPH.RIGHT,
                                space_before_pt=2,
                                space_after_pt=6,
                            )
                            add_runs_from_segments(p, line_segs, size_pt=12, force_italic=True)
                        elif element.name == 'blockquote':
                            set_body_paragraph_format(
                                p,
                                first_line_indent_cm=0,
                                alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
                                space_before_pt=3,
                                space_after_pt=3,
                            )
                            p.paragraph_format.left_indent = Cm(1.27)
                            add_runs_from_segments(p, line_segs, size_pt=13)
                        else:
                            set_body_paragraph_format(
                                p,
                                first_line_indent_cm=1.27,
                                alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
                                space_before_pt=0,
                                space_after_pt=3,
                            )
                            add_runs_from_segments(p, line_segs, size_pt=13)

            elif element.name == 'table':
                rows = element.find_all('tr')
                if not rows:
                    continue
                cols = max(len(r.find_all(['th', 'td'])) for r in rows)
                if cols == 0:
                    continue
                table = doc.add_table(rows=len(rows), cols=cols)
                table.style = 'Table Grid'
                set_table_borders(table, color='000000', sz='4')
                for r_idx, row in enumerate(rows):
                    cells = row.find_all(['th', 'td'])
                    is_hdr_row = r_idx == 0 and any(c.name == 'th' for c in cells)
                    set_row_flags(table.rows[r_idx], cant_split=True, is_header=is_hdr_row)
                    for c_idx, cell in enumerate(cells):
                        if c_idx >= cols:
                            continue
                        tc = table.cell(r_idx, c_idx)
                        tc.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                        set_cell_margins(tc)
                        paragraph = tc.paragraphs[0]
                        paragraph.clear()
                        paragraph.paragraph_format.first_line_indent = Cm(0)
                        paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
                        paragraph.paragraph_format.line_spacing = 1.0
                        paragraph.paragraph_format.space_before = Pt(2)
                        paragraph.paragraph_format.space_after = Pt(2)
                        paragraph.paragraph_format.alignment = (
                            WD_ALIGN_PARAGRAPH.CENTER if cell.name == 'th' else WD_ALIGN_PARAGRAPH.LEFT
                        )
                        cell_segs = normalize_line_segments(collect_inline_segments(cell), strip_bullet=False)
                        add_runs_from_segments(
                            paragraph,
                            cell_segs,
                            size_pt=11,
                            force_bold=True if cell.name == 'th' else None,
                        )

    doc.save(output_file)
    print(f"Đã xuất thành công báo cáo chuẩn NEU ra file: {output_file}")


if __name__ == "__main__":
    draft_dir = sys.argv[1] if len(sys.argv) > 1 else "drafts"
    out_file = sys.argv[2] if len(sys.argv) > 2 else "BaoCaoTongKet.docx"
    create_neu_standard_doc(draft_dir, out_file)
