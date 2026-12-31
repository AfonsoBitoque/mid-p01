#!/usr/bin/env python3
"""Relatórios individuais de apresentação do P1 reduzido, em PDF.

Dois documentos, no formato académico usado nas entregas de 15 páginas:
um para o Afonso (logística em Portugal) e outro para o David (comércio na China).
"""

from __future__ import annotations

import html
import json
import subprocess
from pathlib import Path

from relatorio_modelos import (
    Q01,
    Q02,
    Q03,
    Q04,
    anexos_afonso,
    anexos_david,
    comandos,
    conceptual_json as modelo_conceptual_json,
    conceptual_sql as modelo_conceptual_sql,
    conceptual_txt as modelo_conceptual_txt,
    conceptual_xml as modelo_conceptual_xml,
    diagrama_casos_afonso as uc_afonso,
    diagrama_casos_david as uc_david,
    fisico_json_corpo,
    fisico_sql_corpo,
    fisico_txt_corpo,
    fisico_xml_corpo,
    logico_json as modelo_logico_json,
    logico_sql as modelo_logico_sql,
    logico_txt as modelo_logico_txt,
    logico_xml as modelo_logico_xml,
    qualidade_afonso,
    qualidade_david,
)

ROOT = Path(__file__).resolve().parents[1]
QUERIES = json.loads((ROOT / "queries" / "expected_results.json").read_text(encoding="utf-8"))
POR_ID = {q["id"]: q for q in QUERIES}
CHROMIUM = next((c for c in ["/usr/bin/chromium", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"] if Path(c).exists()), "/usr/bin/chromium")

CSS = """
@page {
  size: A4 portrait;
  margin: 20mm 18mm 18mm 18mm;
  @top-left {
    font-family: "Times New Roman", "Liberation Serif", serif;
    font-size: 8pt;
    font-style: italic;
    color: #222;
    content: string(doctitulo);
  }
  @top-right {
    font-family: "Times New Roman", "Liberation Serif", serif;
    font-size: 8pt;
    font-style: italic;
    color: #222;
    content: string(docsub);
  }
  @bottom-left {
    font-family: "Times New Roman", "Liberation Serif", serif;
    font-size: 8pt;
    content: "Universidade do Algarve, Mestrado em Engenharia Informática, 2026/2027";
  }
  @bottom-right {
    font-family: "Times New Roman", "Liberation Serif", serif;
    font-size: 9pt;
    content: counter(page);
  }
}
@page:first {
  margin: 14mm 16mm 14mm 16mm;
  @top-left { content: none; }
  @top-right { content: none; }
  @bottom-left { content: none; }
  @bottom-right { content: none; }
}
* { box-sizing: border-box; }
html, body {
  margin: 0;
  padding: 0;
  font-family: "Times New Roman", "Liberation Serif", "Noto Serif CJK SC", serif;
  font-size: 12pt;
  line-height: 1.5;
  color: #000;
}
h1 {
  string-set: doctitulo content();
  font-size: 13pt;
  line-height: 1.2;
  margin: 11pt 0 4pt 0;
  padding-bottom: 2px;
  border-bottom: 0.8pt solid #000;
  page-break-after: avoid;
  text-transform: uppercase;
}
h1.silencio { string-set: none; }
h2 {
  font-size: 12pt;
  margin: 8pt 0 3pt 0;
  page-break-after: avoid;
}
p { margin: 0 0 6pt 0; text-align: justify; }
p.esquerda { text-align: left; }
h1.inicio { page-break-before: always; }
h2.refs { page-break-before: always; }
ul, ol { margin: 0 0 6pt 18px; padding: 0; }
li { margin: 0 0 2pt 0; }
.capa {
  min-height: 255mm;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  text-align: center;
  page-break-after: always;
}
.capa h1 {
  border: none;
  text-transform: uppercase;
  font-size: 15pt;
  line-height: 1.25;
  margin: 0;
  padding: 0;
}
.univ { font-size: 13.5pt; font-weight: 700; letter-spacing: 0.3px; }
.fac { font-size: 11.5pt; font-weight: 700; margin-top: 3px; }
.dep { font-size: 10.5pt; margin-top: 2px; }
.sub { font-size: 11.5pt; font-style: italic; margin-top: 10px; line-height: 1.35; }
.nome { font-size: 13pt; font-weight: 700; margin-top: 8px; }
.meta { font-size: 11pt; line-height: 1.4; margin-top: 8px; }
.farro { font-size: 12pt; font-weight: 700; }
.legenda { font-size: 9pt; font-weight: 700; margin: 7pt 0 2pt 0; page-break-after: avoid; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 0 0 7pt 0;
  font-size: 8pt;
  line-height: 1.2;
  page-break-inside: avoid;
}
th, td {
  border-bottom: 0.4pt solid #bbb;
  padding: 2px 4px;
  vertical-align: top;
  text-align: left;
}
th { border-bottom: 0.8pt solid #000; background: #f3f3f3; font-weight: 700; }
table.grosso { border-top: 1pt solid #000; border-bottom: 1pt solid #000; }
pre {
  font-family: "Liberation Mono", "Courier New", monospace;
  font-size: 8pt;
  line-height: 1.25;
  background: #fafafa;
  border: 0.5pt solid #666;
  padding: 4px 6px;
  margin: 2pt 0 7pt 0;
  white-space: pre-wrap;
  page-break-inside: avoid;
}
pre.longo {
  font-size: 7pt;
  line-height: 1.15;
  page-break-inside: auto;
}
h3 {
  font-size: 11.5pt;
  margin: 7pt 0 2pt 0;
  page-break-after: avoid;
}
code { font-family: "Liberation Mono", "Courier New", monospace; font-size: 8.5pt; }
a { color: #1a0dab; text-decoration: underline; }
.toc { margin: 2pt 0 6pt 0; }
.toc div { display: flex; gap: 8px; font-size: 10.5pt; line-height: 1.35; }
.nota { font-size: 10pt; }
.figura { page-break-inside: avoid; margin: 2pt 0 8pt 0; }
.figura svg { width: 100%; height: auto; display: block; }
h1.anexo { page-break-before: always; }
pre.modelo { font-size: 6.7pt; line-height: 1.16; }
table.modelo { page-break-inside: auto; font-size: 7pt; }
.qid { font-variant-numeric: tabular-nums; white-space: nowrap; }
"""


def e(valor) -> str:
    if isinstance(valor, int) and abs(valor) >= 1000:
        texto = f"{valor:,}".replace(",", " ")
    else:
        texto = str(valor)
    return html.escape(texto)


def ligacao(relativo: str, rotulo: str | None = None, pasta: bool = False) -> str:
    nome = rotulo or relativo.rsplit("/", 1)[-1]
    tipo = "tree" if pasta else "blob"
    url = f"https://github.com/AfonsoBitoque/mid-p01/{tipo}/main/{relativo}"
    return f'<a href="{html.escape(url, quote=True)}">{html.escape(nome)}</a>'


def tabela(
    legenda: str,
    linhas: list[dict],
    colunas: list[str] | None = None,
    html_cols: set[str] | None = None,
) -> str:
    if not linhas:
        return ""
    colunas = colunas or list(linhas[0].keys())
    html_cols = html_cols or set()
    cab = "".join(f"<th>{e(c)}</th>" for c in colunas)
    corpo = []
    for linha in linhas:
        tds = []
        for c in colunas:
            valor = linha.get(c, "")
            tds.append(f"<td>{valor if c in html_cols else e(valor)}</td>")
        corpo.append(f"<tr>{''.join(tds)}</tr>")
    return (
        f'<div class="legenda">{html.escape(legenda)}</div>'
        f'<table class="grosso"><thead><tr>{cab}</tr></thead>'
        f"<tbody>{''.join(corpo)}</tbody></table>"
    )


def quadro_query(qid: str, comentario: str, codigo: str | None = None) -> str:
    q = POR_ID[qid]
    bloco = (
        f'<h2><span class="qid">{e(qid)}</span>. {e(q["titulo"])}</h2>'
        f"<p><b>{e(q['dificuldade'])}.</b> {e(q['responsavel'])}. {comentario}</p>"
    )
    if codigo:
        bloco += f'<pre class="longo">{html.escape(codigo)}</pre>'
    bloco += tabela(
        f"Resultado de {qid} ({len(q['linhas'])} linha(s)).",
        q["linhas"],
    )
    return bloco


def expedicoes() -> str:
    linhas = [
        ["CN-2026-001", "CALB para CALB Portugal", "3 000 células, FOB, 186 000 USD", "COSU6123457", "Sines, com atraso"],
        ["CN-2026-002", "BYD para Salvador Caetano", "40 packs, CIF, 340 000 USD", "COSU7700011", "Leixões, sem incidente"],
        ["CN-2026-003", "Yiwu para a Varziela", "20 000 calças, FCA, 960 000 CNY", "CIMYIWU2026088", "Entroncamento, inspeção"],
        ["CN-2026-004", "DJI para a Worten", "500 drones, CIP, 155 000 USD", "784-12345678", "Lisboa, peso bruto"],
        ["CN-2026-005", "Douro para Xangai", "6 000 garrafas, CIF, 48 000 EUR", "MEDU4455667", "Sai de Leixões, frio"],
    ]
    dicts = [
        {"Contrato": a, "Partes": b, "Mercadoria": c, "Documento": d, "Em Portugal": f}
        for a, b, c, d, f in linhas
    ]
    return tabela("Tabela 2. As cinco expedições que ligam os dois subtópicos.", dicts)


def heterogeneidade() -> str:
    linhas = [
        ["Data", "Sintático", "2026-03-12", "12/03/2026", "ISO 8601"],
        ["Peso", "Semântico", "jin (1 jin = 0,5 kg)", "kg", "Converter para kg"],
        ["Drone", "Semântico", "200 kg líquidos", "860 kg brutos", "Guardar os dois"],
        ["Guia aérea", "Sintático", "AWB78412345678", "784-12345678", "Comparar sem hífen"],
        ["Empresa", "Estrutural", "USCC de 18 caracteres", "EORI PT", "Ligação no contrato"],
        ["Estado", "Semântico", "Released, Inspected, Pending", "descarregado, embarcado, entregue", "Vocabulário global"],
        ["Porto", "Semântico", "UN/LOCODE", "UN/LOCODE e o código PTENT", "Código e nome"],
        ["Moeda", "Semântico", "USD, CNY ou EUR", "A logística não tem valor", "Euro da liquidação"],
    ]
    dicts = [
        {"Conflito": a, "Tipo": b, "China, David": c, "Portugal, Afonso": d, "Regra para o P2": f}
        for a, b, c, d, f in linhas
    ]
    return tabela("Tabela 6. Heterogeneidade que o P2 tem de resolver.", dicts)


def capa(nome: str, numero: str, colega: str, colega_num: str, subtitulo: str) -> str:
    return f"""
    <section class="capa">
      <div>
        <div class="univ">UNIVERSIDADE DO ALGARVE</div>
        <div class="fac">FACULDADE DE CIÊNCIAS E TECNOLOGIA</div>
        <div class="dep">Departamento de Engenharia Eletrónica e Informática</div>
      </div>
      <div>
        <h1 class="silencio">Modelação de fontes de dados heterogéneas no comércio e na logística entre a China e Portugal</h1>
        <div class="sub">{html.escape(subtitulo)}</div>
      </div>
      <div>
        <div class="nome">{html.escape(nome.upper())}</div>
        <div class="meta">{html.escape(numero)}</div>
        <div class="meta">Trabalho de grupo com {html.escape(colega)} ({html.escape(colega_num)})</div>
        <div class="meta">Relatório do Projeto P1 da unidade curricular de<br><b>Modelação e Integração de Dados</b> (14741095)<br>Mestrado em Engenharia Informática</div>
        <div class="meta">Trabalho efetuado sob a orientação da<br><b>Professora Doutora Paula Cristina Negrão Ventura Martins</b></div>
      </div>
      <div class="farro">FARO<br>2026</div>
    </section>
    """


def frente(sumario: str, abstract: str, indice: list[tuple[str, str]]) -> str:
    linhas = "".join(f"<div><span>{html.escape(t)}</span></div>" for t, _ in indice)
    return f"""
    <h1 class="silencio">Declaração, sumário e índice</h1>
    <p><b>Declaração de autoria.</b> Declaro ser o autor deste trabalho, que é original. Os autores e os trabalhos consultados estão citados no texto e constam das referências. O colega de grupo é responsável pelo subtópico complementar, identificado ao longo do relatório.</p>
    <p><b>Copyright em nome do autor, Universidade do Algarve.</b> A Universidade reserva para si o direito de arquivar, reproduzir e publicar a obra, e de a divulgar para fins educacionais ou de investigação, com o devido crédito ao autor.</p>
    <p><b>Sumário.</b> {sumario} <b>Palavras-chave.</b> Integração de dados, fontes heterogéneas, logística, comércio internacional, SQL, JSON, XML.</p>
    <p><b>Abstract.</b> {abstract} <b>Keywords.</b> Data integration, heterogeneous sources, logistics, international trade, SQL, JSON, XML.</p>
    <h2>Índice</h2>
    <div class="toc">{linhas}</div>
    """


def especificacao_consultas() -> str:
    linhas = [
        ["Filtragem", "Contentores por porto e estado", "Q01", "Simples", "Afonso"],
        ["Agregação", "Documentos, km e alertas por transitário", "Q02", "Intermédia", "Afonso"],
        ["Filtragem", "Contratos de exportação por moeda e valor", "Q03", "Simples", "David"],
        ["Agregação", "Euros liquidados e certificados válidos", "Q04", "Intermédia", "David"],
        ["Relação entre fontes", "Declaração chinesa e conhecimento", "Q05", "Simples", "Grupo"],
        ["Relação entre fontes", "Porto de descarga de um contrato", "Q06", "Simples", "Grupo"],
        ["Agregação", "Euros por quilograma à chegada", "Q07", "Intermédia", "Grupo"],
        ["Relação e agregação", "Contentores por porto e por HS6", "Q08", "Intermédia", "Grupo"],
        ["Cruzamento", "Jin e kg, com incidentes dos textos", "Q09", "Complexa", "Grupo"],
        ["Cruzamento", "Dias entre declaração e marco logístico", "Q10", "Complexa", "Grupo"],
        ["Cruzamento", "Carga com certificado válido", "Q11", "Complexa", "Grupo"],
        ["Cruzamento", "Valor, peso e incidentes por modo", "Q12", "Complexa", "Grupo"],
    ]
    return tabela(
        "Especificação das consultas. Filtragem, agregação, relações e cruzamento ficam aqui, e não nos requisitos funcionais.",
        [{"Operação": a, "O que a consulta faz": b, "Consulta": f'<span class="qid">{c}</span>', "Nível": d, "Quem": e} for a, b, c, d, e in linhas],
        html_cols={"Consulta"},
    )


def glossario() -> str:
    linhas = [
        ["USCC", "Identificador da empresa chinesa, 18 caracteres"],
        ["EORI", "Identificador do operador na União Europeia. Nesta amostra começa por PT"],
        ["HS6 e HS10", "Raiz aduaneira comum de 6 dígitos e código chinês de 10"],
        ["BL, AWB, CIM", "Conhecimento marítimo, guia aérea e carta de porte ferroviária"],
        ["Jin", "Unidade de peso usada na fatura chinesa. 1 jin = 0,5 kg"],
        ["Incoterm", "Quem paga o transporte e onde muda a responsabilidade. FOB, CIF, FCA, CIP"],
        ["Liquidação", "Conversão do valor da fatura para euros, já feita no lado chinês"],
        ["AEO e OEA", "Estatuto de operador autorizado, na China e em Portugal"],
    ]
    return tabela("Tabela 5. Glossário mínimo para a discussão.", [{"Termo": a, "Sentido neste trabalho": b} for a, b in linhas])


def figura(legenda: str, svg: str) -> str:
    return f'<div class="figura"><div class="legenda">{html.escape(legenda)}</div>{svg}</div>'


def _marca(nome: str) -> str:
    return (
        f'<marker id="{nome}" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto">'
        f'<path d="M0,0 L7,3 L0,6 Z" fill="#000"/></marker>'
    )


def _caixa(x, y, w, h, titulo, sub="") -> str:
    meio = y + (28 if sub else h / 2 + 4)
    bloco = (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="1.2"/>'
        f'<text x="{x + w / 2}" y="{meio if not sub else y + 20}" text-anchor="middle" '
        f'font-size="13" font-family="Liberation Serif, Times New Roman, serif">{html.escape(titulo)}</text>'
    )
    if sub:
        bloco += (
            f'<text x="{x + w / 2}" y="{y + 38}" text-anchor="middle" font-size="11" '
            f'font-family="Liberation Serif, Times New Roman, serif">{html.escape(sub)}</text>'
        )
    return bloco


def _linha(x1, y1, x2, y2, marca: str) -> str:
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="1.15" '
        f'marker-end="url(#{marca})"/>'
    )


def _actor(x: int, y: int, nome: str) -> str:
    return (
        f'<circle cx="{x}" cy="{y}" r="12" fill="none" stroke="#000" stroke-width="1.2"/>'
        f'<line x1="{x}" y1="{y + 12}" x2="{x}" y2="{y + 42}" stroke="#000" stroke-width="1.2"/>'
        f'<line x1="{x - 18}" y1="{y + 26}" x2="{x + 18}" y2="{y + 26}" stroke="#000" stroke-width="1.2"/>'
        f'<line x1="{x}" y1="{y + 42}" x2="{x - 16}" y2="{y + 66}" stroke="#000" stroke-width="1.2"/>'
        f'<line x1="{x}" y1="{y + 42}" x2="{x + 16}" y2="{y + 66}" stroke="#000" stroke-width="1.2"/>'
        f'<text x="{x}" y="{y + 86}" text-anchor="middle" font-size="12" '
        f'font-family="Liberation Serif, Times New Roman, serif">{html.escape(nome)}</text>'
    )


def _elipse(cx: int, cy: int, texto: str, rx: int = 168) -> str:
    return (
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="22" fill="#fff" stroke="#000"/>'
        f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-size="12" '
        f'font-family="Liberation Serif, Times New Roman, serif">{html.escape(texto)}</text>'
    )


def diagrama_casos_afonso() -> str:
    svg = f"""
    <svg viewBox="0 0 740 340" xmlns="http://www.w3.org/2000/svg">
      <defs>{_marca("seta-uc-af")}</defs>
      {_actor(62, 28, "Transitário")}
      {_actor(62, 168, "Operador portuário")}
      {_actor(678, 96, "Transportador")}
      {_elipse(390, 36, "Registar operador")}
      {_elipse(390, 92, "Emitir conhecimento")}
      {_elipse(390, 148, "Gerir contentor")}
      {_elipse(390, 204, "Registar escala")}
      {_elipse(390, 260, "Registar percurso")}
      {_elipse(390, 316, "Registar ocorrência")}
      {_linha(92, 50, 222, 36, "seta-uc-af")}
      {_linha(92, 70, 222, 92, "seta-uc-af")}
      {_linha(92, 90, 222, 148, "seta-uc-af")}
      {_linha(92, 190, 222, 204, "seta-uc-af")}
      {_linha(92, 210, 222, 148, "seta-uc-af")}
      {_linha(648, 130, 558, 260, "seta-uc-af")}
      {_linha(92, 230, 222, 316, "seta-uc-af")}
    </svg>
    """
    return figura(
        "Figura 1. Casos de uso do sistema de logística em Portugal. O sistema integrado dos dois subtópicos fica para o P2.",
        svg,
    )


def diagrama_casos_david() -> str:
    svg = f"""
    <svg viewBox="0 0 740 340" xmlns="http://www.w3.org/2000/svg">
      <defs>{_marca("seta-uc-dv")}</defs>
      {_actor(70, 36, "Empresa exportadora")}
      {_actor(70, 190, "Banco")}
      {_actor(670, 110, "CCPIT")}
      {_elipse(390, 36, "Registar contrato")}
      {_elipse(390, 92, "Emitir fatura")}
      {_elipse(390, 148, "Declarar mercadoria")}
      {_elipse(390, 204, "Liquidar divisa")}
      {_elipse(390, 260, "Abrir carta de crédito")}
      {_elipse(390, 316, "Emitir certificado")}
      {_linha(108, 60, 222, 36, "seta-uc-dv")}
      {_linha(108, 80, 222, 92, "seta-uc-dv")}
      {_linha(108, 100, 222, 148, "seta-uc-dv")}
      {_linha(108, 214, 222, 204, "seta-uc-dv")}
      {_linha(108, 234, 222, 260, "seta-uc-dv")}
      {_linha(640, 140, 558, 316, "seta-uc-dv")}
    </svg>
    """
    return figura(
        "Figura 1. Casos de uso do sistema de comércio na China. O sistema integrado dos dois subtópicos fica para o P2.",
        svg,
    )


def conceptual_json() -> str:
    svg = f"""
    <svg viewBox="0 0 740 340" xmlns="http://www.w3.org/2000/svg">
      <defs>{_marca("seta-cjson")}</defs>
      {_caixa(16, 20, 150, 48, "Porto")}
      {_caixa(210, 20, 160, 48, "Escala")}
      {_caixa(450, 20, 170, 48, "Contentor")}
      {_caixa(16, 150, 150, 48, "Operador")}
      {_caixa(210, 150, 160, 48, "Conhecimento")}
      {_caixa(450, 150, 170, 48, "Carga aérea")}
      {_caixa(210, 270, 160, 48, "Percurso")}
      {_caixa(450, 270, 170, 48, "Armazém")}
      {_linha(166, 44, 210, 44, "seta-cjson")}
      {_linha(370, 44, 450, 44, "seta-cjson")}
      {_linha(166, 174, 210, 174, "seta-cjson")}
      <line x1="370" y1="166" x2="450" y2="166" stroke="#000" stroke-width="1.15" stroke-dasharray="4 3"/>
      {_linha(290, 198, 290, 270, "seta-cjson")}
      {_linha(370, 294, 450, 294, "seta-cjson")}
      <polyline points="370,174 420,174 420,68 450,68" fill="none" stroke="#000" stroke-width="1.15" marker-end="url(#seta-cjson)"/>
      <text x="172" y="36" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 N</text>
      <text x="384" y="36" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 N</text>
      <text x="172" y="166" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 N</text>
      <text x="378" y="158" font-size="11" font-family="Liberation Serif, Times New Roman, serif">alternativa</text>
      <text x="296" y="236" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 N</text>
      <text x="384" y="286" font-size="11" font-family="Liberation Serif, Times New Roman, serif">N 1</text>
      <text x="424" y="110" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 N</text>
    </svg>
    """
    return figura(
        "Figura 2. Modelo conceptual da logística estruturada. Entidades e cardinalidades, sem tecnologia de armazenamento.",
        svg,
    )


def conceptual_txt() -> str:
    svg = f"""
    <svg viewBox="0 0 740 120" xmlns="http://www.w3.org/2000/svg">
      <defs>{_marca("seta-ctxt")}</defs>
      {_caixa(16, 30, 180, 48, "Documento", "um ficheiro, uma ocorrência")}
      {_caixa(280, 30, 170, 48, "Ocorrência", "data, local, gravidade")}
      {_caixa(530, 30, 190, 48, "Documento de transporte", "e os contentores citados")}
      {_linha(196, 54, 280, 54, "seta-ctxt")}
      {_linha(450, 54, 530, 54, "seta-ctxt")}
      <text x="210" y="46" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 1</text>
      <text x="462" y="46" font-size="11" font-family="Liberation Serif, Times New Roman, serif">N 1</text>
    </svg>
    """
    return figura(
        "Figura 3. Modelo conceptual do texto operacional. Uma ocorrência refere um documento de transporte.",
        svg,
    )


def conceptual_sql() -> str:
    svg = f"""
    <svg viewBox="0 0 740 250" xmlns="http://www.w3.org/2000/svg">
      <defs>{_marca("seta-csql")}</defs>
      {_caixa(16, 20, 155, 48, "Empresa")}
      {_caixa(210, 20, 155, 48, "Contrato")}
      {_caixa(400, 20, 145, 48, "Fatura")}
      {_caixa(575, 20, 145, 48, "Declaração")}
      {_caixa(16, 150, 155, 48, "Pauta")}
      {_caixa(210, 150, 155, 48, "Produto")}
      {_caixa(400, 150, 145, 48, "Linha")}
      {_caixa(575, 150, 145, 48, "Liquidação")}
      {_linha(171, 44, 210, 44, "seta-csql")}
      {_linha(365, 44, 400, 44, "seta-csql")}
      {_linha(545, 44, 575, 44, "seta-csql")}
      {_linha(171, 174, 210, 174, "seta-csql")}
      {_linha(365, 174, 400, 174, "seta-csql")}
      {_linha(472, 68, 472, 150, "seta-csql")}
      {_linha(647, 68, 647, 150, "seta-csql")}
      <polyline points="171,60 190,60 190,166 210,166" fill="none" stroke="#000" stroke-width="1.15" marker-end="url(#seta-csql)"/>
      <text x="176" y="36" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 N</text>
      <text x="368" y="36" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 N</text>
      <text x="548" y="36" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 1</text>
      <text x="176" y="166" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 N</text>
      <text x="368" y="166" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 N</text>
      <text x="478" y="116" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 N</text>
      <text x="654" y="116" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 1</text>
      <text x="194" y="112" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 N</text>
    </svg>
    """
    return figura(
        "Figura 2. Modelo conceptual do comércio estruturado. Entidades e cardinalidades, sem nomes de tabelas.",
        svg,
    )


def conceptual_xml() -> str:
    svg = f"""
    <svg viewBox="0 0 740 220" xmlns="http://www.w3.org/2000/svg">
      <defs>{_marca("seta-cxml")}</defs>
      {_caixa(16, 24, 200, 48, "Especificação", "de um produto")}
      {_caixa(280, 24, 170, 48, "Atributo", "nome e valor")}
      {_caixa(510, 24, 210, 48, "Certificado de origem", "de uma fatura")}
      {_caixa(16, 140, 200, 48, "Carta de crédito", "de um contrato")}
      {_caixa(280, 140, 170, 48, "Documento exigido")}
      {_caixa(510, 140, 210, 48, "Feira", "com participações")}
      {_linha(216, 48, 280, 48, "seta-cxml")}
      {_linha(216, 164, 280, 164, "seta-cxml")}
      <text x="226" y="40" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 N</text>
      <text x="226" y="156" font-size="11" font-family="Liberation Serif, Times New Roman, serif">1 N</text>
    </svg>
    """
    return figura(
        "Figura 3. Modelo conceptual dos documentos comerciais de estrutura variável. A ligação ao comércio estruturado é o identificador de negócio, não uma chave estrangeira.",
        svg,
    )


def logico_json() -> str:
    return tabela(
        "Modelo lógico das coleções. Objetos, arrays, tipos e referências entre documentos.",
        [
            {"Coleção": "operadores_logisticos", "Estrutura": "Objeto com eori, nif, nome e tipo em texto, oea booleano, e modos como array de texto", "Referência": "O EORI é citado pelos conhecimentos, percursos e carga aérea"},
            {"Coleção": "portos_terminais", "Estrutura": "Objeto com unlocode, nome, tipo e autoridade. codigo_interno só quando o código não é UN/LOCODE", "Referência": "O unlocode é citado pelas escalas, conhecimentos e contentores"},
            {"Coleção": "escalas_navios", "Estrutura": "Objeto com navio, imo, viagem, porto, sentido, eta e etd. numeros_bl é um array de texto", "Referência": "Cada elemento de numeros_bl aponta a um conhecimento. porto aponta a um porto"},
            {"Coleção": "conhecimentos_embarque", "Estrutura": "Objeto com numero_bl, tipo de documento, sentido, contrato, partes, portos, data e incoterm", "Referência": "eori_transitario aponta a um operador. Os portos apontam a portos_terminais"},
            {"Coleção": "contentores", "Estrutura": "Objeto com numero, tipo ISO, porto, estado e peso_carga_kg numérico. escala_id pode ser nulo", "Referência": "numero_bl aponta a um conhecimento. escala_id aponta a uma escala"},
            {"Coleção": "percursos_terrestres", "Estrutura": "Objeto com modo, origem, destino, data e km numérico", "Referência": "numero_bl, numero_contentor, eori_transportador e destino apontam a conhecimento, contentor, operador e armazém"},
            {"Coleção": "armazens", "Estrutura": "Objeto com nome, tipo, nó e capacidade_teu numérica", "Referência": "O identificador é o destino do percurso"},
            {"Coleção": "cargas_aereas", "Estrutura": "Objeto próprio, com numero_awb, numero_bl_integracao, contrato, aeroportos, voo, data, estado e peso_bruto_kg", "Referência": "eori_transitario aponta a um operador. Não há contentor"},
        ],
    )


def logico_txt() -> str:
    return (
        "<p>Cada ocorrência é um ficheiro de prosa. O nome do ficheiro diz o tipo: protesto, diário de bordo, telemetria ou ofício. O corpo identifica o porto em texto e em código, a data em DD/MM/AAAA, o documento de transporte e os contentores. A última linha é sempre a gravidade. Não há campos marcados. A estrutura lógica é a regra que os recupera.</p>"
        + tabela(
            "Regras de extração da fonte de texto. Uma expressão, um elemento, um tipo.",
            [
                {"Elemento": "numero_bl", "Regra": "Uma só ocorrência de COSU e sete dígitos, MEDU e sete dígitos, ou CIM seguido de letras e dígitos", "Tipo": "string"},
                {"Elemento": "contentores", "Regra": "Quatro letras e sete dígitos, excluindo o que já foi lido como documento de transporte", "Tipo": "array de string"},
                {"Elemento": "data", "Regra": "Primeira data DD/MM/AAAA", "Tipo": "string"},
                {"Elemento": "local", "Regra": "Primeiro código PT e três letras", "Tipo": "string"},
                {"Elemento": "gravidade", "Regra": "Linha Gravidade: alta, media, média ou nenhuma. média normaliza-se para media", "Tipo": "string"},
                {"Elemento": "incidente", "Regra": "Verdadeiro se a gravidade é alta ou media", "Tipo": "boolean"},
            ],
        )
    )


def logico_sql() -> str:
    return tabela(
        "Modelo lógico relacional. Chave primária, chaves estrangeiras e restrições de integridade.",
        [
            {"Relação": "cn_empresas", "Chave": "uscc", "Integridade": "Tipo de propriedade e nível AEO pertencem a listas fechadas"},
            {"Relação": "cn_pauta_hs", "Chave": "hs_10", "Integridade": "Percentagens de direito, IVA e reembolso não negativas"},
            {"Relação": "cn_produtos", "Chave": "sku", "Integridade": "uscc referencia a empresa e hs_10 referencia a pauta. Peso positivo"},
            {"Relação": "cn_contratos", "Chave": "numero_contrato", "Integridade": "uscc_parte_cn referencia a empresa. Sentido, incoterm e moeda em listas fechadas. O EORI português não é chave estrangeira"},
            {"Relação": "cn_faturas", "Chave": "numero_fatura", "Integridade": "numero_contrato referencia o contrato. numero_bl é único. Moeda fechada e valor positivo"},
            {"Relação": "cn_fatura_linhas", "Chave": "linha_id", "Integridade": "numero_fatura referencia a fatura e sku referencia o produto. Quantidade, preço e peso positivos"},
            {"Relação": "cn_declaracoes", "Chave": "numero_declaracao", "Integridade": "numero_fatura referencia a fatura e é único, logo uma declaração por fatura. Sentido e estado em listas fechadas"},
            {"Relação": "cn_liquidacoes_cambiais", "Chave": "liquidacao_id", "Integridade": "numero_fatura referencia a fatura e é único, logo uma liquidação por fatura. Montantes e taxa positivos"},
        ],
    )


def logico_xml() -> str:
    return tabela(
        "Modelo lógico hierárquico. Elementos, atributos, tipos e cardinalidades.",
        [
            {"Documento": "Especificações", "Estrutura": "Uma ou mais especificações. Cada uma tem o atributo sku obrigatório, uma categoria e um ou mais atributos com nome obrigatório e conteúdo textual", "Cardinalidade": "especificacao 1..N, atributo 1..N"},
            {"Documento": "Certificados", "Estrutura": "Um ou mais certificados. Atributos numero e estado, este último limitado a valido, por_confirmar ou expirado. Filhos: fatura, sku, hs6, datas de emissão e validade, emissor", "Cardinalidade": "certificado 1..N"},
            {"Documento": "Cartas de crédito", "Estrutura": "Um ou mais créditos, com numero obrigatório. Filhos: contrato, moeda, montante decimal, norma e uma lista de documentos exigidos", "Cardinalidade": "credito 1..N, documento 1..N"},
            {"Documento": "Feiras", "Estrutura": "Uma ou mais feiras, com nome, edição e ano inteiro, todos obrigatórios. Cada feira tem uma ou mais participações, com uscc, contacto, moeda e valor indicativo", "Cardinalidade": "feira 1..N, participacao 1..N"},
        ],
    )


def _ficheiros(legenda: str, intro: str, itens: list[tuple[str, str]]) -> str:
    linhas = [{"Ficheiro": ligacao(caminho), "Conteúdo": texto} for caminho, texto in itens]
    return "<p>" + intro + "</p>" + tabela(legenda, linhas, html_cols={"Ficheiro"})


def fisico_json() -> str:
    base = "Afonso_Bitoque_Logistica_Portugal/data/mongodb"
    return _ficheiros(
        "Modelo físico da fonte A1. Cada ligação abre a coleção gravada no repositório.",
        "O modelo físico é o documento gravado. Cada coleção é um array JSON. O contentor das células, por exemplo, está em contentores.json e traz o conhecimento COSU6123457 e a escala ESC-014.",
        [
            (f"{base}/operadores_logisticos.json", "Cinco operadores, com o array de modos"),
            (f"{base}/portos_terminais.json", "Cinco portos e terminais, incluindo PTENT com código interno"),
            (f"{base}/escalas_navios.json", "Três escalas, com o array de conhecimentos"),
            (f"{base}/conhecimentos_embarque.json", "Quatro conhecimentos, marítimos e ferroviário"),
            (f"{base}/contentores.json", "Cinco contentores, com peso, estado e referências"),
            (f"{base}/percursos_terrestres.json", "Cinco percursos até ao armazém"),
            (f"{base}/armazens.json", "Quatro armazéns"),
            (f"{base}/cargas_aereas.json", "A guia aérea, com hífen e com a chave sem hífen"),
        ],
    )


def fisico_txt() -> str:
    base = "Afonso_Bitoque_Logistica_Portugal/data/nao_estruturado"
    return _ficheiros(
        "Modelo físico da fonte A2. Cada ligação abre o texto gravado.",
        "Cada ocorrência é um ficheiro de prosa. O protesto de Sines nomeia o conhecimento COSU6123457, o contentor CSNU1234567 e a gravidade alta. A extração que devolve esses campos está no script ligado na última linha.",
        [
            (f"{base}/01_protesto_maritimo_sines.txt", "Protesto, gravidade alta"),
            (f"{base}/02_diario_bordo_leixoes.txt", "Diário de bordo, gravidade nenhuma"),
            (f"{base}/03_telemetria_frio_vinho.txt", "Telemetria de frio, gravidade média"),
            (f"{base}/04_oficio_at_textil_entroncamento.txt", "Ofício da AT, gravidade alta"),
            ("src/extract_unstructured.py", "Regras que leem estes quatro ficheiros"),
        ],
    )


def fisico_sql() -> str:
    base = "David_Rodrigues_Comercio_China"
    return _ficheiros(
        "Modelo físico da fonte D1. Criação, carga e base já povoada.",
        "O script de criação declara as oito tabelas, as chaves e as restrições. A carga escreve os cinco registos de cada tabela. A base SQLite é o resultado já gravado.",
        [
            (f"{base}/database/schema.sql", "Script de criação da base"),
            (f"{base}/database/seed.sql", "Script de carga das cinco expedições"),
            (f"{base}/data/comercio_china.sqlite", "Base povoada que as consultas leem"),
        ],
    )


def fisico_xml() -> str:
    base = "David_Rodrigues_Comercio_China"
    return _ficheiros(
        "Modelo físico da fonte D2. Esquema XSD e documentos preenchidos.",
        "O XSD fecha a estrutura dos quatro documentos. Os XML são os documentos preenchidos. A ficha da célula traz química LFP, 280 Ah e número ONU 3480. O certificado do vinho está no segundo ficheiro, com estado por confirmar.",
        [
            (f"{base}/models/comercio_china.xsd", "Esquema dos quatro tipos de documento"),
            (f"{base}/data/xml/01_especificacoes_produto.xml", "Cinco fichas, com atributos diferentes por produto"),
            (f"{base}/data/xml/02_certificados_origem.xml", "Seis certificados, incluindo o do vinho por confirmar"),
            (f"{base}/data/xml/03_creditos_documentarios.xml", "Três cartas de crédito e a lista de documentos de cada uma"),
            (f"{base}/data/xml/04_feiras_comerciais.xml", "Canton Fair e CIIE, com as participações"),
        ],
    )



def fontes_quatro() -> str:
    return (
        "<h2>As quatro fontes do grupo</h2>"
        "<p>O enunciado pede duas fontes heterogéneas por aluno e, no conjunto, pelo menos duas tecnologias de gestão de dados. Há quatro fontes e quatro tecnologias. Nenhuma base aponta por chave estrangeira para a outra. O contrato, o documento de transporte e o EORI são os pontos de encontro.</p>"
        + tabela(
            "As quatro fontes, a tecnologia e o aluno responsável.",
            [
                {"Fonte": "A1", "Aluno": "Afonso Bitoque", "Tecnologia": "JSON, coleções no formato MongoDB", "Porquê": "Uma escala traz vários BL e um operador trabalha vários modos."},
                {"Fonte": "A2", "Aluno": "Afonso Bitoque", "Tecnologia": "Texto livre", "Porquê": "Protesto, diário, telemetria e ofício chegam em prosa."},
                {"Fonte": "D1", "Aluno": "David Rodrigues", "Tecnologia": "SQL em 3FN, SQLite", "Porquê": "Contrato, fatura e linha têm totais que têm de fechar."},
                {"Fonte": "D2", "Aluno": "David Rodrigues", "Tecnologia": "XML com XSD", "Porquê": "A ficha técnica muda de atributos conforme o produto."},
            ],
        )
    )


def qualidade_e_restricoes() -> str:
    return (
        "<h2>Atributos de qualidade do sistema</h2>"
        "<p>Além da qualidade dos registos, o enunciado pede atributos de qualidade do sistema. Estes quatro são os que a implementação garante já no P1.</p>"
        + tabela(
            "Atributos de qualidade.",
            [
                {"Atributo": "Reprodutibilidade", "Como se verifica": "build_p1.py recria as fontes e run_queries.py confere as 12 consultas."},
                {"Atributo": "Integridade", "Como se verifica": "Chaves estrangeiras e CHECK no SQL. O gerador recusa totais que não fechem."},
                {"Atributo": "Autonomia", "Como se verifica": "Cada aluno povoa as suas fontes. Não há chave estrangeira entre elas."},
                {"Atributo": "Rastreabilidade", "Como se verifica": "O mesmo contrato e o mesmo documento de transporte existem dos dois lados."},
            ],
        )
        + "<h2>Restrições</h2>"
        + tabela(
            "Restrições do modelo.",
            [
                {"Restrição": "Valor da fatura igual a quantidade vezes preço", "Onde vive": "Verificação do gerador, antes de gravar o SQL."},
                {"Restrição": "Peso da linha igual a quantidade vezes peso em jin", "Onde vive": "Verificação do gerador."},
                {"Restrição": "Uma declaração e uma liquidação por fatura", "Onde vive": "UNIQUE na chave estrangeira."},
                {"Restrição": "Moeda, incoterm, sentido e estado dentro de listas fechadas", "Onde vive": "CHECK no esquema relacional."},
                {"Restrição": "Gravidade alta ou média conta como incidente", "Onde vive": "Regra da extração dos textos, não do SQL."},
                {"Restrição": "1 jin = 0,5 kg", "Onde vive": "Regra de leitura nas consultas complexas, ainda não no esquema local."},
            ],
        )
    )


def fecho(meu_nome: str, meu_trabalho: str, colega: str, colega_trabalho: str, aluno: str) -> str:
    return f"""
    <h1>9. Execução, contribuição e declaração de uso de IA</h1>
    <p>A geração das quatro fontes está em <code>src/build_p1.py</code> e o atalho que a corre e verifica as consultas está em <code>executar.sh</code>. A verificação lê outra vez o SQLite, o JSON, o XML e os textos e termina com erro se algum resultado deixar de coincidir com <code>queries/expected_results.json</code>. A única dependência obrigatória é o Python 3.</p>
    {comandos(aluno)}
    <p>Os nomes de empresas que aparecem nos dados são contexto de domínio. NIF, EORI, USCC, números de contentor, contratos e montantes são fictícios. As taxas de câmbio são hipóteses de trabalho, 0,92 e 0,91 euros por dólar, 0,128 euros por yuan, e 1 no contrato já em euros. Não são cotações do Banco Central Europeu.</p>
    {tabela("Tabela 7. Distribuição do trabalho.", [
        {"Parte": meu_nome, "Responsabilidade": meu_trabalho},
        {"Parte": colega, "Responsabilidade": colega_trabalho},
        {"Parte": "Os dois", "Responsabilidade": "Domínio, cinco expedições, chaves de ligação, consultas Q05 a Q12 e tabela de heterogeneidade."},
    ])}
    <p><b>Uso de IA generativa.</b> O Grok, no Cursor, ajudou a delimitar o modelo, a gerar dados sintéticos coerentes entre os dois lados, a escrever os scripts e a redigir este relatório. As consultas foram executadas localmente e os resultados foram conferidos pelo script. A ferramenta não substitui a discussão oral.</p>
    <h2 class="refs">Referências</h2>
    <p class="nota">[1] Universidade do Algarve, enunciado de Modelação e Integração de Dados, projetos P1 e P2, 2026/2027.</p>
    <p class="nota">[2] International Chamber of Commerce, Incoterms 2020.</p>
    <p class="nota">[3] World Customs Organization, Harmonized Commodity Description and Coding System.</p>
    <p class="nota">[4] UNECE, United Nations Code for Trade and Transport Locations (UN/LOCODE).</p>
    <p class="nota">[5] International Chamber of Commerce, Uniform Customs and Practice for Documentary Credits, UCP 600.</p>
    """


def corpo_afonso() -> str:
    fontes = [
        ["operadores_logisticos", "5", "EORI, tipo, OEA e lista de modos"],
        ["portos_terminais", "5", "Sines, Leixões, Setúbal, Entroncamento e aeroporto de Lisboa"],
        ["escalas_navios", "3", "Navio, ETA, ETD e lista de conhecimentos"],
        ["contentores", "5", "Número ISO, peso em kg, porto, BL e estado"],
        ["conhecimentos_embarque", "4", "BL ou CIM, contrato, transitário e portos"],
        ["percursos_terrestres", "5", "Camião ou comboio, data, destino e quilómetros"],
        ["armazens", "4", "ZILS, Gaia, Entroncamento e entreposto de frio"],
        ["cargas_aereas", "1", "Guia aérea, com os dois formatos do identificador"],
    ]
    textos = [
        ["01_protesto_maritimo_sines.txt", "COSU6123457", "alta", "Atraso de 2 dias à chegada"],
        ["02_diario_bordo_leixoes.txt", "COSU7700011", "nenhuma", "Descarga sem anomalias"],
        ["03_telemetria_frio_vinho.txt", "MEDU4455667", "media", "Pico de 9,2 C no reefer"],
        ["04_oficio_at_textil_entroncamento.txt", "CIMYIWU2026088", "alta", "Inspeção física, retenção de 3 dias"],
    ]
    return f"""
    <h1 class="inicio">1. Domínio, o meu subtópico e os requisitos</h1>
    <p>Este relatório descreve a minha parte do Projeto P1. O grupo estuda o percurso de uma mercadoria entre uma empresa chinesa e uma empresa portuguesa. Eu, Afonso Bitoque, fico com a logística e o transporte em Portugal. O David Rodrigues fica com o comércio na China. Cada um desenha e povoa duas fontes. Eu uso coleções JSON e texto livre. O David usa uma base relacional em terceira forma normal e documentos XML.</p>
    <p>O meu problema é saber onde está a carga, em que documento de transporte segue, quem a trata e o que correu mal. As partes interessadas deste sistema são o transitário, o transportador, a administração do porto ou do terminal, o armazém e a Autoridade Tributária quando há inspeção. Os portos e terminais, e os armazéns, são dados de referência: o RF03, o RF04 e o RF05 usam-nos, e não há um caso de uso separado para os manter. O sistema do David, com a empresa chinesa, o banco e a CCPIT, não entra neste diagrama. A especificação do sistema integrado é trabalho do P2.</p>
    <h2>Requisitos funcionais</h2>
    <p>Estes requisitos descrevem o que o sistema de informação de logística faz. Não são consultas. Filtrar, somar, contar e cruzar fontes está na secção das consultas. O sistema não é implementado neste projeto. O que se implementa são as fontes que estes casos de uso escreveriam.</p>
    {tabela("Tabela 1. Requisitos funcionais do sistema de logística em Portugal.", [
        {"Req.": "RF01", "Funcionalidade": "Registar operador logístico, com EORI, tipo e modos", "Quem": "Transitário"},
        {"Req.": "RF02", "Funcionalidade": "Emitir conhecimento de embarque, marítimo, ferroviário ou guia aérea", "Quem": "Transitário"},
        {"Req.": "RF03", "Funcionalidade": "Gerir contentor e associá-lo ao conhecimento, ao porto, ao estado e à escala", "Quem": "Transitário e operador portuário"},
        {"Req.": "RF04", "Funcionalidade": "Registar a escala de um navio num porto ou terminal", "Quem": "Operador portuário"},
        {"Req.": "RF05", "Funcionalidade": "Registar o percurso terrestre até ao armazém", "Quem": "Transportador"},
        {"Req.": "RF06", "Funcionalidade": "Registar uma ocorrência operacional em texto livre", "Quem": "Transitário, operador portuário ou AT"},
    ])}
    <h2>Casos de uso</h2>
    <p>O diagrama é só deste sistema e tem fronteira. O transitário regista o operador, emite o documento de transporte, gere o contentor e pode registar a ocorrência. O operador portuário gere o contentor, regista a escala e regista a ocorrência quando o texto nasce no porto. O transportador regista o percurso. A Autoridade Tributária regista a ocorrência quando há inspeção. Não há aqui o analista que junta a China e Portugal.</p>
    {uc_afonso()}

    <h1>2. As cinco expedições</h1>
    <p>Toda a amostra cabe em cinco contratos. Quatro mercadorias vêm da China. O vinho do Douro faz o caminho inverso. O número de contrato e o documento de transporte são iguais nos dois lados, e é por aí que as consultas de grupo se encontram.</p>
    {expedicoes()}
    <p>Setúbal está na coleção de portos e não tem escala nesta amostra. Serve para mostrar que um porto de referência pode existir sem movimentos. O Entroncamento usa o código interno PTENT, que não é um UN/LOCODE oficial. O Luís Simões faz os quilómetros de camião, mas a consulta por transitário agrupa quem está no conhecimento, não quem conduz.</p>

    <h1>3. As minhas duas fontes</h1>
    {fontes_quatro()}
    <p>A fonte A1 são oito coleções JSON, na pasta {ligacao("Afonso_Bitoque_Logistica_Portugal/data/mongodb", "data/mongodb", pasta=True)}. Escolhi documentos porque uma escala traz uma lista de conhecimentos e um operador trabalha vários modos. Esses grupos cabem num array, sem uma tabela de ligação. A guia aérea ficou numa coleção própria. Os campos de um AWB não são os de um conhecimento marítimo, e metê-los na mesma coleção obrigava a deixar metade do documento vazio.</p>
    {tabela("Tabela 3. Coleções da fonte A1.", [{"Coleção": a, "Registos": b, "O que guarda": c} for a, b, c in fontes])}
    <p>As datas desta fonte estão em DD/MM/AAAA. O peso do contentor está em quilogramas. O estado do contentor usa descarregado ou embarcado. O estado entregue aparece na carga aérea. O esquema tipado (<code>$jsonSchema</code>) está em <code>models/mongodb_json_schemas.json</code> e reproduz-se no Anexo A. As consultas leem os ficheiros diretamente.</p>
    <p>A fonte A2 são quatro textos na pasta <code>data/nao_estruturado</code>. Um protesto, um diário de bordo, um registo de temperatura e um ofício da AT não nascem como tabelas. O script <code>src/extract_unstructured.py</code> relê o texto em cada execução e tira o documento de transporte, os contentores, a data, o local e a gravidade. Não chama nenhum serviço externo. Gravidade alta ou média conta como incidente. Gravidade nenhuma fica registada e não entra nas contagens de alerta.</p>
    {tabela("Tabela 4. Textos da fonte A2 e o que a extração devolve.", [{"Texto": a, "Documento": b, "Gravidade": c, "Nota de leitura": d} for a, b, c, d in textos])}

    <h1>4. Modelos conceptual, lógico e físico de cada fonte</h1>
    <p>Cada fonte tem três modelos, e dá para ver a passagem de um para o outro. O conceptual diz que entidades existem e com que cardinalidade, sem escolher tecnologia. O lógico descreve a estrutura na notação dessa fonte. No JSON isso é a árvore do documento, com objetos, arrays, tipos e referências. No texto são as regras de extração. O físico é o que está gravado. Não uso um diagrama entidade-relacionamento para o modelo lógico do JSON nem do texto.</p>
    <h2>Fonte A1. Coleções JSON</h2>
    <h3>Modelo conceptual</h3>
    <p>O operador emite o conhecimento, no papel de transitário, transporta o percurso e trata a carga aérea, no papel de handling. O porto recebe escalas, localiza contentores, é porto de carga ou de descarga quando o código existe na coleção de terminais, e é o destino da carga aérea em Lisboa. A escala lista conhecimentos e movimenta contentores. O contentor pertence a um conhecimento e, no modo marítimo, a uma escala; no ferroviário a escala falta, por isso a cardinalidade do lado da escala é 0..1. O percurso move um contentor e segue o conhecimento. O armazém situa-se num terminal. O conhecimento e a carga aérea são documentos alternativos do contrato: nesta amostra cada contrato tem um, nunca os dois. A carga aérea não inclui contentor.</p>
    {modelo_conceptual_json()}
    <h3>Modelo lógico</h3>
    {modelo_logico_json()}
    <h3>Modelo físico</h3>
    {fisico_json_corpo()}
    <h2>Fonte A2. Texto livre</h2>
    <h3>Modelo conceptual</h3>
    <p>Um texto operacional descreve uma ocorrência. A ocorrência tem tipo, data, local e gravidade. Refere um documento de transporte e cita zero ou mais contentores. O documento de transporte e o contentor são entidades distintas: o documento inclui os contentores.</p>
    {modelo_conceptual_txt()}
    <h3>Modelo lógico</h3>
    {modelo_logico_txt()}
    <h3>Modelo físico</h3>
    {fisico_txt_corpo()}
    {glossario()}
    <h2>Leitura da expedição das células, do meu lado</h2>
    <p>Na discussão consigo percorrer o contrato CN-2026-001 sem abrir o código. O conhecimento COSU6123457 é um Master BL de entrada. O consignatário é a CALB Portugal, EORI PT517890123. O transitário é a Transinsular, EORI PT501112223. O porto de carga é CNSHA e o de descarga é PTSIE. A data de emissão está escrita 20/02/2026 e o incoterm é FOB, o mesmo do contrato chinês.</p>
    <p>A escala ESC-014 é o navio COSCO SHIPPING AZALEA, viagem 026E, ETA 12/03/2026 e ETD 14/03/2026. O contentor CSNU1234567 é um 45G1, com 1 800 kg de carga, estado descarregado. No dia 15/03/2026 o Luís Simões leva-o 12 km até ao armazém ARM-ZILS-01, o Armazém ZILS Sines. O protesto marítimo, com data 12/03/2026 e gravidade alta, diz que o mesmo BL e o mesmo contentor tiveram dois dias de atraso por mau tempo. É este texto que faz a Q02 contar um alerta na Transinsular e a Q09 marcar incidente neste contrato.</p>
    <h2>Leitura do vinho, em que o sentido se inverte</h2>
    <p>O contrato CN-2026-005 não é uma importação portuguesa. O conhecimento MEDU4455667 tem sentido de saída. A parte portuguesa é o expedidor, Douro Wine Export, EORI PT509998887, e o transitário é a Rangel. O porto de carga é PTLEI e o de descarga é CNSHA. A escala ESC-030, navio MSC DOURO, sai em 09/03/2026. O contentor reefer MSCU4455661, tipo 22R1, leva 7 200 kg e fica com estado embarcado, por isso a Q01, que pede descarregados em Sines, não o devolve.</p>
    <p>Antes do embarque, no dia 07/03/2026, há um percurso de 15 km do entreposto frigorífico até Leixões. A telemetria de 08/03/2026 regista um pico de 9,2 C. A declaração chinesa deste BL só aparece em 2026-04-02, já como importação. A Q10 mede 24 dias entre a saída portuguesa e essa declaração, e não entre uma ETA de chegada a Portugal.</p>

    <h1>5. O subtópico do David e as chaves de ligação</h1>
    <p>O David guarda quem vende, o quê, a que preço, com que fatura, declaração e liquidação cambial. São oito tabelas. Empresa, pauta, produto, contrato, fatura, linha, declaração e liquidação. À volta disto há quatro XML. Fichas técnicas com atributos diferentes por produto, certificados de origem, cartas de crédito e feiras.</p>
    <p>Eu não copio essas tabelas. No conhecimento gravei o numero_contrato e o numero_bl iguais aos da fatura dele, e o EORI da parte portuguesa. O HS a seis dígitos fica do lado dele. Quando uma consulta de grupo precisa da posição pautal, parte do meu contentor, segue o BL até à fatura e da linha até à pauta.</p>
    {heterogeneidade()}

    <h1>6. Qualidade dos dados do meu lado</h1>
    {qualidade_afonso()}
    <p>Os dados são sintéticos. Do meu lado, a soma dos contentores de cada BL coincide com o peso comercial convertido de jin para kg, exceto no aéreo. Aí a fatura tem 200 kg líquidos e a guia tem 860 kg brutos. A diferença de 660 kg é embalagem e é um conflito semântico, não um erro de carga.</p>
    <p>O vinho sai de Leixões com um pico de temperatura escrito na telemetria. O têxtil chega ao Entroncamento e o ofício da AT retém o contentor. O protesto de Sines explica o atraso do COSU6123457. O diário de Leixões existe para mostrar que nem todo o texto é um incidente.</p>
    <p>Deixei estes desencontros de propósito, porque são o que o P2 tem de resolver e não bugs de carga. A data portuguesa não está em ISO. O peso que eu guardo é quilograma e o do David é jin. A guia aérea tem dois identificadores. O peso bruto dos drones não fecha com o peso líquido da fatura. O certificado do vinho não está válido. Setúbal não tem movimentos. PTENT é um código interno. O Luís Simões conduz e não aparece como transitário. Nada disto é corrigido nas fontes. As consultas complexas é que aplicam a regra, e dizem qual foi.</p>

    <h1>7. Especificação das consultas</h1>
    <p>Filtrar, agregar, percorrer relações e cruzar fontes são operações das consultas, não requisitos funcionais do sistema de logística. Uma consulta simples filtra ou junta por uma chave, sem conversão. Uma intermédia soma ou divide, ainda sem converter unidades nem datas. Uma complexa converte jin, datas ou identificadores, ou atravessa três ou quatro fontes. São quatro de cada nível. Eu assino a Q01 e a Q02. O cruzamento dos dois subtópicos está nas Q05 a Q12. O sistema integrado que tornaria esse cruzamento um caso de uso único fica para o P2.</p>
    {especificacao_consultas()}
    <p>As duas consultas seguintes correm só nas minhas fontes. A simples filtra uma coleção. A intermédia junta várias coleções ao texto livre. O enunciado executável das doze consultas está em {ligacao("queries/run_queries.py")}.</p>
    {quadro_query("Q01", "Filtro sobre uma coleção, sem junção e sem agregação. Só o contentor descarregado em Sines entra. Os de Leixões e o que está embarcado ficam de fora. A consulta MongoDB equivalente é a seguinte.", Q01)}
    {quadro_query("Q02", "Agrupo os conhecimentos e a guia aérea pelo EORI do transitário, somo os quilómetros dos percursos com o mesmo BL e conto os textos cuja gravidade é alta ou média. A Transinsular trata dois documentos, faz 56 km por conta dos percursos associados e tem um alerta, o protesto de Sines. A guia aérea entra por numero_bl_integracao e não tem percurso, por isso os quilómetros da Portway são zero.", Q02)}

    <h1>8. Consultas de grupo que cruzam a logística</h1>
    <p>O enunciado pede filtragem, agregação, relações entre entidades e consultas que juntem fontes e subtópicos. A filtragem está na Q01 e na Q03. A agregação está na Q02, na Q04, na Q08 e na Q12. As relações entre entidades estão na Q05, na Q06 e na Q08. As Q05 a Q12 juntam os dois subtópicos. São quatro simples, quatro intermédias e quatro complexas. Uma consulta simples filtra ou junta por uma chave, sem conversão. Uma intermédia soma ou divide, ainda sem converter unidades nem datas. Uma complexa converte jin, datas ou identificadores, ou atravessa três ou quatro fontes. Na Q09 o caminho é este. Da linha de fatura leio peso_total_jin e multiplico por 0,5. Do contentor, ou da guia aérea, leio o peso operacional. A diferença fica em kg_logistica menos kg_comercial. O incidente existe se algum dos meus textos, com o mesmo BL, tiver gravidade alta ou média. Nas células a conta dá 3 600 jin, 1 800 kg, diferença zero, incidente sim. Nos drones dá 400 jin, 200 kg líquidos, 860 kg brutos, diferença 660, incidente não.</p>
    {quadro_query("Q05", "O BL da declaração chinesa é igual ao do meu conhecimento. A guia aérea não entra, porque vive noutra coleção e o identificador público tem hífen.")}
    {quadro_query("Q06", "Contratos de exportação com conhecimento associado. O porto de descarga sai das minhas coleções. O contrato da DJI não tem conhecimento marítimo, por isso fica de fora desta consulta simples.")}
    {quadro_query("Q07", "O euro já liquidado pelo David a dividir pelo peso que eu registei à chegada. Ainda não se converte o jin. O drone fica caro por quilograma porque o denominador é o peso bruto, 860 kg.")}
    {quadro_query("Q08", "Cada contentor meu liga-se à pauta chinesa pelo BL. Leixões junta dois contentores de packs, posição 850760, e o reefer do vinho, posição 220421. A carga aérea não tem contentor ISO.")}
    {quadro_query("Q09", "O peso da linha de fatura, em jin, passa a kg com o fator 0,5 e compara-se com o meu peso. Só o drone difere. Os incidentes vêm dos meus textos.")}
    {quadro_query("Q10", "A data chinesa está em AAAA-MM-DD e a minha em DD/MM/AAAA. No marítimo de entrada uso a ETA. No comboio uso a data do percurso. No aéreo uso a chegada e alinho AWB78412345678 com 784-12345678. No vinho o marco português é a saída do navio, anterior à declaração chinesa de importação.")}
    {quadro_query("Q11", "Um certificado válido no XML, o estado da declaração e o último sítio onde eu tenho a carga. O vinho fica de fora porque o certificado ainda está por confirmar. Os drones já foram entregues ao consignatário.")}
    {quadro_query("Q12", "Entram as quatro fontes. O certificado válido vem do XML, o euro da liquidação, o modo e o peso das minhas coleções, e o incidente dos textos. Sem certificado válido, o vinho sai. No marítimo ficam duas expedições, 483 920 euros, 17 800 kg e o incidente de Sines.")}
    """


def corpo_david() -> str:
    tabelas = [
        ["cn_empresas", "uscc", "Nome em inglês e em chinês, cidade, tipo e nível AEO"],
        ["cn_pauta_hs", "hs_10", "Designação, unidade, direito, IVA e reembolso"],
        ["cn_produtos", "sku", "Empresa, pauta, peso em jin, EXW em CNY e FOB em USD"],
        ["cn_contratos", "numero_contrato", "EORI português, sentido, incoterm, moeda e valor"],
        ["cn_faturas", "numero_fatura", "Contrato, moeda, valor e número de BL"],
        ["cn_fatura_linhas", "linha_id", "SKU, quantidade, preço e peso total em jin"],
        ["cn_declaracoes", "numero_declaracao", "Porto, data ISO, BL, sentido e estado"],
        ["cn_liquidacoes_cambiais", "liquidacao_id", "Taxa e montante já em euros"],
    ]
    xmls = [
        ["01_especificacoes_produto.xml", "sku", "Atributos diferentes. Química, composição ou colheita"],
        ["02_certificados_origem.xml", "numeroFatura", "Seis certificados. O do vinho está por confirmar"],
        ["03_creditos_documentarios.xml", "numeroContrato", "Três cartas UCP 600. Têxtil e vinho pagam sem L/C"],
        ["04_feiras_comerciais.xml", "uscc", "Canton Fair com a Varziela e CIIE com a Worten"],
    ]
    return f"""
    <h1 class="inicio">1. Domínio, o meu subtópico e os requisitos</h1>
    <p>Este relatório descreve a minha parte do Projeto P1. O grupo estuda o percurso de uma mercadoria entre uma empresa chinesa e uma empresa portuguesa. Eu, David Rodrigues, fico com o comércio na China. O Afonso Bitoque fica com a logística e o transporte em Portugal. Cada um desenha e povoa duas fontes. Eu uso uma base relacional em terceira forma normal e documentos XML. O Afonso usa coleções JSON e texto livre.</p>
    <p>O meu problema é saber quem vende, o quê, a que preço, ao abrigo de que contrato, com que fatura, que declaração aduaneira e que valor em euros depois da liquidação. As partes interessadas deste sistema são a empresa chinesa, que exporta ou importa, a alfândega, o banco que converte a divisa e emite a carta de crédito, e a CCPIT, que emite o certificado de origem. No contrato CN-2026-005 a empresa chinesa é a importadora do vinho do Douro, por isso o ator não se chama só empresa exportadora. A alfândega entra no diagrama associada a declarar a mercadoria, porque valida a declaração. O transitário e o porto são o sistema do Afonso e não entram neste diagrama. A especificação do sistema integrado é trabalho do P2.</p>
    <h2>Requisitos funcionais</h2>
    <p>Estes requisitos descrevem o que o sistema de informação de comércio faz. Não são consultas. Filtrar, somar, contar e cruzar fontes está na secção das consultas. O sistema não é implementado neste projeto. O que se implementa são as fontes que estes casos de uso escreveriam.</p>
    {tabela("Tabela 1. Requisitos funcionais do sistema de comércio na China.", [
        {"Req.": "RF01", "Funcionalidade": "Registar a empresa e classificar o produto na pauta", "Quem": "Empresa chinesa"},
        {"Req.": "RF02", "Funcionalidade": "Registar um contrato de exportação ou de importação", "Quem": "Empresa chinesa"},
        {"Req.": "RF03", "Funcionalidade": "Emitir a fatura e as linhas", "Quem": "Empresa chinesa"},
        {"Req.": "RF04", "Funcionalidade": "Declarar a mercadoria", "Quem": "Empresa chinesa e Alfândega"},
        {"Req.": "RF05", "Funcionalidade": "Liquidar a divisa da fatura", "Quem": "Banco"},
        {"Req.": "RF06", "Funcionalidade": "Abrir uma carta de crédito sobre o contrato", "Quem": "Banco"},
        {"Req.": "RF07", "Funcionalidade": "Emitir o certificado de origem", "Quem": "CCPIT"},
        {"Req.": "RF08", "Funcionalidade": "Registar a especificação técnica e a participação em feira", "Quem": "Empresa chinesa"},
    ])}
    <h2>Casos de uso</h2>
    <p>O diagrama é só deste sistema e tem fronteira. As oito elipses correspondem a RF01 a RF08. A empresa chinesa regista a empresa e o produto, o contrato, a fatura, a declaração, a especificação e a feira. O banco liquida a divisa e abre a carta de crédito. A CCPIT emite o certificado. A alfândega participa na declaração. Não há aqui o transitário nem o caso de uso que reconstrói a expedição dos dois lados.</p>
    {uc_david()}

    <h1>2. As cinco expedições</h1>
    <p>Toda a amostra cabe em cinco contratos. Quatro são exportações para Portugal. O quinto é uma importação de vinho do Douro. O número de contrato e o documento de transporte repetem-se na fatura e, do outro lado, no conhecimento ou na guia aérea do Afonso.</p>
    {expedicoes()}
    <p>Cada fatura tem uma linha, uma declaração e uma liquidação. O valor da fatura é a quantidade vezes o preço. O peso em jin da linha é a quantidade vezes o peso unitário do produto. O gerador recusa a base se alguma destas contas falhar. As taxas usadas na liquidação são hipóteses. 0,92 euros por dólar nas duas primeiras faturas, 0,91 na dos drones, 0,128 euros por yuan no têxtil, e 1 no vinho, que já está em euros.</p>

    <h1>3. As minhas duas fontes</h1>
    {fontes_quatro()}
    <p>A fonte D1 é a base {ligacao("David_Rodrigues_Comercio_China/data/comercio_china.sqlite", "comercio_china.sqlite")}, criada por {ligacao("David_Rodrigues_Comercio_China/database/schema.sql", "schema.sql")} e povoada por {ligacao("David_Rodrigues_Comercio_China/database/seed.sql", "seed.sql")}. Escolhi o modelo relacional porque contrato, fatura e linha têm cardinalidade estável e totais que têm de fechar. O SQLite executa o SQL na demonstração. O esquema usa tipos correntes, chave estrangeira e restrições de domínio, e lê-se também como esquema PostgreSQL.</p>
    {tabela("Tabela 3. As oito tabelas da fonte D1. Cada uma tem cinco registos.", [{"Tabela": a, "Chave": b, "O que guarda": c} for a, b, c in tabelas])}
    <p>Os estados aduaneiros estão de propósito em inglês. Released, Inspected e Pending. As datas estão em AAAA-MM-DD. O peso do produto está em jin. O nome da empresa existe em inglês e em chinês. A parte portuguesa entra no contrato pelo EORI e pelo nome, sem eu replicar a base logística.</p>
    <p>A fonte D2 são quatro XML na pasta {ligacao("David_Rodrigues_Comercio_China/data/xml", "data/xml", pasta=True)}, validados por {ligacao("David_Rodrigues_Comercio_China/models/comercio_china.xsd", "comercio_china.xsd")}. Uma ficha técnica de bateria não tem os atributos de umas calças nem os de uma garrafa de vinho. A carta de crédito traz uma lista variável de documentos exigidos. Isso justifica o XML. O têxtil tem dois certificados válidos. O vinho tem um certificado com estado por confirmar, que as consultas não contam como válido. O têxtil e o vinho não têm carta de crédito.</p>
    {tabela("Tabela 4. Documentos da fonte D2.", [{"Ficheiro": a, "Liga ao SQL por": b, "Conteúdo": c} for a, b, c in xmls])}

    <h1>4. Modelos conceptual, lógico e físico de cada fonte</h1>
    <p>Cada fonte tem três modelos, e dá para ver a passagem de um para o outro. O conceptual diz que entidades existem e com que cardinalidade, sem escolher tecnologia. O lógico da base relacional é o esquema, com atributos, chaves e restrições. O lógico do XML é a árvore de elementos, atributos, tipos e cardinalidades. Não uso um diagrama entidade-relacionamento para o modelo lógico do XML. O físico é o script de criação, o XSD e um documento preenchido de cada tipo.</p>
    <h2>Fonte D1. Base relacional</h2>
    <h3>Modelo conceptual</h3>
    <p>Uma empresa celebra contratos e fabrica produtos. Uma pauta classifica produtos. Um contrato origina faturas. Uma fatura contém linhas, tem uma declaração e tem uma liquidação. A declaração e a liquidação ligam-se as duas à fatura, cada uma com cardinalidade 1. A linha refere um produto. Nesta amostra cada contrato tem uma fatura e cada fatura tem uma linha; o esquema permite mais do que uma, porque essas chaves estrangeiras não são únicas.</p>
    {modelo_conceptual_sql()}
    <h3>Modelo lógico</h3>
    <p>Cada entidade passa a uma relação. O identificador torna-se a chave primária. As cardinalidades 1 para N tornam-se chaves estrangeiras no lado N. A declaração e a liquidação tornam-se, cada uma, uma chave estrangeira única sobre a fatura. O EORI da parte portuguesa fica como atributo, porque essa empresa não pertence a esta fonte.</p>
    {modelo_logico_sql()}
    <h3>Modelo físico</h3>
    {fisico_sql_corpo()}
    <p>Empresas da amostra, com o nome chinês guardado na tabela: CALB, 中创新航科技股份有限公司, Changzhou; BYD, 比亚迪股份有限公司, Shenzhen; Yiwu LusoTex, 义乌葡华贸易有限公司; DJI, 深圳市大疆创新科技有限公司; Shanghai Porto Wine, 上海葡岸葡萄酒进口有限公司.</p>
    <h2>Fonte D2. Documentos XML</h2>
    <h3>Modelo conceptual</h3>
    <p>Uma especificação tem vários atributos, diferentes para uma bateria, umas calças ou uma garrafa. Um certificado de origem refere uma fatura. Uma carta de crédito cobre um contrato e exige vários documentos. Uma feira tem uma ou mais participações. A participação é entidade própria. As ligações ao núcleo comercial usam sku, numeroFatura, numeroContrato e uscc. São identificadores de negócio, sem chave estrangeira.</p>
    {modelo_conceptual_xml()}
    <h3>Modelo lógico</h3>
    {modelo_logico_xml()}
    <h3>Modelo físico</h3>
    {fisico_xml_corpo()}
    {glossario()}
    <h2>Leitura da expedição das células, do meu lado</h2>
    <p>Na discussão percorro o contrato CN-2026-001 pela chave, sem saltar tabelas. A empresa 91320413MA1M9Y2C4B é a CALB, privada, AEO avançado, em Changzhou. O produto BAT-CELL-280 está na pauta 8507600090, pesa 1,20 jin e tem preço FOB de 62 dólares. O contrato, assinado em 2026-01-15, é EXPORT_PT, FOB, 186 000 USD, e a parte portuguesa é a CALB Portugal, EORI PT517890123.</p>
    <p>A fatura INV-2026-001, de 2026-02-10, repete os 186 000 USD e guarda o BL COSU6123457. A linha é 3 000 vezes 62 dólares, e 3 000 vezes 1,20 jin, ou seja 3 600 jin. A declaração DEC-EXP-001, de 2026-02-18, sai por CNSHA com estado Released. A liquidação de 2026-02-28 faz 186 000 vezes 0,92 e grava 171 120 euros. O certificado CO-2026-001 está válido, emitido pela CCPIT, e a carta LC-2026-001 cobre o mesmo montante ao abrigo da UCP 600. A ficha XML diz química LFP, 280 Ah e número ONU 3480. Estes atributos não existem na tabela de produtos. É por isso que a ficha é XML.</p>
    <h2>Leitura do vinho, em que o sentido se inverte</h2>
    <p>O contrato CN-2026-005 tem sentido IMPORT_PT. A parte chinesa é a Shanghai Porto Wine Import Co. e a parte portuguesa é a Douro Wine Export, EORI PT509998887. O incoterm é CIF, a moeda é o euro e o valor é 48 000. A fatura INV-2026-005, de 2026-03-05, aponta ao BL MEDU4455667. A linha são 6 000 garrafas a 8 euros, 14 400 jin. A pauta 2204210000 tem unidade estatutária em litros e reembolso de exportação zero, porque isto não é uma exportação chinesa.</p>
    <p>A declaração DEC-IMP-005 só é submetida em 2026-04-02, no porto CNSHA, com estado Pending. A liquidação é 48 000 euros à taxa 1. O certificado CO-2026-005 existe, mas o estado é por_confirmar, por isso a Q04 conta zero certificados válidos para esta empresa e a Q11 e a Q12 deixam o vinho de fora. Não há carta de crédito. O preço EXW em yuan deste SKU é um preço de referência do importador, não um custo de fábrica na China.</p>

    <h1>5. O subtópico do Afonso e as chaves de ligação</h1>
    <p>O Afonso guarda o lado físico. Oito coleções JSON. Operadores, portos e terminais, escalas, contentores, conhecimentos, percursos, armazéns e carga aérea. Quatro textos. Protesto em Sines, diário de bordo em Leixões, telemetria de frio do vinho e ofício da AT no Entroncamento. A extração é determinística e corre outra vez em cada consulta.</p>
    <p>A ligação não é uma chave estrangeira entre bases, porque as fontes são autónomas. É a igualdade do número de contrato e do documento de transporte, mais o EORI que eu gravei no contrato e ele gravou no conhecimento. O HS a seis dígitos é a parte comum da minha pauta de dez dígitos. As datas e o peso não coincidem no formato, e isso é trabalho do P2, já ensaiado nas consultas complexas.</p>
    {heterogeneidade()}

    <h1>6. Qualidade dos dados do meu lado</h1>
    {qualidade_david()}
    <p>Há cinco empresas, cinco posições pautais, cinco produtos, cinco contratos e cinco faturas. A pauta do vinho está em litros e a fatura conta garrafas. A ficha XML diz que a garrafa tem 750 ml. Não converto uma coisa na outra dentro da base. Fica como conflito semântico. O preço EXW do vinho é um preço de referência do importador chinês, não um custo de fábrica na China.</p>
    <p>A declaração do têxtil está Inspected. A do vinho está Pending. As outras três exportações estão Released. A Yiwu tem dois certificados para a mesma fatura, por isso a Q04 não devolve um certificado por empresa em todos os casos. A Shanghai Porto Wine tem liquidação e zero certificados válidos.</p>
    <p>Deixei estes desencontros de propósito. Não são falhas de inserção. A data da declaração não usa o formato do Afonso. O peso da linha está em jin e o contentor está em quilogramas. O BL dos drones não é igual ao AWB com hífen. O peso líquido dos drones não fecha com o peso bruto da guia. O certificado do vinho está por confirmar. A unidade pautal do vinho é o litro e a quantidade faturada é a garrafa. O têxtil e o vinho não têm carta de crédito. As consultas simples mostram o desencontro. As complexas aplicam a regra e deixam escrito qual foi.</p>

    <h1>7. Especificação das consultas</h1>
    <p>Filtrar, agregar, percorrer relações e cruzar fontes são operações das consultas, não requisitos funcionais do sistema de comércio. Uma consulta simples filtra ou junta por uma chave, sem conversão. Uma intermédia soma ou divide, ainda sem converter unidades nem datas. Uma complexa converte jin, datas ou identificadores, ou atravessa três ou quatro fontes. São quatro de cada nível. Eu assino a Q03 e a Q04. O cruzamento dos dois subtópicos está nas Q05 a Q12. O sistema integrado que tornaria esse cruzamento um caso de uso único fica para o P2.</p>
    {especificacao_consultas()}
    <p>As duas consultas seguintes correm só nas minhas fontes. A simples filtra uma tabela. A intermédia junta quatro tabelas ao XML dos certificados. O enunciado executável das doze consultas está em {ligacao("queries/run_queries.py")}.</p>
    {quadro_query("Q03", "Filtro e ordenação sobre os contratos, sem junção. Peço exportações para Portugal, em dólares, acima de 100 000. O têxtil fica de fora porque a moeda é o yuan, embora o valor nominal também passe os 100 000. O SQL executado é o seguinte.", Q03)}
    {quadro_query("Q04", "A liquidação já está em euros, por isso a soma não mistura dólares com yuan. A junção usa l.numero_fatura = f.numero_fatura. Os certificados com estado valido contam-se no XML 02_certificados_origem.xml e juntam-se pela empresa da fatura. A Yiwu fica com dois. A importadora de vinho fica com zero, porque CO-2026-005 está por_confirmar.", Q04)}

    <h1>8. Consultas de grupo que cruzam o comércio</h1>
    <p>O enunciado pede filtragem, agregação, relações entre entidades e consultas que juntem fontes e subtópicos. A filtragem está na Q01 e na Q03. A agregação está na Q02, na Q04, na Q08 e na Q12. As relações entre entidades estão na Q05, na Q06 e na Q08. As Q05 a Q12 juntam os dois subtópicos. São quatro simples, quatro intermédias e quatro complexas. Uma consulta simples filtra ou junta por uma chave, sem conversão. Uma intermédia soma ou divide, ainda sem converter unidades nem datas. Uma complexa converte jin, datas ou identificadores, ou atravessa três ou quatro fontes. Na Q09 o caminho começa na minha linha. peso_total_jin vezes 0,5 passa a quilogramas. O peso operacional vem do contentor ou da guia do Afonso. A diferença positiva é peso logístico acima do peso comercial. Nas células, 3 600 jin dão 1 800 kg e a diferença é zero. Nos drones, 400 jin dão 200 kg líquidos contra 860 kg brutos, diferença 660. O incidente não está no SQL. Está nos textos do Afonso.</p>
    {quadro_query("Q05", "A minha declaração e o conhecimento do Afonso encontram-se pelo mesmo BL. A guia dos drones não entra. No SQL o identificador é AWB78412345678 e no JSON público é 784-12345678.")}
    {quadro_query("Q06", "Para cada contrato de exportação com conhecimento, o nome da minha empresa e o porto de descarga em Portugal. O contrato CN-2026-004 não tem conhecimento marítimo.")}
    {quadro_query("Q07", "O meu montante em euros a dividir pelo peso logístico. O valor vem da liquidação, não de uma conversão feita na consulta. Os euros por quilograma vão de 6,67 no vinho a 164,01 nos drones.")}
    {quadro_query("Q08", "O contentor do Afonso herda o HS6 da minha pauta, através da fatura e da linha. Dois HS10 diferentes de baterias, 8507600090 e 8507600010, caem no mesmo HS6 850760.")}
    {quadro_query("Q09", "O peso_total_jin da linha multiplica-se por 0,5. Compara-se com o peso operacional. A diferença de 660 kg é o drone, peso líquido contra peso bruto. Os incidentes vêm dos textos do Afonso.")}
    {quadro_query("Q10", "A minha data_declaracao está em ISO. A data logística portuguesa está em DD/MM/AAAA. Os dias são o valor absoluto da diferença. No vinho a declaração chinesa de importação é posterior à saída do navio em Leixões, 24 dias.")}
    {quadro_query("Q11", "Parto do XML. Só certificados válidos. Sigo a fatura até à declaração e ao BL, e o Afonso diz o último sítio da carga. O CO-2026-005 do vinho não entra. O têxtil aparece duas vezes porque tem dois certificados, e a declaração está Inspected.")}
    {quadro_query("Q12", "As quatro fontes ao mesmo tempo. Sem certificado válido o vinho sai da conta. Marítimo, duas expedições, 483 920 euros, 17 800 kg e um incidente. Ferroviário, 122 880 euros e o ofício da AT. Aéreo, 141 050 euros e zero incidentes.")}
    """


def documento(aluno: str, subtitulo_curto: str, miolo: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt">
<head>
  <meta charset="utf-8">
  <title>{html.escape(aluno)}</title>
  <style>
    {CSS}
    h1 {{ string-set: doctitulo "{html.escape(aluno)}", docsub "{html.escape(subtitulo_curto)}"; }}
  </style>
</head>
<body>
{miolo}
</body>
</html>
"""


def render(html_str: str, html_path: Path, pdf_path: Path) -> int:
    html_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(html_str, encoding="utf-8")
    subprocess.run(
        [
            CHROMIUM,
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            html_path.resolve().as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    info = subprocess.check_output(["pdfinfo", str(pdf_path)], text=True)
    for linha in info.splitlines():
        if linha.startswith("Pages:"):
            return int(linha.split(":")[1].strip())
    return -1


def main() -> None:
    sum_afonso = (
        "Descrevo o subtópico de logística e transporte em Portugal no Projeto P1. "
        "Implemento oito coleções JSON e quatro textos operacionais, ligo-os por contrato e por documento de transporte "
        "às oito tabelas e aos quatro XML de comércio na China do David Rodrigues, e apresento as consultas Q01, Q02 e Q05 a Q12, "
        "sobre cinco expedições sintéticas."
    )
    abs_afonso = (
        "This report presents the Portugal logistics and transport subtopic of Project P1. "
        "It implements eight JSON collections and four operational texts, links them by contract and transport document "
        "to David Rodrigues's eight trade tables and four XML documents for China, and reports queries Q01, Q02 and Q05 to Q12 "
        "over five synthetic shipments."
    )
    sum_david = (
        "Descrevo o subtópico de comércio na China no Projeto P1. "
        "Implemento oito tabelas relacionais em terceira forma normal e quatro documentos XML validados por XSD, "
        "ligo-os por contrato e por documento de transporte às oito coleções JSON e aos quatro textos de logística em Portugal do Afonso Bitoque, "
        "e apresento as consultas Q03, Q04 e Q05 a Q12, sobre cinco expedições sintéticas."
    )
    abs_david = (
        "This report presents the China trade subtopic of Project P1. "
        "It implements eight relational tables in third normal form and four XSD-validated XML documents, "
        "links them by contract and transport document to Afonso Bitoque's eight JSON collections and four logistics texts for Portugal, "
        "and reports queries Q03, Q04 and Q05 to Q12 over five synthetic shipments."
    )
    indice_afonso = [
        ("1. Domínio, o meu subtópico e os requisitos", ""),
        ("2. As cinco expedições", ""),
        ("3. As minhas duas fontes", ""),
        ("4. Modelos conceptual, lógico e físico de cada fonte", ""),
        ("5. O subtópico do David e as chaves de ligação", ""),
        ("6. Qualidade dos dados do meu lado", ""),
        ("7. Especificação das consultas", ""),
        ("8. Consultas de grupo que cruzam a logística", ""),
        ("9. Execução, contribuição e declaração de uso de IA", ""),
        ("Referências", ""),
        ("Anexos", ""),
    ]
    indice_david = [
        ("1. Domínio, o meu subtópico e os requisitos", ""),
        ("2. As cinco expedições", ""),
        ("3. As minhas duas fontes", ""),
        ("4. Modelos conceptual, lógico e físico de cada fonte", ""),
        ("5. O subtópico do Afonso e as chaves de ligação", ""),
        ("6. Qualidade dos dados do meu lado", ""),
        ("7. Especificação das consultas", ""),
        ("8. Consultas de grupo que cruzam o comércio", ""),
        ("9. Execução, contribuição e declaração de uso de IA", ""),
        ("Referências", ""),
        ("Anexos", ""),
    ]
    afonso = (
        capa(
            "Afonso Bitoque",
            "79925",
            "David Rodrigues",
            "79994",
            "Subtópico de logística e transporte em Portugal. Oito coleções JSON, quatro textos, consultas Q01, Q02 e Q05 a Q12.",
        )
        + frente(sum_afonso, abs_afonso, indice_afonso)
        + corpo_afonso()
        + fecho(
            "Afonso Bitoque (79925)",
            "Fontes A1 e A2, consultas Q01 e Q02, lado logístico de Q05 a Q12.",
            "David Rodrigues (79994)",
            "Fontes D1 e D2, consultas Q03 e Q04, lado comercial de Q05 a Q12.",
            "afonso",
        )
        + anexos_afonso()
    )
    david = (
        capa(
            "David Rodrigues",
            "79994",
            "Afonso Bitoque",
            "79925",
            "Subtópico de comércio na China. Oito tabelas SQL em 3FN, quatro documentos XML, consultas Q03, Q04 e Q05 a Q12.",
        )
        + frente(sum_david, abs_david, indice_david)
        + corpo_david()
        + fecho(
            "David Rodrigues (79994)",
            "Fontes D1 e D2, consultas Q03 e Q04, lado comercial de Q05 a Q12.",
            "Afonso Bitoque (79925)",
            "Fontes A1 e A2, consultas Q01 e Q02, lado logístico de Q05 a Q12.",
            "david",
        )
        + anexos_david()
    )
    destino = ROOT / "report"
    pares = [
        ("afonso", "Afonso Bitoque, logística e transporte em Portugal", "ENTREGA_UNICA_15PAG_AFONSO_BITOQUE_P1", afonso),
        ("david", "David Rodrigues, comércio na China", "ENTREGA_UNICA_15PAG_DAVID_RODRIGUES_P1", david),
    ]
    for chave, sub, nome, miolo in pares:
        html_path = destino / f"{nome}.html"
        pdf_path = destino / f"{nome}.pdf"
        paginas = render(documento(chave, sub, miolo), html_path, pdf_path)
        print(f"{pdf_path.name}: {paginas} páginas")
        if chave == "afonso":
            pdf_afonso = pdf_path
        else:
            pdf_david = pdf_path
    conjunto = destino / "ENTREGA_CONJUNTA_P1_AFONSO_DAVID.pdf"
    subprocess.run(["pdfunite", str(pdf_afonso), str(pdf_david), str(conjunto)], check=True)
    info = subprocess.check_output(["pdfinfo", str(conjunto)], text=True)
    for linha in info.splitlines():
        if linha.startswith("Pages:"):
            print(f"{conjunto.name}: {linha.split(':')[1].strip()} páginas")


if __name__ == "__main__":
    main()
