"""Converte relatorio_executivo.md em PDF formatado para entrega."""

import re
from html import escape
from pathlib import Path

from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "relatorio_executivo.md"
OUTPUT = ROOT / "relatorio_executivo.pdf"


def markdown_inline(text):
    """Converte negrito e código inline de forma segura para Paragraph."""
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`(.+?)`", r"<font name='Courier'>\1</font>", text)
    return text


styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="ExecutiveTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=17,
        leading=21,
        spaceAfter=12,
    )
)
styles.add(
    ParagraphStyle(
        name="ExecutiveH2",
        parent=styles["Heading2"],
        fontSize=12,
        leading=15,
        spaceBefore=8,
        spaceAfter=4,
        textColor="#1f4e79",
    )
)
styles.add(
    ParagraphStyle(
        name="ExecutiveBody",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=13,
        spaceAfter=5,
    )
)


def main():
    """Lê o Markdown como fonte e gera o PDF com o mesmo conteúdo."""
    texto = SOURCE.read_text(encoding="utf-8")
    story = []
    for line in texto.splitlines():
        line = line.strip()
        if not line:
            story.append(Spacer(1, 3))
        elif line.startswith("# "):
            story.append(Paragraph(markdown_inline(line[2:]), styles["ExecutiveTitle"]))
        elif line.startswith("## "):
            story.append(Paragraph(markdown_inline(line[3:]), styles["ExecutiveH2"]))
        elif line.startswith("- "):
            story.append(
                Paragraph(
                    "• " + markdown_inline(line[2:]),
                    styles["ExecutiveBody"],
                )
            )
        else:
            story.append(Paragraph(markdown_inline(line), styles["ExecutiveBody"]))

    documento = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=1.7 * cm,
        leftMargin=1.7 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        title="Relatório Executivo - Port Alder",
        author="Projeto Integrador - Ciência de Dados",
    )
    documento.build(story)
    print(f"PDF atualizado: {OUTPUT}")


if __name__ == "__main__":
    main()
