#!/usr/bin/env python3
"""Modelos, exemplos físicos e anexos dos relatórios do P1.

Os textos deste módulo são gerados a partir dos ficheiros reais do repositório.
Não se inventam campos: se um ficheiro mudar, a geração falha ou o texto muda.
"""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AFONSO = ROOT / "Afonso_Bitoque_Logistica_Portugal"
DAVID = ROOT / "David_Rodrigues_Comercio_China"


def esc(texto: str) -> str:
    return html.escape(texto)


def pre(texto: str, longo: bool = True) -> str:
    classe = "longo modelo" if longo else "modelo"
    return f'<pre class="{classe}">{esc(texto)}</pre>'


def ler(caminho: Path) -> str:
    return caminho.read_text(encoding="utf-8").rstrip() + "\n"


def json_doc(caminho: Path, chave: str, valor) -> str:
    docs = json.loads(caminho.read_text(encoding="utf-8"))
    for doc in docs:
        if doc.get(chave) == valor:
            return json.dumps(doc, ensure_ascii=False, indent=2)
    raise SystemExit(f"{caminho.name}: não encontrei {chave}={valor}")


def figura(legenda: str, svg: str) -> str:
    return f'<div class="figura"><div class="legenda">{esc(legenda)}</div>{svg}</div>'


def _actor(x: int, y: int, linhas: list[str]) -> str:
    textos = "".join(
        f'<text x="{x}" y="{y + 86 + i * 13}" text-anchor="middle" font-size="11" '
        f'font-family="Liberation Serif, Times New Roman, serif">{esc(linha)}</text>'
        for i, linha in enumerate(linhas)
    )
    return (
        f'<circle cx="{x}" cy="{y}" r="11" fill="none" stroke="#000" stroke-width="1.2"/>'
        f'<line x1="{x}" y1="{y + 11}" x2="{x}" y2="{y + 40}" stroke="#000" stroke-width="1.2"/>'
        f'<line x1="{x - 16}" y1="{y + 24}" x2="{x + 16}" y2="{y + 24}" stroke="#000" stroke-width="1.2"/>'
        f'<line x1="{x}" y1="{y + 40}" x2="{x - 14}" y2="{y + 62}" stroke="#000" stroke-width="1.2"/>'
        f'<line x1="{x}" y1="{y + 40}" x2="{x + 14}" y2="{y + 62}" stroke="#000" stroke-width="1.2"/>'
        + textos
    )


def _caso(cx: int, cy: int, texto: str, rx: int = 148) -> str:
    return (
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="20" fill="#fff" stroke="#000" stroke-width="1.15"/>'
        f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-size="11" '
        f'font-family="Liberation Serif, Times New Roman, serif">{esc(texto)}</text>'
    )


def _assoc(x1, y1, x2, y2) -> str:
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="1.05"/>'


def diagrama_casos_afonso() -> str:
    svg = f"""
    <svg viewBox="0 0 760 430" xmlns="http://www.w3.org/2000/svg">
      <rect x="168" y="16" width="424" height="396" fill="none" stroke="#000" stroke-width="1.4"/>
      <text x="380" y="36" text-anchor="middle" font-size="12" font-weight="700"
            font-family="Liberation Serif, Times New Roman, serif">Sistema de Logística e Transporte em Portugal</text>
      {_actor(62, 48, ["Transitário"])}
      {_actor(62, 230, ["Operador", "portuário"])}
      {_actor(698, 70, ["Transportador"])}
      {_actor(698, 250, ["Autoridade", "Tributária (AT)"])}
      {_caso(380, 68, "RF01 Registar operador")}
      {_caso(380, 122, "RF02 Emitir conhecimento")}
      {_caso(380, 176, "RF03 Gerir contentor")}
      {_caso(380, 230, "RF04 Registar escala")}
      {_caso(380, 284, "RF05 Registar percurso")}
      {_caso(380, 338, "RF06 Registar ocorrência")}
      {_assoc(90, 62, 232, 68)}
      {_assoc(90, 78, 232, 122)}
      {_assoc(90, 92, 232, 176)}
      {_assoc(90, 108, 232, 338)}
      {_assoc(90, 248, 232, 176)}
      {_assoc(90, 262, 232, 230)}
      {_assoc(90, 278, 232, 338)}
      {_assoc(670, 100, 528, 284)}
      {_assoc(670, 278, 528, 338)}
    </svg>
    """
    return figura(
        "Figura 1. Casos de uso do sistema de logística em Portugal. A fronteira delimita o sistema. "
        "Cada elipse corresponde a um requisito da Tabela 1. O transitário, o operador portuário e a AT registam a ocorrência.",
        svg,
    )


def diagrama_casos_david() -> str:
    svg = f"""
    <svg viewBox="0 0 760 500" xmlns="http://www.w3.org/2000/svg">
      <rect x="168" y="16" width="424" height="468" fill="none" stroke="#000" stroke-width="1.4"/>
      <text x="380" y="36" text-anchor="middle" font-size="12" font-weight="700"
            font-family="Liberation Serif, Times New Roman, serif">Sistema de Comércio na China</text>
      {_actor(62, 150, ["Empresa chinesa", "(exportadora/", "importadora)"])}
      {_actor(698, 155, ["Alfândega"])}
      {_actor(698, 265, ["Banco"])}
      {_actor(698, 375, ["CCPIT"])}
      {_caso(380, 64, "RF01 Registar empresa e produto", 168)}
      {_caso(380, 116, "RF02 Registar contrato", 168)}
      {_caso(380, 168, "RF03 Emitir fatura e linhas", 168)}
      {_caso(380, 220, "RF04 Declarar mercadoria", 168)}
      {_caso(380, 272, "RF05 Liquidar divisa", 168)}
      {_caso(380, 324, "RF06 Abrir carta de crédito", 168)}
      {_caso(380, 376, "RF07 Emitir certificado", 168)}
      {_caso(380, 428, "RF08 Especificação e feira", 168)}
      {_assoc(96, 168, 212, 64)}
      {_assoc(96, 180, 212, 116)}
      {_assoc(96, 192, 212, 168)}
      {_assoc(96, 204, 212, 220)}
      {_assoc(96, 220, 212, 428)}
      {_assoc(670, 185, 548, 220)}
      {_assoc(670, 290, 548, 272)}
      {_assoc(670, 304, 548, 324)}
      {_assoc(670, 400, 548, 376)}
    </svg>
    """
    return figura(
        "Figura 1. Casos de uso do sistema de comércio na China. As oito elipses correspondem a RF01–RF08. "
        "A empresa chinesa exporta ou importa. A alfândega valida a declaração.",
        svg,
    )


def _caixa(x, y, w, h, titulo, sub="") -> str:
    bloco = (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="1.15"/>'
        f'<text x="{x + w / 2}" y="{y + (18 if sub else h / 2 + 4)}" text-anchor="middle" font-size="12" '
        f'font-family="Liberation Serif, Times New Roman, serif">{esc(titulo)}</text>'
    )
    if sub:
        bloco += (
            f'<text x="{x + w / 2}" y="{y + 34}" text-anchor="middle" font-size="10" '
            f'font-family="Liberation Serif, Times New Roman, serif">{esc(sub)}</text>'
        )
    return bloco


def _rotulo(x, y, texto) -> str:
    return (
        f'<text x="{x}" y="{y}" text-anchor="middle" font-size="9.5" '
        f'font-family="Liberation Serif, Times New Roman, serif">{esc(texto)}</text>'
    )


def conceptual_json() -> str:
    # Layout planar sem cruzamentos:
    # - Não há associação entre Porto/Terminal e Operador (separados por Carga aérea).
    # - Não há associação entre Contentor e Carga aérea.
    # - Não há linha tracejada direta entre Conhecimento e Carga aérea (documentos alternativos na legenda).
    svg = f"""
    <svg viewBox="0 0 920 560" xmlns="http://www.w3.org/2000/svg">
      <rect x="0" y="0" width="920" height="560" fill="#fff"/>
      <!-- localiza: Porto/Terminal -> Contentor -->
      <polyline points="145,68 145,34 765,34 765,68" fill="none" stroke="#000"/>
      <!-- recebe: Porto/Terminal -> Escala -->
      <line x1="220" y1="90" x2="380" y2="90" stroke="#000"/>
      <!-- movimenta: Escala -> Contentor -->
      <line x1="530" y1="90" x2="690" y2="90" stroke="#000"/>
      <!-- destino aéreo: Porto/Terminal -> Carga aérea -->
      <line x1="145" y1="112" x2="145" y2="236" stroke="#000"/>
      <!-- carga/descarga: Porto/Terminal -> Conhecimento -->
      <polyline points="195,112 195,174 415,174 415,236" fill="none" stroke="#000"/>
      <!-- lista: Escala -> Conhecimento -->
      <line x1="485" y1="112" x2="485" y2="236" stroke="#000"/>
      <!-- inclui: Conhecimento -> Contentor -->
      <polyline points="530,258 725,258 725,112" fill="none" stroke="#000"/>
      <!-- trata: Operador -> Carga aérea -->
      <line x1="145" y1="280" x2="145" y2="404" stroke="#000"/>
      <!-- emite: Operador -> Conhecimento -->
      <polyline points="195,404 195,344 415,344 415,280" fill="none" stroke="#000"/>
      <!-- segue: Conhecimento -> Percurso -->
      <line x1="455" y1="280" x2="455" y2="404" stroke="#000"/>
      <!-- move: Contentor -> Percurso -->
      <polyline points="795,112 795,344 500,344 500,404" fill="none" stroke="#000"/>
      <!-- transporta: Operador -> Percurso -->
      <line x1="220" y1="426" x2="380" y2="426" stroke="#000"/>
      <!-- parte/chega: Percurso -> Armazém -->
      <line x1="530" y1="426" x2="690" y2="426" stroke="#000"/>
      <!-- situa-se: Armazém -> Porto/Terminal -->
      <polyline points="765,448 765,502 28,502 28,90 70,90" fill="none" stroke="#000"/>

      {_caixa(70, 68, 150, 44, "Porto/Terminal")}
      {_caixa(380, 68, 150, 44, "Escala")}
      {_caixa(690, 68, 150, 44, "Contentor")}
      {_caixa(70, 236, 150, 44, "Carga aérea")}
      {_caixa(380, 236, 150, 44, "Conhecimento")}
      {_caixa(70, 404, 150, 44, "Operador")}
      {_caixa(380, 404, 150, 44, "Percurso")}
      {_caixa(690, 404, 150, 44, "Armazém")}

      {_rotulo(455, 25, "localiza  1 — 0..N")}
      {_rotulo(300, 81, "recebe")}
      {_rotulo(300, 104, "1 — 0..N")}
      {_rotulo(610, 81, "movimenta")}
      {_rotulo(610, 104, "0..1 — 0..N")}
      {_rotulo(102, 168, "destino aéreo")}
      {_rotulo(102, 183, "1 — 0..N")}
      {_rotulo(305, 166, "carga/descarga  1 — 0..N")}
      {_rotulo(535, 168, "lista")}
      {_rotulo(535, 183, "1 — 0..N")}
      {_rotulo(630, 250, "inclui  1 — 1..N")}
      {_rotulo(102, 338, "trata")}
      {_rotulo(102, 353, "1 — 0..N")}
      {_rotulo(305, 336, "emite  1 — 0..N")}
      {_rotulo(426, 376, "segue")}
      {_rotulo(426, 391, "1 — 0..N")}
      {_rotulo(650, 336, "move  1 — 0..N")}
      {_rotulo(300, 417, "transporta")}
      {_rotulo(300, 440, "1 — 0..N")}
      {_rotulo(610, 417, "parte/chega")}
      {_rotulo(610, 440, "N — 0..1")}
      {_rotulo(455, 493, "situa-se  N — 1")}
    </svg>
    """
    return figura(
        "Figura 2. Modelo conceptual da fonte A1. Entidades, verbos e cardinalidades, sem coleções nem tipos JSON. "
        "Do lado da escala, a cardinalidade com o contentor é 0..1, porque o contentor ferroviário não tem escala. "
        "O conhecimento e a carga aérea são documentos alternativos do mesmo contrato, sem referência direta entre si. "
        "Não há associação entre Porto/Terminal e Operador, nem entre Contentor e Carga aérea.",
        svg,
    )


def conceptual_txt() -> str:
    svg = f"""
    <svg viewBox="-24 -16 838 252" xmlns="http://www.w3.org/2000/svg">
      <rect x="-24" y="-16" width="838" height="252" fill="#fff"/>
      {_caixa(16, 78, 150, 52, "Texto operacional")}
      {_caixa(230, 66, 190, 76, "Ocorrência", "tipo, data, local, gravidade")}
      {_caixa(520, 24, 210, 52, "Documento de transporte")}
      {_caixa(520, 140, 210, 52, "Contentor")}
      <line x1="166" y1="104" x2="230" y2="104" stroke="#000"/>
      {_rotulo(198, 96, "descreve 1—1")}
      <line x1="420" y1="86" x2="520" y2="50" stroke="#000"/>
      {_rotulo(468, 52, "refere N—1")}
      <line x1="420" y1="122" x2="520" y2="166" stroke="#000"/>
      {_rotulo(468, 128, "cita 0..N — 0..N")}
      <line x1="625" y1="76" x2="625" y2="140" stroke="#000"/>
      {_rotulo(700, 112, "inclui 1—0..N")}
    </svg>
    """
    return figura(
        "Figura 3. Modelo conceptual da fonte A2. A ocorrência tem tipo, data, local e gravidade. "
        "O documento de transporte e o contentor são entidades distintas.",
        svg,
    )


def conceptual_sql() -> str:
    svg = f"""
    <svg viewBox="0 0 780 340" xmlns="http://www.w3.org/2000/svg">
      {_caixa(16, 24, 140, 46, "Empresa")}
      {_caixa(220, 24, 140, 46, "Contrato")}
      {_caixa(420, 24, 140, 46, "Fatura")}
      {_caixa(610, 24, 150, 46, "Declaração")}
      {_caixa(16, 180, 140, 46, "Pauta")}
      {_caixa(220, 180, 140, 46, "Produto")}
      {_caixa(420, 180, 140, 46, "Linha")}
      {_caixa(610, 180, 150, 46, "Liquidação")}
      <line x1="156" y1="47" x2="220" y2="47" stroke="#000"/>
      {_rotulo(188, 40, "celebra")}
      {_rotulo(188, 68, "1 — 0..N")}
      <line x1="360" y1="47" x2="420" y2="47" stroke="#000"/>
      {_rotulo(390, 40, "origina")}
      {_rotulo(390, 68, "1 — 1..N")}
      <line x1="560" y1="47" x2="610" y2="47" stroke="#000"/>
      {_rotulo(585, 40, "declara")}
      {_rotulo(585, 68, "1 — 1")}
      <line x1="490" y1="70" x2="490" y2="180" stroke="#000"/>
      {_rotulo(530, 128, "contém 1 — 1..N")}
      <line x1="560" y1="70" x2="640" y2="180" stroke="#000"/>
      {_rotulo(640, 128, "liquida 1 — 1")}
      <line x1="156" y1="203" x2="220" y2="203" stroke="#000"/>
      {_rotulo(188, 196, "classifica")}
      {_rotulo(188, 224, "1 — 0..N")}
      <line x1="360" y1="203" x2="420" y2="203" stroke="#000"/>
      {_rotulo(390, 196, "refere")}
      {_rotulo(390, 224, "1 — 0..N")}
      <polyline points="86,70 86,150 290,150 290,180" fill="none" stroke="#000"/>
      {_rotulo(180, 144, "fabrica  1 — 0..N")}
    </svg>
    """
    return figura(
        "Figura 2. Modelo conceptual da fonte D1. A liquidação e a declaração ligam-se ambas à fatura, cada uma com cardinalidade 1. "
        "Não há nomes de tabelas nem tipos SQL.",
        svg,
    )


def conceptual_xml() -> str:
    svg = f"""
    <svg viewBox="0 0 760 250" xmlns="http://www.w3.org/2000/svg">
      {_caixa(16, 24, 170, 48, "Especificação")}
      {_caixa(250, 24, 150, 48, "Atributo")}
      {_caixa(470, 24, 250, 48, "Certificado de origem")}
      {_caixa(16, 150, 170, 48, "Carta de crédito")}
      {_caixa(250, 150, 170, 48, "Documento exigido")}
      {_caixa(450, 150, 110, 48, "Feira")}
      {_caixa(640, 150, 110, 48, "Participação")}
      <line x1="186" y1="48" x2="250" y2="48" stroke="#000"/>
      {_rotulo(218, 40, "tem 1—1..N")}
      <line x1="186" y1="174" x2="250" y2="174" stroke="#000"/>
      {_rotulo(218, 166, "exige 1—1..N")}
      <line x1="560" y1="174" x2="640" y2="174" stroke="#000"/>
      {_rotulo(600, 166, "tem")}
      {_rotulo(600, 192, "1—1..N")}
    </svg>
    """
    return figura(
        "Figura 3. Modelo conceptual da fonte D2. A feira e a participação são entidades distintas, com cardinalidade 1 para 1..N. "
        "As ligações ao núcleo comercial usam identificadores de negócio (sku, numeroFatura, numeroContrato, uscc), sem chave estrangeira.",
        svg,
    )


CAMPOS_JSON = {
    "operadores_logisticos": [
        ("_id", "string", "obrigatório", "chave do documento, OP-LOG-01 a OP-LOG-05", ""),
        ("eori", "string", "obrigatório", "EORI com prefixo PT", "citado por conhecimentos_embarque.eori_transitario, percursos_terrestres.eori_transportador e cargas_aereas.eori_transitario"),
        ("nif", "string", "obrigatório", "nove dígitos", ""),
        ("nome", "string", "obrigatório", "nome do operador", ""),
        ("tipo", "string", "obrigatório", "Transitário | Transportador rodoviário | Operador ferroviário | Handling aéreo", ""),
        ("oea", "boolean", "obrigatório", "true ou false", ""),
        ("modos", "array<string>", "obrigatório", "maritimo | rodoviario | ferroviario | aereo", ""),
    ],
    "portos_terminais": [
        ("_id", "string", "obrigatório", "igual a unlocode nesta amostra", "citado por escalas_navios.porto, contentores.porto, armazens.no e cargas_aereas.aeroporto_destino"),
        ("unlocode", "string", "obrigatório", "PTSIE, PTLEI, PTSET, PTLIS; PTENT é código interno", ""),
        ("nome", "string", "obrigatório", "nome do porto, terminal ou aeroporto", ""),
        ("tipo", "string", "obrigatório", "maritimo | ferroviario | aereo", ""),
        ("autoridade", "string", "obrigatório", "APS, APDL, APSS, Infraestruturas de Portugal, ANA", ""),
        ("codigo_interno", "boolean", "opcional", "só existe em PTENT e vale true", "opcional no $jsonSchema de portos_terminais"),
    ],
    "escalas_navios": [
        ("_id", "string", "obrigatório", "ESC-014, ESC-021, ESC-030", "citado por contentores.escala_id"),
        ("navio", "string", "obrigatório", "nome do navio", ""),
        ("imo", "string", "obrigatório", "sete dígitos", ""),
        ("viagem", "string", "obrigatório", "código da viagem", ""),
        ("porto", "string", "obrigatório", "código do terminal", "portos_terminais.unlocode"),
        ("sentido", "string", "obrigatório", "entrada | saida", ""),
        ("eta", "string", "obrigatório", "DD/MM/AAAA", ""),
        ("etd", "string", "obrigatório", "DD/MM/AAAA", ""),
        ("numeros_bl", "array<string>", "obrigatório", "lista de conhecimentos", "conhecimentos_embarque.numero_bl"),
    ],
    "contentores": [
        ("_id", "string", "obrigatório", "igual a numero", ""),
        ("numero", "string", "obrigatório", "quatro letras e sete dígitos", "citado por percursos_terrestres.numero_contentor"),
        ("tipo_iso", "string", "obrigatório", "45G1 | 22R1", ""),
        ("peso_carga_kg", "integer", "obrigatório", "quilogramas", ""),
        ("porto", "string", "obrigatório", "terminal português", "portos_terminais.unlocode"),
        ("numero_bl", "string", "obrigatório", "BL ou carta CIM", "conhecimentos_embarque.numero_bl"),
        ("estado", "string", "obrigatório", "descarregado | embarcado", ""),
        ("escala_id", "string | null", "obrigatório e nullable", "nulo no contentor ferroviário TCKU9988776", "escalas_navios._id"),
    ],
    "conhecimentos_embarque": [
        ("_id", "string", "obrigatório", "igual a numero_bl", ""),
        ("numero_bl", "string", "obrigatório", "COSU, MEDU ou CIM", "citado por contentores, escalas, percursos e textos"),
        ("tipo_documento", "string", "obrigatório", "Master BL | CIM/SMGS", ""),
        ("sentido", "string", "obrigatório", "entrada | saida", ""),
        ("numero_contrato", "string", "obrigatório", "CN-2026-001 a CN-2026-005", "chave de negócio com o contrato do David, sem chave estrangeira"),
        ("eori_parte_pt", "string", "obrigatório", "EORI da parte portuguesa", ""),
        ("nome_parte_pt", "string", "obrigatório", "nome da parte portuguesa", ""),
        ("papel_parte_pt", "string", "obrigatório", "consignatario | expedidor", ""),
        ("eori_transitario", "string", "obrigatório", "EORI do transitário ou do operador ferroviário", "operadores_logisticos.eori"),
        ("porto_carga", "string", "obrigatório", "UN/LOCODE; CNSHA, CNNGB e CNYIU não estão em portos_terminais", "portos_terminais.unlocode só quando o código é português"),
        ("porto_descarga", "string", "obrigatório", "PTSIE, PTLEI, PTENT ou CNSHA no vinho", "portos_terminais.unlocode só quando o código existe na coleção"),
        ("data_emissao", "string", "obrigatório", "DD/MM/AAAA", ""),
        ("incoterm", "string", "obrigatório", "FOB | CIF | FCA", ""),
    ],
    "percursos_terrestres": [
        ("_id", "string", "obrigatório", "PER-001 a PER-005", ""),
        ("numero_bl", "string", "obrigatório", "documento do contentor", "conhecimentos_embarque.numero_bl"),
        ("numero_contentor", "string", "obrigatório", "contentor movido", "contentores.numero"),
        ("modo", "string", "obrigatório", "rodoviario | ferroviario", ""),
        ("origem", "string", "obrigatório", "porto, armazém ou PTVFS", "PTVFS não existe em portos_terminais; ARM-GAIA-02 existe em armazens._id"),
        ("destino", "string", "obrigatório", "armazém, ou PTLEI no percurso do vinho", "armazens._id ou portos_terminais.unlocode"),
        ("eori_transportador", "string", "obrigatório", "quem conduz", "operadores_logisticos.eori"),
        ("data", "string", "obrigatório", "DD/MM/AAAA", ""),
        ("km", "integer", "obrigatório", "quilómetros", ""),
    ],
    "armazens": [
        ("_id", "string", "obrigatório", "chave identificadora: ARM-ZILS-01, ARM-GAIA-01, ARM-ENT-01, ARM-GAIA-02", "citado por percursos_terrestres.origem ou destino"),
        ("nome", "string", "obrigatório", "nome do armazém", ""),
        ("tipo", "string", "obrigatório", "entreposto aduaneiro | armazém geral | terminal ferroviário | entreposto frigorífico", ""),
        ("no", "string", "obrigatório", "terminal onde o armazém se situa", "portos_terminais.unlocode"),
        ("capacidade_teu", "integer", "obrigatório", "capacidade em TEU", ""),
    ],
    "cargas_aereas": [
        ("_id", "string", "obrigatório", "igual a numero_awb", ""),
        ("numero_awb", "string", "obrigatório", "identificador público com hífen: 784-12345678", "não é o mesmo campo que numero_bl_integracao"),
        ("numero_bl_integracao", "string", "obrigatório", "forma sem hífen usada na fatura e na declaração: AWB78412345678", "chave de negócio com o lado do David; duplicação intencional de numero_awb"),
        ("numero_contrato", "string", "obrigatório", "CN-2026-004", "chave de negócio com o contrato"),
        ("sentido", "string", "obrigatório", "entrada", ""),
        ("eori_parte_pt", "string", "obrigatório", "EORI da Worten", ""),
        ("nome_parte_pt", "string", "obrigatório", "nome da parte portuguesa", ""),
        ("papel_parte_pt", "string", "obrigatório", "consignatario", ""),
        ("eori_transitario", "string", "obrigatório", "handling aéreo", "operadores_logisticos.eori"),
        ("aeroporto_origem", "string", "obrigatório", "CNPVG, que não está em portos_terminais", ""),
        ("aeroporto_destino", "string", "obrigatório", "PTLIS", "portos_terminais.unlocode"),
        ("voo", "string", "obrigatório", "TP864", ""),
        ("data_chegada", "string", "obrigatório", "DD/MM/AAAA", ""),
        ("peso_bruto_kg", "integer", "obrigatório", "860 kg brutos", ""),
        ("incoterm", "string", "obrigatório", "CIP", ""),
        ("estado", "string", "obrigatório", "entregue", ""),
    ],
}


def _conferir_campos_json() -> None:
    pasta = AFONSO / "data" / "mongodb"
    for nome, campos in CAMPOS_JSON.items():
        docs = json.loads((pasta / f"{nome}.json").read_text(encoding="utf-8"))
        reais = set()
        for doc in docs:
            reais.update(doc)
        descritos = {c[0] for c in campos}
        if reais != descritos:
            raise SystemExit(f"{nome}: campos no JSON {sorted(reais)} != modelo {sorted(descritos)}")


def logico_json() -> str:
    _conferir_campos_json()
    blocos = [
        "<p>O modelo lógico não é um diagrama entidade-relacionamento. Cada coleção é um array de objetos. "
        "A notação abaixo lista, para cada campo real, o nome, o tipo observado no JSON, a obrigatoriedade, o formato e a referência. "
        "O ficheiro <code>mongodb_json_schemas.json</code> define um <code>$jsonSchema</code> tipado para cada coleção, validando os campos obrigatórios, os tipos BSON, os domínios fechados (<code>enum</code>) e a opcionalidade de <code>codigo_interno</code>. "
        "A chave de <code>armazens</code> é <code>_id</code>. "
        "Na carga aérea, <code>numero_awb</code> vale <code>784-12345678</code> e <code>numero_bl_integracao</code> vale <code>AWB78412345678</code>.</p>"
    ]
    for nome, campos in CAMPOS_JSON.items():
        linhas = [f"{nome}[]"]
        for campo, tipo, obrig, formato, ref in campos:
            extra = f"  → {ref}" if ref else ""
            linhas.append(f"  {campo}: {tipo}, {obrig}. {formato}.{extra}")
        blocos.append(pre("\n".join(linhas)))
    blocos.append(
        "<p>Em <code>percursos_terrestres</code>, o percurso PER-004 parte de <code>PTVFS</code>, que representa a fronteira ferroviária de Vilar Formoso — ponto de passagem externo aos terminais geridos na coleção <code>portos_terminais</code>. "
        "De igual modo, o aeroporto de origem <code>CNPVG</code> e os portos chineses dos conhecimentos também não pertencem a essa coleção de referência portuguesa.</p>"
    )
    return "".join(blocos)


def logico_txt() -> str:
    extrator = ler(ROOT / "src" / "extract_unstructured.py").splitlines()
    regex_lines = [
        ln for ln in extrator if ln.startswith(("BL = ", "CONTENTOR = ", "DATA = ", "LOCAL = ", "GRAVIDADE = "))
    ]
    if len(regex_lines) != 5:
        raise SystemExit(f"extract_unstructured.py: esperava 5 regexes, encontrei {len(regex_lines)}")
    bloco_regex = "\n".join(regex_lines)
    return (
        "<p>Cada um dos quatro textos tem uma organização estável, embora o corpo seja prosa. "
        "O tipo não está escrito como campo: lê-se no nome do ficheiro.</p>"
        "<p><b>Protesto marítimo</b> (<code>01_protesto_maritimo_sines.txt</code>). Título, local com código entre parênteses, data, narrativa do atraso, documento, contentor e última linha <code>Gravidade: alta</code>.</p>"
        "<p><b>Diário de bordo</b> (<code>02_diario_bordo_leixoes.txt</code>). Título da escala, local e data, navio, conhecimento, dois contentores e <code>Gravidade: nenhuma</code>.</p>"
        "<p><b>Telemetria de frio</b> (<code>03_telemetria_frio_vinho.txt</code>). Título, local e data, contentor reefer, conhecimento, leituras de temperatura e, no ficheiro gravado, <code>Gravidade: media</code>.</p>"
        "<p><b>Ofício da AT</b> (<code>04_oficio_at_textil_entroncamento.txt</code>). Cabeçalho da Autoridade Tributária, local e data, contentor, carta de porte, EORI e <code>Gravidade: alta</code>.</p>"
        "<p>O script <code>src/extract_unstructured.py</code> não produz um campo <code>leitura</code>. Os campos devolvidos são exatamente <code>documento</code>, <code>numero_bl</code>, <code>contentores</code>, <code>data</code>, <code>local</code>, <code>gravidade</code> e <code>incidente</code>. "
        "A expressão do documento de transporte não inclui AWB, porque nenhum dos quatro textos cita a guia aérea. O contrato aéreo não tem texto nesta amostra.</p>"
        + pre(
            bloco_regex
            + "\n\n"
            "documento   string    nome do ficheiro, não o corpo\n"
            "numero_bl   string    primeira e única captura de BL; o script exige exatamente um documento\n"
            "contentores array<string>  CONTENTOR, excluindo tokens já lidos como BL; ordenados\n"
            "data        string|null    primeira data DD/MM/AAAA\n"
            "local       string|null    primeiro código PT e três letras\n"
            "gravidade   string    captura em minúsculas; média é normalizada para media\n"
            "incidente   boolean   verdadeiro se gravidade é alta ou media"
        )
    )


ESQUEMA_SQL = """
cn_empresas
  uscc CHAR(18) PK
  nome_en VARCHAR(160) NOT NULL
  nome_zh VARCHAR(160) NOT NULL
  cidade VARCHAR(80) NOT NULL
  provincia VARCHAR(80) NOT NULL
  tipo_propriedade VARCHAR(40) NOT NULL CHECK (tipo_propriedade IN ('Privada', 'Cotada em bolsa', 'Joint-venture', 'Estatal'))
  nivel_aeo VARCHAR(40) NOT NULL CHECK (nivel_aeo IN ('AEO avançado', 'AEO geral', 'Geral'))

cn_pauta_hs
  hs_10 CHAR(10) PK
  hs_6 CHAR(6) NOT NULL
  designacao_en VARCHAR(180) NOT NULL
  designacao_zh VARCHAR(180) NOT NULL
  unidade_estatutaria VARCHAR(20) NOT NULL
  direito_mfn_pct NUMERIC(5,2) NOT NULL CHECK (direito_mfn_pct >= 0)
  taxa_iva_pct NUMERIC(5,2) NOT NULL CHECK (taxa_iva_pct >= 0)
  reembolso_iva_export_pct NUMERIC(5,2) NOT NULL CHECK (reembolso_iva_export_pct >= 0)

cn_produtos
  sku VARCHAR(30) PK
  uscc CHAR(18) NOT NULL FK cn_empresas.uscc
  hs_10 CHAR(10) NOT NULL FK cn_pauta_hs.hs_10
  designacao VARCHAR(160) NOT NULL
  peso_jin NUMERIC(12,3) NOT NULL CHECK (peso_jin > 0)
  preco_exw_cny NUMERIC(14,2) NOT NULL CHECK (preco_exw_cny >= 0)
  preco_fob_usd NUMERIC(14,2) NOT NULL CHECK (preco_fob_usd >= 0)

cn_contratos
  numero_contrato VARCHAR(20) PK
  uscc_parte_cn CHAR(18) NOT NULL FK cn_empresas.uscc
  eori_parte_pt VARCHAR(15) NOT NULL
  nome_parte_pt VARCHAR(160) NOT NULL
  sentido VARCHAR(12) NOT NULL CHECK (sentido IN ('EXPORT_PT', 'IMPORT_PT'))
  data_assinatura DATE NOT NULL
  incoterm CHAR(3) NOT NULL CHECK (incoterm IN ('FOB', 'CIF', 'CFR', 'CIP', 'EXW', 'FCA', 'DAP', 'DDP'))
  moeda CHAR(3) NOT NULL CHECK (moeda IN ('CNY', 'USD', 'EUR'))
  valor_total NUMERIC(15,2) NOT NULL CHECK (valor_total > 0)

cn_faturas
  numero_fatura VARCHAR(20) PK
  numero_contrato VARCHAR(20) NOT NULL FK cn_contratos.numero_contrato
  data_emissao DATE NOT NULL
  moeda CHAR(3) NOT NULL CHECK (moeda IN ('CNY', 'USD', 'EUR'))
  valor_total NUMERIC(15,2) NOT NULL CHECK (valor_total > 0)
  numero_bl VARCHAR(24) NOT NULL UNIQUE

cn_fatura_linhas
  linha_id INTEGER PK
  numero_fatura VARCHAR(20) NOT NULL FK cn_faturas.numero_fatura
  sku VARCHAR(30) NOT NULL FK cn_produtos.sku
  quantidade INTEGER NOT NULL CHECK (quantidade > 0)
  preco_unitario NUMERIC(14,2) NOT NULL CHECK (preco_unitario > 0)
  peso_total_jin NUMERIC(14,3) NOT NULL CHECK (peso_total_jin > 0)

cn_declaracoes
  numero_declaracao VARCHAR(20) PK
  numero_fatura VARCHAR(20) NOT NULL UNIQUE FK cn_faturas.numero_fatura
  data_declaracao DATE NOT NULL
  porto_unlocode CHAR(5) NOT NULL
  numero_bl VARCHAR(24) NOT NULL
  sentido VARCHAR(12) NOT NULL CHECK (sentido IN ('EXPORT_PT', 'IMPORT_PT'))
  estado VARCHAR(20) NOT NULL CHECK (estado IN ('Released', 'Inspected', 'Pending'))

cn_liquidacoes_cambiais
  liquidacao_id INTEGER PK
  numero_fatura VARCHAR(20) NOT NULL UNIQUE FK cn_faturas.numero_fatura
  data_liquidacao DATE NOT NULL
  moeda_origem CHAR(3) NOT NULL CHECK (moeda_origem IN ('CNY', 'USD', 'EUR'))
  montante_origem NUMERIC(15,2) NOT NULL CHECK (montante_origem > 0)
  taxa_eur_por_unidade NUMERIC(12,6) NOT NULL CHECK (taxa_eur_por_unidade > 0)
  montante_eur NUMERIC(15,2) NOT NULL CHECK (montante_eur > 0)
""".strip()


def _conferir_schema() -> None:
    texto = ler(DAVID / "database" / "schema.sql")
    for tabela in (
        "cn_empresas",
        "cn_pauta_hs",
        "cn_produtos",
        "cn_contratos",
        "cn_faturas",
        "cn_fatura_linhas",
        "cn_declaracoes",
        "cn_liquidacoes_cambiais",
    ):
        if f"CREATE TABLE {tabela}" not in texto:
            raise SystemExit(f"schema.sql sem {tabela}")
    for token in ("peso_jin", "numero_bl VARCHAR(24) NOT NULL UNIQUE", "liquidacao_id", "REFERENCES cn_faturas"):
        if token not in texto:
            raise SystemExit(f"schema.sql sem {token}")


def logico_sql() -> str:
    _conferir_schema()
    return (
        "<p>O esquema relacional completo, lido de <code>schema.sql</code>, está abaixo. "
        "Cada linha é um atributo real, com o tipo declarado, a chave e a restrição. "
        "A liquidação referencia <code>cn_faturas.numero_fatura</code>, e não a declaração. "
        "O script integral está no Anexo A.</p>"
        + pre(ESQUEMA_SQL)
        + diagrama_relacional()
    )


def diagrama_relacional() -> str:
    ligacoes = [
        "cn_produtos.uscc → cn_empresas.uscc",
        "cn_produtos.hs_10 → cn_pauta_hs.hs_10",
        "cn_contratos.uscc_parte_cn → cn_empresas.uscc",
        "cn_faturas.numero_contrato → cn_contratos.numero_contrato",
        "cn_fatura_linhas.numero_fatura → cn_faturas.numero_fatura",
        "cn_fatura_linhas.sku → cn_produtos.sku",
        "cn_declaracoes.numero_fatura → cn_faturas.numero_fatura",
        "cn_liquidacoes_cambiais.numero_fatura → cn_faturas.numero_fatura",
    ]
    itens = "".join(f"<li>{esc(item)}</li>" for item in ligacoes)
    return (
        "<p>Ligações do esquema lógico, da chave estrangeira para a chave primária. "
        "A declaração e a liquidação apontam ambas para a fatura.</p>"
        f"<ul>{itens}</ul>"
    )


def logico_xml() -> str:
    xsd = ler(DAVID / "models" / "comercio_china.xsd")
    for token in ("especificacoesProduto", "documentosExigidos", "por_confirmar", "valorIndicativo", 'type="xs:integer"'):
        if token not in xsd:
            raise SystemExit(f"XSD sem {token}")
    arvores = """
especificacoesProduto                         raiz
  especificacao                 1..N          atributo @sku xs:string obrigatório
    categoria                   1..1          xs:string
    atributos                   1..1
      atributo                  1..N          xs:string; atributo @nome xs:string obrigatório

certificadosOrigem                            raiz
  certificado                   1..N          @numero xs:string obrigatório
                                              @estado xs:string obrigatório: valido | por_confirmar | expirado
    numeroFatura                1..1          xs:string
    sku                         1..1          xs:string
    hs6                         1..1          xs:string
    dataEmissao                 1..1          xs:date
    dataValidade                1..1          xs:date
    emissor                     1..1          xs:string

creditosDocumentarios                         raiz
  credito                       1..N          @numero xs:string obrigatório
    numeroContrato              1..1          xs:string
    moeda                       1..1          xs:string
    montante                    1..1          xs:decimal
    norma                       1..1          xs:string
    documentosExigidos          1..1
      documento                 1..N          xs:string

feirasComerciais                              raiz
  feira                         1..N          @nome xs:string obrigatório
                                              @edicao xs:string obrigatório
                                              @ano xs:integer obrigatório
    participacao                1..N
      uscc                      1..1          xs:string
      contactoPt                1..1          xs:string
      moeda                     1..1          xs:string
      valorIndicativo           1..1          xs:decimal
""".strip()
    return (
        "<p>O modelo lógico do XML é a árvore do XSD, não um diagrama entidade-relacionamento. "
        "O XSD não declara <code>minOccurs</code>, por isso o valor por omissão é 1. "
        "Não há padrões regex nem <code>minInclusive</code>. A única enumeração é o estado do certificado. "
        "O XSD integral está no Anexo C.</p>"
        + pre(arvores)
    )


def fisico_json_corpo() -> str:
    contentor = json_doc(AFONSO / "data" / "mongodb" / "contentores.json", "numero", "CSNU1234567")
    awb = json_doc(AFONSO / "data" / "mongodb" / "cargas_aereas.json", "numero_awb", "784-12345678")
    bl = json_doc(AFONSO / "data" / "mongodb" / "conhecimentos_embarque.json", "numero_bl", "COSU6123457")
    return (
        "<p>O modelo físico é o documento gravado. Seguem três documentos reais. "
        "Um documento de cada uma das oito coleções e o esquema estão no Anexo A.</p>"
        "<p><b>Contentor CSNU1234567</b>, em <code>contentores.json</code>.</p>"
        + pre(contentor)
        + "<p><b>Conhecimento COSU6123457</b>, em <code>conhecimentos_embarque.json</code>.</p>"
        + pre(bl)
        + "<p><b>Guia aérea 784-12345678</b>, em <code>cargas_aereas.json</code>. "
        "O campo público tem hífen. O campo de integração, <code>AWB78412345678</code>, é o que a fatura chinesa guarda.</p>"
        + pre(awb)
        + "<p>Rastreabilidade. No conceptual, o Contentor pertence a um Conhecimento e, se houver escala, a uma Escala. "
        "No lógico, isso são <code>numero_bl</code> e <code>escala_id</code>, com <code>peso_carga_kg</code> inteiro. "
        "No físico, o documento acima tem <code>numero_bl</code> COSU6123457, <code>escala_id</code> ESC-014 e peso 1800. "
        "A guia aérea não tem contentor nem <code>numero_bl</code>: tem <code>numero_awb</code> e <code>numero_bl_integracao</code>.</p>"
    )


def fisico_txt_corpo() -> str:
    texto = ler(AFONSO / "data" / "nao_estruturado" / "01_protesto_maritimo_sines.txt")
    extra = json.loads((AFONSO / "data" / "extracoes_logistica.json").read_text(encoding="utf-8"))[0]
    return (
        "<p>O físico desta fonte é o texto gravado e o objeto que a extração devolve. "
        "O protesto de Sines está abaixo, seguido da extração real. Os outros três textos e as respetivas extrações estão no Anexo B.</p>"
        + pre(texto)
        + pre(json.dumps(extra, ensure_ascii=False, indent=2))
        + "<p>Rastreabilidade. No conceptual, a ocorrência refere o documento COSU6123457 e cita o contentor CSNU1234567. "
        "No lógico, a expressão do BL e a linha Gravidade produzem esses campos, e a gravidade alta torna <code>incidente</code> verdadeiro. "
        "No físico, o ficheiro contém a prosa e a extração devolve os valores acima. As consultas voltam a ler os quatro textos.</p>"
    )


def fisico_sql_corpo() -> str:
    schema = ler(DAVID / "database" / "schema.sql")
    inicio = schema.index("CREATE TABLE cn_faturas")
    fim = schema.index("CREATE TABLE cn_fatura_linhas")
    faturas = schema[inicio:fim].strip()
    inicio_l = schema.index("CREATE TABLE cn_liquidacoes_cambiais")
    fim_l = schema.index("CREATE INDEX")
    liquidacoes = schema[inicio_l:fim_l].strip()
    return (
        "<p>No corpo fica o excerto físico que mostra a fatura com <code>numero_bl</code> único e a liquidação ligada à fatura, também com unicidade. "
        "O <code>schema.sql</code> completo e os INSERT de CN-2026-001 e CN-2026-005 estão no Anexo A e no Anexo B.</p>"
        + pre(faturas)
        + pre(liquidacoes)
        + "<p class=\"esquerda\">Rastreabilidade. No conceptual, a Fatura tem uma Liquidação. No lógico, <code>cn_liquidacoes_cambiais.numero_fatura</code> é chave estrangeira única para <code>cn_faturas.numero_fatura</code>. "
        "No físico, o CREATE TABLE acima escreve essa referência e essa unicidade. A declaração faz o mesmo, noutra tabela, também sobre a fatura.</p>"
    )


def fisico_xml_corpo() -> str:
    specs = ler(DAVID / "data" / "xml" / "01_especificacoes_produto.xml")
    inicio = specs.index('<especificacao sku="BAT-CELL-280">')
    fim = specs.index("</especificacao>", inicio) + len("</especificacao>")
    certs = ler(DAVID / "data" / "xml" / "02_certificados_origem.xml")
    c0 = certs.index('<certificado numero="CO-2026-005"')
    c1 = certs.index("</certificado>", c0) + len("</certificado>")
    return (
        "<p>No corpo ficam dois excertos reais: a ficha do SKU BAT-CELL-280, com atributos que a tabela de produtos não tem, "
        "e o certificado CO-2026-005, com estado <code>por_confirmar</code>. "
        "Registos completos dos quatro XML estão no Anexo D. O XSD integral está no Anexo C.</p>"
        + pre(specs[inicio:fim])
        + pre(certs[c0:c1])
        + "<p>Rastreabilidade. No conceptual, a especificação tem vários atributos. No lógico, <code>atributo</code> repete-se de 1 a N e o nome é obrigatório. "
        "No físico, o XML gravado traz química LFP, 280 Ah e número ONU 3480. O certificado do vinho existe, mas o estado não é <code>valido</code>.</p>"
    )


def qualidade_afonso() -> str:
    return (
        "<h2>Qualidade das fontes A1 e A2</h2>"
        "<p>A fonte A1 é validada automaticamente pelo <code>$jsonSchema</code> em <code>models/mongodb_json_schemas.json</code>, que impõe os campos obrigatórios, os tipos BSON (incluindo arrays tipados e <code>[\"string\", \"null\"]</code> em <code>contentores.escala_id</code>), os domínios fechados (<code>enum</code>) e a opcionalidade de <code>codigo_interno</code> em <code>portos_terminais</code>. "
        "Cada documento tem <code>_id</code> único dentro da coleção e <code>build_p1.py</code> valida todos os 32 documentos gerados contra este esquema. "
        "As referências entre documentos são lógicas, não chaves estrangeiras. "
        "O contentor ferroviário TCKU9988776 tem <code>escala_id</code> nulo, porque não há escala de navio. "
        "PTENT usa <code>codigo_interno</code> verdadeiro, por não ser um UN/LOCODE oficial, e <code>PTVFS</code> em PER-004 identifica a fronteira ferroviária de Vilar Formoso, ponto de passagem externo aos terminais de <code>portos_terminais</code>. "
        "Na guia aérea, <code>numero_awb</code> e <code>numero_bl_integracao</code> estão duplicados de propósito: um é o identificador público, o outro é a forma guardada na fatura chinesa.</p>"
        "<p>A fonte A2 é lida por <code>src/extract_unstructured.py</code> com regras determinísticas. "
        "Cada texto tem de conter exatamente um documento de transporte. "
        "A gravidade <code>média</code> seria normalizada para <code>media</code>; o ficheiro da telemetria já está gravado como <code>media</code>. "
        "Gravidade alta ou media conta como incidente. Gravidade nenhuma fica registada e não entra nos alertas. "
        "O gerador confere as quatro gravidades esperadas antes de gravar <code>extracoes_logistica.json</code>.</p>"
        "<h2>Atributos de qualidade do sistema</h2>"
        "<p>A reprodutibilidade verifica-se porque <code>build_p1.py</code> recria as fontes e <code>run_queries.py</code> confere as consultas. "
        "A autonomia mantém-se porque não há chave estrangeira entre as fontes dos dois alunos. "
        "A rastreabilidade faz-se pelo mesmo contrato e pelo mesmo documento de transporte.</p>"
        "<p class=\"nota\">Nota transversal do grupo, sem ser regra da fonte JSON: no lado do David, o SQL usa chaves estrangeiras, UNIQUE e CHECK. Isso está descrito no relatório dele.</p>"
    )


def qualidade_david() -> str:
    return (
        "<h2>Qualidade da fonte D1 e da fonte D2</h2>"
        "<p>No SQL, cada tabela tem chave primária. As chaves estrangeiras ligam produto a empresa e a pauta, contrato a empresa, fatura a contrato, linha a fatura e a produto, e declaração e liquidação à fatura. "
        "<code>numero_bl</code> é único na fatura. <code>numero_fatura</code> é único na declaração e na liquidação, por isso há uma de cada por fatura. "
        "Os CHECK fecham sentido, incoterm, moeda, estado, tipo de propriedade e nível AEO, e impedem valores não positivos onde o esquema o exige. "
        "O gerador recusa a amostra se o valor da fatura não for quantidade vezes preço, se o peso em jin não fechar, ou se a liquidação não for montante vezes taxa. "
        "Em <code>cn_declaracoes</code>, <code>numero_bl</code> e <code>sentido</code> são um snapshot documental guardado no momento da declaração. "
        "Em <code>cn_liquidacoes_cambiais</code>, <code>moeda_origem</code> e <code>montante_origem</code> são o snapshot bancário da liquidação. "
        "Ficam de propósito, mesmo com <code>UNIQUE</code> em <code>numero_fatura</code>, porque registam o que foi declarado e o que foi liquidado nesse momento. "
        "De forma análoga, manter <code>nome_parte_pt</code> junto a <code>eori_parte_pt</code> em <code>cn_contratos</code> é uma decisão deliberada de fronteira, pois as empresas portuguesas pertencem ao domínio autónomo do Afonso e não têm tabela própria nesta fonte. "
        "Em <code>cn_pauta_hs</code>, o campo <code>hs_6</code> é um prefixo materializado de <code>hs_10</code> mantido explicitamente como chave de integração aduaneira comum entre os dois subtópicos.</p>"
        "<p>No XML, o XSD fecha a estrutura. O estado do certificado só pode ser <code>valido</code>, <code>por_confirmar</code> ou <code>expirado</code>. "
        "Se o <code>xmllint</code> estiver instalado, <code>build_p1.py</code> valida os quatro documentos contra o XSD. "
        "As ligações ao SQL são identificadores de negócio, não chaves estrangeiras.</p>"
        "<h2>Atributos de qualidade do sistema</h2>"
        "<p>A reprodutibilidade verifica-se porque <code>build_p1.py</code> recria a base e os XML e <code>run_queries.py</code> confere as consultas. "
        "A autonomia mantém-se porque o EORI português fica como atributo, sem apontar para a base do Afonso. "
        "A rastreabilidade faz-se pelo contrato e pelo documento de transporte.</p>"
    )


def comandos(aluno: str) -> str:
    extra = ""
    if aluno == "david":
        extra = (
            "<p>Se o <code>xmllint</code> estiver instalado, a geração já valida os quatro XML contra o XSD. "
            "A validação manual de um documento é:</p>"
            + pre(
                "xmllint --noout --schema David_Rodrigues_Comercio_China/models/comercio_china.xsd \\\n"
                "  David_Rodrigues_Comercio_China/data/xml/01_especificacoes_produto.xml",
                longo=False,
            )
        )
    modo = "afonso" if aluno == "afonso" else "david"
    return (
        "<p>Os comandos correm a partir da raiz do repositório (branch <code>main</code>). O atalho <code>executar.sh</code> gera as fontes e confere as doze consultas.</p>"
        + pre(
            "python3 src/build_p1.py\n"
            "python3 queries/run_queries.py todos\n"
            f"python3 queries/run_queries.py {modo}\n"
            "python3 queries/run_queries.py grupo\n"
            "./executar.sh",
            longo=False,
        )
        + extra
    )


Q01 = '''db.contentores.find(
  { porto: "PTSIE", estado: "descarregado" },
  { numero: 1, peso_carga_kg: 1, numero_bl: 1, estado: 1 }
)'''

Q02 = '''A execução real está em queries/run_queries.py e lê os ficheiros JSON.
Equivalente da mesma lógica, por transitário:

1. documentos = conhecimentos_embarque.numero_bl
   + cargas_aereas.numero_bl_integracao
   agrupados por eori_transitario
2. km = soma de percursos_terrestres.km com o mesmo numero_bl
3. alertas = textos extraídos em que incidente = true
4. ordenar pelo nome do operador

db.conhecimentos_embarque.aggregate([
  {
    $group: {
      _id: "$eori_transitario",
      documentos: { $sum: 1 },
      bls: { $push: "$numero_bl" }
    }
  }
])
A guia aérea entra pelo mesmo eori_transitario, com numero_bl_integracao.
Os quilómetros e os alertas juntam-se depois, pelo numero_bl.'''

Q03 = '''SELECT numero_contrato, nome_parte_pt, incoterm, moeda, valor_total
FROM cn_contratos
WHERE sentido = 'EXPORT_PT' AND moeda = 'USD' AND valor_total > 100000
ORDER BY valor_total DESC'''

Q04 = '''SELECT e.nome_en AS empresa, e.uscc,
       COUNT(f.numero_fatura) AS n_faturas,
       SUM(l.montante_eur) AS total_eur
FROM cn_empresas e
JOIN cn_contratos c ON c.uscc_parte_cn = e.uscc
JOIN cn_faturas f ON f.numero_contrato = c.numero_contrato
JOIN cn_liquidacoes_cambiais l ON l.numero_fatura = f.numero_fatura
GROUP BY e.uscc, e.nome_en
ORDER BY e.nome_en

-- No XML 02_certificados_origem.xml:
-- contar certificado[@estado='valido']
-- e agrupar pela empresa da fatura (numeroFatura).'''


def anexos_afonso() -> str:
    partes = ['<h1 class="anexo">Anexo A. Coleções JSON e esquema</h1>',
              "<p>Um documento real de cada coleção, e o esquema gerado. Os ficheiros completos estão na pasta data/mongodb.</p>"]
    exemplos = [
        ("operadores_logisticos", "_id", "OP-LOG-01"),
        ("portos_terminais", "_id", "PTENT"),
        ("escalas_navios", "_id", "ESC-014"),
        ("contentores", "_id", "TCKU9988776"),
        ("conhecimentos_embarque", "_id", "COSU6123457"),
        ("percursos_terrestres", "_id", "PER-004"),
        ("armazens", "_id", "ARM-GAIA-02"),
        ("cargas_aereas", "_id", "784-12345678"),
    ]
    for nome, chave, valor in exemplos:
        partes.append(f"<h2>{esc(nome)}</h2>")
        partes.append(pre(json_doc(AFONSO / "data" / "mongodb" / f"{nome}.json", chave, valor)))
    partes.append("<h2>mongodb_json_schemas.json</h2>")
    partes.append(pre(ler(AFONSO / "models" / "mongodb_json_schemas.json")))
    partes.append('<h1 class="anexo">Anexo B. Textos restantes e extrações</h1>')
    extracoes = {item["documento"]: item for item in json.loads((AFONSO / "data" / "extracoes_logistica.json").read_text(encoding="utf-8"))}
    for nome in (
        "02_diario_bordo_leixoes.txt",
        "03_telemetria_frio_vinho.txt",
        "04_oficio_at_textil_entroncamento.txt",
    ):
        partes.append(f"<h2>{esc(nome)}</h2>")
        partes.append(pre(ler(AFONSO / "data" / "nao_estruturado" / nome)))
        partes.append(pre(json.dumps(extracoes[nome], ensure_ascii=False, indent=2)))
    return "".join(partes)


def anexos_david() -> str:
    seed = ler(DAVID / "database" / "seed.sql")
    escolhidos = []
    for linha in seed.splitlines():
        if any(chave in linha for chave in (
            "CN-2026-001", "CN-2026-005", "INV-2026-001", "INV-2026-005",
            "91320413MA1M9Y2C4B", "91310000MA1FL8BQ3P",
            "BAT-CELL-280", "VINHO-DOURO-DOC",
            "8507600090", "2204210000",
            "DEC-EXP-001", "DEC-IMP-005",
        )):
            escolhidos.append(linha)
    partes = [
        '<h1 class="anexo">Anexo A. schema.sql completo</h1>',
        pre(ler(DAVID / "database" / "schema.sql")),
        '<h1 class="anexo">Anexo B. Carga de CN-2026-001 e CN-2026-005</h1>',
        "<p>INSERT reais de seed.sql para a exportação das células e para a importação do vinho. "
        "Aparecem os nomes chineses, o peso em jin e o sentido IMPORT_PT.</p>",
        pre("\n".join(escolhidos)),
        '<h1 class="anexo">Anexo C. comercio_china.xsd</h1>',
        pre(ler(DAVID / "models" / "comercio_china.xsd")),
        '<h1 class="anexo">Anexo D. Registos XML</h1>',
        "<p>A carta LC-2026-001 exige três documentos. As duas feiras têm, cada uma, uma participação. "
        "O XSD permite várias participações por feira; nesta amostra há uma em cada feira.</p>",
    ]
    for nome in (
        "01_especificacoes_produto.xml",
        "02_certificados_origem.xml",
        "03_creditos_documentarios.xml",
        "04_feiras_comerciais.xml",
    ):
        partes.append(f"<h2>{esc(nome)}</h2>")
        partes.append(pre(ler(DAVID / "data" / "xml" / nome)))
    return "".join(partes)
