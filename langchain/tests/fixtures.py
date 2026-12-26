"""Tạo file CV giả cho test, không dùng CV thật."""
from pathlib import Path

from docx import Document
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject


def write_pdf(path: Path, pages: list[str | None], password: str | None = None) -> Path:
    """Mỗi phần tử là một trang: chuỗi = trang chữ, None = trang chỉ có hình, "" = trang trắng."""
    writer = PdfWriter()
    for text in pages:
        page = writer.add_blank_page(width=600, height=800)
        if text == "":
            continue
        stream = DecodedStreamObject()
        if text is None:
            stream.set_data(b"0 0 600 800 re f")
        else:
            stream.set_data(f"BT /F1 12 Tf 50 700 Td ({text}) Tj ET".encode("ascii"))
            font = DictionaryObject({
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            })
            page[NameObject("/Resources")] = DictionaryObject({
                NameObject("/Font"): DictionaryObject({NameObject("/F1"): font}),
            })
        page[NameObject("/Contents")] = writer._add_object(stream)
    if password:
        writer.encrypt(password)
    writer.write(str(path))
    return path


def write_docx(path: Path) -> Path:
    doc = Document()
    doc.sections[0].header.paragraphs[0].text = "HEADER"
    doc.sections[0].footer.paragraphs[0].text = "FOOTER"
    doc.add_paragraph("Kinh nghiệm")
    jobs = doc.add_table(rows=3, cols=3)
    jobs.cell(0, 0).merge(jobs.cell(0, 2)).text = "Công ty X"
    jobs.cell(1, 0).merge(jobs.cell(2, 0)).text = "2019 - 2023"
    jobs.cell(1, 1).text = "Backend"
    jobs.cell(2, 1).text = "Backend"
    jobs.cell(1, 2).add_table(rows=1, cols=1).cell(0, 0).text = "NESTED"
    doc.add_paragraph("Học vấn")
    doc.save(str(path))
    return path
