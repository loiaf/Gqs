"""Gera o relatório PDF a partir do Markdown e das evidências locais.

Requer reportlab: python -m pip install reportlab
Execute a partir da raiz: python documentos/gerar_relatorio.py
"""

import re
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "documentos" / "relatorio-tecnico.md"
OUTPUT = ROOT / "output" / "pdf" / "relatorio-tecnico-cadastro-pessoas.pdf"
EVIDENCE = ROOT / "documentos" / "evidencias"


def format_inline(text):
    """Converte a marcação simples usada no relatório para ReportLab."""
    text = escape(text)
    text = re.sub(r'\[([^]]+)\]\((https?://[^)]+)\)', r'<link href="\2" color="#155f99">\1</link>', text)
    text = re.sub(r'&lt;(https?://[^&]+)&gt;', r'<link href="\1" color="#155f99">\1</link>', text)
    return re.sub(r'`([^`]+)`', r'<font name="Courier">\1</font>', text)


def footer(canvas, document):
    """Adiciona número de página."""
    canvas.saveState()
    canvas.setFont("Arial", 8)
    canvas.setFillColor(colors.HexColor("#52606d"))
    canvas.drawString(2 * cm, 1.2 * cm, "Cadastro de Pessoas | Relatório técnico")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, str(document.page))
    canvas.restoreState()


def make_styles():
    """Configura fontes e estilos para a página."""
    pdfmetrics.registerFont(TTFont("Arial", "C:/Windows/Fonts/arial.ttf"))
    pdfmetrics.registerFont(TTFont("Arial-Bold", "C:/Windows/Fonts/arialbd.ttf"))
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ReportTitle", fontName="Arial-Bold", fontSize=19, leading=24,
                              textColor=colors.HexColor("#123c69"), spaceAfter=13))
    styles.add(ParagraphStyle(name="ReportHeading", fontName="Arial-Bold", fontSize=13, leading=17,
                              textColor=colors.HexColor("#155f99"), spaceBefore=12, spaceAfter=6,
                              keepWithNext=True))
    styles.add(ParagraphStyle(name="ReportBody", fontName="Arial", fontSize=9.5, leading=14,
                              spaceAfter=7, allowWidows=0, allowOrphans=0))
    styles.add(ParagraphStyle(name="ReportCode", fontName="Courier", fontSize=8, leading=11,
                              backColor=colors.HexColor("#f1f5f9"), borderPadding=7,
                              spaceBefore=3, spaceAfter=9))
    styles.add(ParagraphStyle(name="Caption", fontName="Arial", fontSize=9, leading=12,
                              textColor=colors.HexColor("#52606d"), spaceBefore=7, spaceAfter=8))
    return styles


def markdown_elements(styles):
    """Monta o corpo sem depender de conversor Markdown externo."""
    elements = []
    text = SOURCE.read_text(encoding="utf-8")
    for block in re.split(r"\n\s*\n", text.strip()):
        if block.startswith("```powershell"):
            lines = block.splitlines()[1:-1]
            elements.append(KeepTogether(Paragraph("<br/>".join(escape(line) for line in lines), styles["ReportCode"])))
        elif block.startswith("# "):
            elements.append(Paragraph(format_inline(block[2:]), styles["ReportTitle"]))
        elif block.startswith("### "):
            elements.append(Paragraph(format_inline(block[4:]), styles["ReportHeading"]))
        elif block.startswith("## "):
            elements.append(Paragraph(format_inline(block[3:]), styles["ReportHeading"]))
        elif block.startswith("- "):
            for line in block.splitlines():
                elements.append(Paragraph("&#8226; " + format_inline(line[2:]), styles["ReportBody"]))
        elif re.match(r"^\d+\. ", block):
            for line in block.splitlines():
                elements.append(Paragraph(format_inline(line), styles["ReportBody"]))
        else:
            elements.append(Paragraph(format_inline(block.replace("\n", " ")), styles["ReportBody"]))
    return elements


def figure(path, title, caption, styles):
    """Apresenta uma captura de tela original em página própria."""
    img = Image(str(path))
    max_width, max_height = 17 * cm, 18.5 * cm
    ratio = min(max_width / img.imageWidth, max_height / img.imageHeight)
    img.drawWidth = img.imageWidth * ratio
    img.drawHeight = img.imageHeight * ratio
    return [PageBreak(), Paragraph(title, styles["ReportHeading"]), Spacer(1, 0.2 * cm), img,
            Paragraph(caption, styles["Caption"])]


def main():
    """Escreve o PDF."""
    styles = make_styles()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.7 * cm, bottomMargin=1.9 * cm,
                            title="Relatório técnico - Cadastro de Pessoas", author="Projeto Integrador")
    story = markdown_elements(styles)
    historical = [
        ("01-inicio.png", "1. Ponto de partida - 02/09/2026", "Captura original da pasta C:\\gqs\\cadastro: arquivo Cadastro.py, identidade Git e commit b2962a4. Essa pasta tem histórico separado do repositório individual apresentado neste relatório."),
        ("02-radon.png", "2. Métricas e complexidade - 14/09/2026", "Captura original das análises Radon e do commit 13a470d. Os nomes dos arquivos e as métricas referem-se à versão histórica."),
        ("03-checklist.png", "3. Checklist de inspeção - 16/09/2026", "Captura original do commit 64c6942, que adiciona o checklist na branch de análise estática."),
        ("04-pylint-antes.png", "4. PyLint antes das correções - 16/09/2026", "A análise inicial registrou 7,55/10 e apontamentos de documentação, nomes e estrutura. A imagem mostra o resultado da execução histórica."),
        ("05-pylint-depois.png", "5. PyLint após correções - 16/09/2026", "A nota passou a 9,93/10. A captura ainda registra um aviso de quebra de linha final; o resultado não era livre de apontamentos."),
        ("06-contributing.png", "6. Padrões de contribuição - 23/09/2026", "Versão histórica de CONTRIBUTING.md: convenções de código e orientação para executar o PyLint."),
        ("07-pylint-10.png", "7. Nova análise PyLint - 23/09/2026", "Execução histórica de pylint cadastro_inspecionado.py, com nota 10,00/10 na configuração daquele momento."),
        ("08-orientacao-objetos.png", "8. Classes, módulos e integração - 06/10/2026", "O gráfico Git mostra commits de reorganização, classe Pessoa, CadastroPessoas, separação da interface e merge 6f5c4d3."),
        ("09-programa.png", "9. Execução do cadastro - 06/10/2026", "Captura histórica da interface de terminal: cadastro, consulta e listagem de uma pessoa na execução local."),
        ("10-pytest.png", "10. Testes automatizados - 14/10/2026", "Dois testes passaram. O aviso de testpaths indica que o PyTest recorreu à busca recursiva naquela configuração histórica."),
        ("11-pre-commit.png", "11. Hook pre-commit - 14/10/2026", "A captura original mostra o hook pytest aprovado após a execução de pre-commit run --all-files."),
        ("12-historico-testes.png", "12. Branch e histórico de testes - 14/10/2026", "O histórico registra a branch aula9/testes-automatizados, a configuração do PyTest no pre-commit e as refatorações anteriores."),
        ("13-historico-individual.png", "13. Histórico do repositório individual - 23/11/2026", "A captura identifica autores e commits, incluindo o merge do PR recebido. Commits de colegas e do projeto-base não são commits próprios."),
    ]
    for filename, title, caption in historical:
        story += figure(EVIDENCE / filename, title, caption, styles)
    story += figure(EVIDENCE / "pr-enviado.png", "14. Pull Request enviado - consulta atual",
                    "Captura do GitHub: contribuição de loiaf ao projeto de Rafael, integrada. A página não apresenta avaliação formal.", styles)
    story += figure(EVIDENCE / "pr-recebido.png", "15. Pull Request recebido - consulta atual",
                    "Captura do GitHub: contribuição de Rafael integrada ao repositório individual de loiaf.", styles)
    story += figure(EVIDENCE / "docker-desktop.png", "16. Docker e MySQL - consulta atual",
                    "Captura local de 30/11/2026: serviços principal e réplica e logs de conexão da réplica.", styles)
    story += figure(EVIDENCE / "qualidade-atual.png", "17. Verificações atuais de qualidade",
                    "Captura fornecida pelo estudante: PyLint 10/10, Radon e hooks PyLint e PyTest aprovados. O pre-commit verificou os arquivos rastreados.", styles)
    story += figure(EVIDENCE / "testes-docker-status-atual.png", "18. Testes, Docker e estado do Git",
                    "Captura fornecida pelo estudante: quatro testes aprovados, dois serviços saudáveis e alterações locais ainda não adicionadas ao Git.", styles)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"PDF gerado: {OUTPUT}")


if __name__ == "__main__":
    main()
