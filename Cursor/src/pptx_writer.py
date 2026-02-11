"""
分析済みニュースをリード文・背景・論点・影響を明記したPPTXに出力する。
"""
from pathlib import Path
from datetime import datetime
from typing import Union

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

from src.analyzer import AnalyzedNews


def _add_content_slide(prs, item: AnalyzedNews, slide_num: int):
    """1件のニュースを「リード文・背景・論点・影響」で1スライド追加。"""
    layout = prs.slide_layouts[6]  # Blank
    slide = prs.slides.add_slide(layout)

    left = Inches(0.5)
    top = Inches(0.4)
    width = Inches(9)
    line_height = Pt(14)
    margin_before = Pt(8)

    def add_paragraph(box, text: str, font_size: int = 12, bold: bool = False):
        p = box.text_frame.add_paragraph()
        p.text = text
        p.font.size = Pt(font_size)
        p.font.bold = bold
        p.space_before = margin_before
        p.space_after = Pt(2)
        return p

    # スライド番号とタイトル
    title_box = slide.shapes.add_textbox(left, top, width, Inches(0.7))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = f"{slide_num}. {item.title}"
    p.font.size = Pt(18)
    p.font.bold = True
    p.space_after = Pt(4)

    # 出典・リンク（小さく）
    meta = slide.shapes.add_textbox(left, Inches(1.0), width, Inches(0.35))
    meta.text_frame.text = f"出典: {item.source} | {item.link}"
    meta.text_frame.paragraphs[0].font.size = Pt(9)
    meta.text_frame.paragraphs[0].font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    y = Inches(1.45)
    row_height = Inches(1.2)

    # リード文
    lead_box = slide.shapes.add_textbox(left, y, width, row_height)
    lead_box.text_frame.word_wrap = True
    add_paragraph(lead_box, "【リード文】", font_size=12, bold=True)
    add_paragraph(lead_box, item.lead, font_size=11)
    y += row_height

    # 背景
    bg_box = slide.shapes.add_textbox(left, y, width, row_height)
    bg_box.text_frame.word_wrap = True
    add_paragraph(bg_box, "【背景】", font_size=12, bold=True)
    add_paragraph(bg_box, item.background, font_size=11)
    y += row_height

    # 論点
    pt_box = slide.shapes.add_textbox(left, y, width, row_height)
    pt_box.text_frame.word_wrap = True
    add_paragraph(pt_box, "【論点】", font_size=12, bold=True)
    add_paragraph(pt_box, item.points, font_size=11)
    y += row_height

    # 影響
    imp_box = slide.shapes.add_textbox(left, y, width, Inches(1.0))
    imp_box.text_frame.word_wrap = True
    add_paragraph(imp_box, "【影響】", font_size=12, bold=True)
    add_paragraph(imp_box, item.impact, font_size=11)


def write_pptx(analyzed: list[AnalyzedNews], output_path: Union[str, Path]) -> Path:
    """
    分析済みニュース一覧を、表紙＋各ニュース1スライドのPPTXに出力する。
    表紙には日付と「AIニュースまとめ」を記載する。
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # 表紙（Blankで自前配置）
    cover = prs.slides.add_slide(prs.slide_layouts[6])
    t = cover.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(1.0))
    t.text_frame.text = "AIニュースまとめ"
    t.text_frame.paragraphs[0].font.size = Pt(44)
    t.text_frame.paragraphs[0].font.bold = True
    d = cover.shapes.add_textbox(Inches(0.5), Inches(3.6), Inches(9), Inches(0.5))
    d.text_frame.text = datetime.now().strftime("%Y年%m月%d日")
    d.text_frame.paragraphs[0].font.size = Pt(18)
    d.text_frame.paragraphs[0].font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    for i, item in enumerate(analyzed, start=1):
        _add_content_slide(prs, item, i)

    prs.save(str(output_path))
    return output_path
