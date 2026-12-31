#!/usr/bin/env python3
"""Gera as fontes do P1 reduzido.

David (comércio na China): 8 tabelas SQLite + 4 documentos XML.
Afonso (logística e transporte em Portugal): 8 coleções JSON + 4 textos.

Os dados são sintéticos e coerentes entre si. O mesmo contrato, a mesma fatura
e o mesmo documento de transporte aparecem dos dois lados, para as consultas
cruzadas e para o P2.
"""

from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
import xml.etree.ElementTree as ET
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_unstructured import extrair_pasta

ROOT = Path(__file__).resolve().parents[1]
DAVID = ROOT / "David_Rodrigues_Comercio_China"
AFONSO = ROOT / "Afonso_Bitoque_Logistica_Portugal"


EMPRESAS = [
    ("91320413MA1M9Y2C4B", "CALB Co., Ltd.", "中创新航科技股份有限公司", "Changzhou", "Jiangsu", "Privada", "AEO avançado"),
    ("91440300192317458F", "BYD Company Limited", "比亚迪股份有限公司", "Shenzhen", "Guangdong", "Cotada em bolsa", "AEO avançado"),
    ("91330782MA28K7P12X", "Yiwu LusoTex Trading Co.", "义乌葡华贸易有限公司", "Yiwu", "Zhejiang", "Privada", "Geral"),
    ("9144030071526726XG", "SZ DJI Technology Co., Ltd.", "深圳市大疆创新科技有限公司", "Shenzhen", "Guangdong", "Privada", "AEO avançado"),
    ("91310000MA1FL8BQ3P", "Shanghai Porto Wine Import Co.", "上海葡岸葡萄酒进口有限公司", "Shanghai", "Shanghai", "Joint-venture", "Geral"),
]

PAUTA = [
    ("8507600090", "850760", "Lithium-ion cells", "锂离子电芯", "个", 10.00, 13.00, 13.00),
    ("8507600010", "850760", "Lithium-ion battery packs", "锂离子电池组", "个", 10.00, 13.00, 13.00),
    ("6203420000", "620342", "Men's cotton trousers", "棉制男裤", "件", 6.00, 13.00, 13.00),
    ("8525890000", "852589", "Video cameras", "视频摄像机", "个", 0.00, 13.00, 13.00),
    ("2204210000", "220421", "Wine in containers up to 2 litres", "葡萄酒", "升", 14.00, 13.00, 0.00),
]

PRODUTOS = [
    ("BAT-CELL-280", "91320413MA1M9Y2C4B", "8507600090", "Célula LFP 280 Ah", 1.20, 420.00, 62.00),
    ("BYD-PACK-LFP", "91440300192317458F", "8507600010", "Pack LFP para veículo elétrico", 800.00, 58000.00, 8500.00),
    ("TEX-TROUSER-M", "91330782MA28K7P12X", "6203420000", "Calças de algodão homem tamanho M", 1.10, 48.00, 7.50),
    ("DJI-MINI-4", "9144030071526726XG", "8525890000", "Drone com câmara 4K", 0.80, 2100.00, 310.00),
    ("VINHO-DOURO-DOC", "91310000MA1FL8BQ3P", "2204210000", "Vinho Douro DOC 2023 (importado)", 2.40, 62.50, 8.70),
]

CONTRATOS = [
    ("CN-2026-001", "91320413MA1M9Y2C4B", "PT517890123", "CALB Portugal, S.A.", "EXPORT_PT", "2026-01-15", "FOB", "USD", 186000.00),
    ("CN-2026-002", "91440300192317458F", "PT500234567", "Salvador Caetano Auto, S.A.", "EXPORT_PT", "2026-01-20", "CIF", "USD", 340000.00),
    ("CN-2026-003", "91330782MA28K7P12X", "PT504998877", "Varziela Chinarte, Lda.", "EXPORT_PT", "2026-02-02", "FCA", "CNY", 960000.00),
    ("CN-2026-004", "9144030071526726XG", "PT500246810", "Worten - Equipamentos para o Lar, S.A.", "EXPORT_PT", "2026-02-10", "CIP", "USD", 155000.00),
    ("CN-2026-005", "91310000MA1FL8BQ3P", "PT509998887", "Douro Wine Export, Lda.", "IMPORT_PT", "2026-02-18", "CIF", "EUR", 48000.00),
]

FATURAS = [
    ("INV-2026-001", "CN-2026-001", "2026-02-10", "USD", 186000.00, "COSU6123457"),
    ("INV-2026-002", "CN-2026-002", "2026-02-12", "USD", 340000.00, "COSU7700011"),
    ("INV-2026-003", "CN-2026-003", "2026-02-20", "CNY", 960000.00, "CIMYIWU2026088"),
    ("INV-2026-004", "CN-2026-004", "2026-03-01", "USD", 155000.00, "AWB78412345678"),
    ("INV-2026-005", "CN-2026-005", "2026-03-05", "EUR", 48000.00, "MEDU4455667"),
]

LINHAS = [
    (1, "INV-2026-001", "BAT-CELL-280", 3000, 62.00, 3600.00),
    (2, "INV-2026-002", "BYD-PACK-LFP", 40, 8500.00, 32000.00),
    (3, "INV-2026-003", "TEX-TROUSER-M", 20000, 48.00, 22000.00),
    (4, "INV-2026-004", "DJI-MINI-4", 500, 310.00, 400.00),
    (5, "INV-2026-005", "VINHO-DOURO-DOC", 6000, 8.00, 14400.00),
]

DECLARACOES = [
    ("DEC-EXP-001", "INV-2026-001", "2026-02-18", "CNSHA", "COSU6123457", "EXPORT_PT", "Released"),
    ("DEC-EXP-002", "INV-2026-002", "2026-02-22", "CNNGB", "COSU7700011", "EXPORT_PT", "Released"),
    ("DEC-EXP-003", "INV-2026-003", "2026-02-25", "CNYIU", "CIMYIWU2026088", "EXPORT_PT", "Inspected"),
    ("DEC-EXP-004", "INV-2026-004", "2026-03-04", "CNPVG", "AWB78412345678", "EXPORT_PT", "Released"),
    ("DEC-IMP-005", "INV-2026-005", "2026-04-02", "CNSHA", "MEDU4455667", "IMPORT_PT", "Pending"),
]

LIQUIDACOES = [
    (1, "INV-2026-001", "2026-02-28", "USD", 186000.00, 0.92, 171120.00),
    (2, "INV-2026-002", "2026-03-01", "USD", 340000.00, 0.92, 312800.00),
    (3, "INV-2026-003", "2026-03-05", "CNY", 960000.00, 0.128, 122880.00),
    (4, "INV-2026-004", "2026-03-12", "USD", 155000.00, 0.91, 141050.00),
    (5, "INV-2026-005", "2026-03-20", "EUR", 48000.00, 1.0, 48000.00),
]


def _indent(elem: ET.Element, level: int = 0) -> None:
    pad = "\n" + "  " * level
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = pad + "  "
        for child in elem:
            _indent(child, level + 1)
        if not elem.tail or not elem.tail.strip():
            elem.tail = pad
    if level and (not elem.tail or not elem.tail.strip()):
        elem.tail = pad


def escrever_xml(path: Path, root: ET.Element) -> None:
    _indent(root)
    tree = ET.ElementTree(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    tree.write(path, encoding="utf-8", xml_declaration=True)


def validar_modelo_david() -> None:
    for uscc, *_ in EMPRESAS:
        if len(uscc) != 18:
            raise SystemExit(f"USCC inválido: {uscc}")
    produtos = {p[0]: p for p in PRODUTOS}
    faturas = {f[0]: f for f in FATURAS}
    for linha in LINHAS:
        _, fatura, sku, qtd, preco, peso = linha
        if round(qtd * preco, 2) != faturas[fatura][4]:
            raise SystemExit(f"Total da fatura {fatura} não bate com a linha")
        if round(qtd * produtos[sku][4], 2) != peso:
            raise SystemExit(f"Peso em jin incoerente na linha {linha[0]}")
    for liq in LIQUIDACOES:
        if round(liq[4] * liq[5], 2) != liq[6]:
            raise SystemExit(f"Liquidação {liq[0]} não bate com a taxa")


def construir_david() -> None:
    validar_modelo_david()
    db_path = DAVID / "data" / "comercio_china.sqlite"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    schema = (DAVID / "database" / "schema.sql").read_text(encoding="utf-8")
    conn.executescript(schema)
    conn.executemany("INSERT INTO cn_empresas VALUES (?,?,?,?,?,?,?)", EMPRESAS)
    conn.executemany("INSERT INTO cn_pauta_hs VALUES (?,?,?,?,?,?,?,?)", PAUTA)
    conn.executemany("INSERT INTO cn_produtos VALUES (?,?,?,?,?,?,?)", PRODUTOS)
    conn.executemany("INSERT INTO cn_contratos VALUES (?,?,?,?,?,?,?,?,?)", CONTRATOS)
    conn.executemany("INSERT INTO cn_faturas VALUES (?,?,?,?,?,?)", FATURAS)
    conn.executemany("INSERT INTO cn_fatura_linhas VALUES (?,?,?,?,?,?)", LINHAS)
    conn.executemany("INSERT INTO cn_declaracoes VALUES (?,?,?,?,?,?,?)", DECLARACOES)
    conn.executemany("INSERT INTO cn_liquidacoes_cambiais VALUES (?,?,?,?,?,?,?)", LIQUIDACOES)
    conn.commit()
    tabelas = [
        r[0]
        for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
    ]
    conn.close()
    if len(tabelas) != 8:
        raise SystemExit(f"Esperava 8 tabelas, encontrei {tabelas}")

    xml_dir = DAVID / "data" / "xml"
    specs = ET.Element("especificacoesProduto")
    atributos = {
        "BAT-CELL-280": ("bateria", [("quimica", "LFP"), ("capacidade_ah", "280"), ("numero_un", "3480")]),
        "BYD-PACK-LFP": ("bateria", [("quimica", "LFP"), ("energia_kwh", "64"), ("numero_un", "3480")]),
        "TEX-TROUSER-M": ("textil", [("composicao", "100% algodao"), ("tamanho", "M"), ("oeko_tex", "sim")]),
        "DJI-MINI-4": ("eletronica", [("peso_g", "249"), ("camera_mp", "48"), ("litio", "sim")]),
        "VINHO-DOURO-DOC": ("vinho", [("colheita", "2023"), ("regiao", "Douro"), ("alcool_pct", "13.5"), ("garrafa_ml", "750")]),
    }
    for sku, (categoria, pares) in atributos.items():
        esp = ET.SubElement(specs, "especificacao", sku=sku)
        ET.SubElement(esp, "categoria").text = categoria
        bloco = ET.SubElement(esp, "atributos")
        for nome, valor in pares:
            ET.SubElement(bloco, "atributo", nome=nome).text = valor
    escrever_xml(xml_dir / "01_especificacoes_produto.xml", specs)

    certs = ET.Element("certificadosOrigem")
    for numero, fatura, sku, hs6, emissao, validade, estado in [
        ("CO-2026-001", "INV-2026-001", "BAT-CELL-280", "850760", "2026-02-15", "2026-08-15", "valido"),
        ("CO-2026-002", "INV-2026-002", "BYD-PACK-LFP", "850760", "2026-02-16", "2026-08-16", "valido"),
        ("CO-2026-003", "INV-2026-003", "TEX-TROUSER-M", "620342", "2026-02-18", "2026-08-18", "valido"),
        ("CO-2026-003B", "INV-2026-003", "TEX-TROUSER-M", "620342", "2026-02-18", "2026-08-18", "valido"),
        ("CO-2026-004", "INV-2026-004", "DJI-MINI-4", "852589", "2026-02-28", "2026-08-28", "valido"),
        ("CO-2026-005", "INV-2026-005", "VINHO-DOURO-DOC", "220421", "2026-03-01", "2026-09-01", "por_confirmar"),
    ]:
        cert = ET.SubElement(certs, "certificado", numero=numero, estado=estado)
        ET.SubElement(cert, "numeroFatura").text = fatura
        ET.SubElement(cert, "sku").text = sku
        ET.SubElement(cert, "hs6").text = hs6
        ET.SubElement(cert, "dataEmissao").text = emissao
        ET.SubElement(cert, "dataValidade").text = validade
        ET.SubElement(cert, "emissor").text = "CCPIT"
    escrever_xml(xml_dir / "02_certificados_origem.xml", certs)

    creditos = ET.Element("creditosDocumentarios")
    for numero, contrato, moeda, montante in [
        ("LC-2026-001", "CN-2026-001", "USD", "186000.00"),
        ("LC-2026-002", "CN-2026-002", "USD", "340000.00"),
        ("LC-2026-004", "CN-2026-004", "USD", "155000.00"),
    ]:
        credito = ET.SubElement(creditos, "credito", numero=numero)
        ET.SubElement(credito, "numeroContrato").text = contrato
        ET.SubElement(credito, "moeda").text = moeda
        ET.SubElement(credito, "montante").text = montante
        ET.SubElement(credito, "norma").text = "UCP 600"
        docs = ET.SubElement(credito, "documentosExigidos")
        for nome in ("Fatura comercial", "Documento de transporte", "Certificado de origem"):
            ET.SubElement(docs, "documento").text = nome
    escrever_xml(xml_dir / "03_creditos_documentarios.xml", creditos)

    feiras = ET.Element("feirasComerciais")
    feira_1 = ET.SubElement(feiras, "feira", nome="Canton Fair", edicao="135", ano="2024")
    p1 = ET.SubElement(feira_1, "participacao")
    ET.SubElement(p1, "uscc").text = "91330782MA28K7P12X"
    ET.SubElement(p1, "contactoPt").text = "Varziela Chinarte, Lda."
    ET.SubElement(p1, "moeda").text = "CNY"
    ET.SubElement(p1, "valorIndicativo").text = "900000"
    feira_2 = ET.SubElement(feiras, "feira", nome="CIIE", edicao="8", ano="2025")
    p2 = ET.SubElement(feira_2, "participacao")
    ET.SubElement(p2, "uscc").text = "9144030071526726XG"
    ET.SubElement(p2, "contactoPt").text = "Worten - Equipamentos para o Lar, S.A."
    ET.SubElement(p2, "moeda").text = "USD"
    ET.SubElement(p2, "valorIndicativo").text = "150000"
    escrever_xml(xml_dir / "04_feiras_comerciais.xml", feiras)

    seed = DAVID / "database" / "seed.sql"
    linhas = ["PRAGMA foreign_keys = ON;", "BEGIN;"]
    def inserts(tabela: str, linhas_dados: list[tuple]) -> None:
        for linha in linhas_dados:
            valores = []
            for valor in linha:
                if isinstance(valor, str):
                    valores.append("'" + valor.replace("'", "''") + "'")
                else:
                    valores.append(str(valor))
            linhas.append(f"INSERT INTO {tabela} VALUES ({', '.join(valores)});")
    inserts("cn_empresas", EMPRESAS)
    inserts("cn_pauta_hs", PAUTA)
    inserts("cn_produtos", PRODUTOS)
    inserts("cn_contratos", CONTRATOS)
    inserts("cn_faturas", FATURAS)
    inserts("cn_fatura_linhas", LINHAS)
    inserts("cn_declaracoes", DECLARACOES)
    inserts("cn_liquidacoes_cambiais", LIQUIDACOES)
    linhas.append("COMMIT;")
    seed.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    if shutil.which("xmllint"):
        esquema = DAVID / "models" / "comercio_china.xsd"
        for documento in sorted(xml_dir.glob("*.xml")):
            subprocess.run(
                ["xmllint", "--noout", "--schema", str(esquema), str(documento)],
                check=True,
                capture_output=True,
            )


COLECOES = {
    "operadores_logisticos": [
        {"_id": "OP-LOG-01", "eori": "PT501112223", "nif": "501112223", "nome": "Transinsular - Transportes Marítimos, S.A.", "tipo": "Transitário", "oea": True, "modos": ["maritimo"]},
        {"_id": "OP-LOG-02", "eori": "PT502223334", "nif": "502223334", "nome": "Luís Simões Logística Integrada, S.A.", "tipo": "Transportador rodoviário", "oea": True, "modos": ["rodoviario"]},
        {"_id": "OP-LOG-03", "eori": "PT503334445", "nif": "503334445", "nome": "Medway - Operador Ferroviário de Mercadorias, S.A.", "tipo": "Operador ferroviário", "oea": True, "modos": ["ferroviario"]},
        {"_id": "OP-LOG-04", "eori": "PT504445556", "nif": "504445556", "nome": "Portway - Handling de Portugal, S.A.", "tipo": "Handling aéreo", "oea": False, "modos": ["aereo"]},
        {"_id": "OP-LOG-05", "eori": "PT505556667", "nif": "505556667", "nome": "Rangel Invest, S.A.", "tipo": "Transitário", "oea": True, "modos": ["maritimo", "rodoviario"]},
    ],
    "portos_terminais": [
        {"_id": "PTSIE", "unlocode": "PTSIE", "nome": "Porto de Sines", "tipo": "maritimo", "autoridade": "APS"},
        {"_id": "PTLEI", "unlocode": "PTLEI", "nome": "Porto de Leixões", "tipo": "maritimo", "autoridade": "APDL"},
        {"_id": "PTSET", "unlocode": "PTSET", "nome": "Porto de Setúbal", "tipo": "maritimo", "autoridade": "APSS"},
        {"_id": "PTENT", "unlocode": "PTENT", "nome": "Terminal Ferroviário do Entroncamento", "tipo": "ferroviario", "autoridade": "Infraestruturas de Portugal", "codigo_interno": True},
        {"_id": "PTLIS", "unlocode": "PTLIS", "nome": "Aeroporto Humberto Delgado", "tipo": "aereo", "autoridade": "ANA"},
    ],
    "escalas_navios": [
        {"_id": "ESC-014", "navio": "COSCO SHIPPING AZALEA", "imo": "9400123", "viagem": "026E", "porto": "PTSIE", "sentido": "entrada", "eta": "12/03/2026", "etd": "14/03/2026", "numeros_bl": ["COSU6123457"]},
        {"_id": "ESC-021", "navio": "COSCO SHIPPING PEONY", "imo": "9400456", "viagem": "019W", "porto": "PTLEI", "sentido": "entrada", "eta": "18/03/2026", "etd": "19/03/2026", "numeros_bl": ["COSU7700011"]},
        {"_id": "ESC-030", "navio": "MSC DOURO", "imo": "9388771", "viagem": "004E", "porto": "PTLEI", "sentido": "saida", "eta": "08/03/2026", "etd": "09/03/2026", "numeros_bl": ["MEDU4455667"]},
    ],
    "contentores": [
        {"_id": "CSNU1234567", "numero": "CSNU1234567", "tipo_iso": "45G1", "peso_carga_kg": 1800, "porto": "PTSIE", "numero_bl": "COSU6123457", "estado": "descarregado", "escala_id": "ESC-014"},
        {"_id": "BMOU1111001", "numero": "BMOU1111001", "tipo_iso": "45G1", "peso_carga_kg": 8000, "porto": "PTLEI", "numero_bl": "COSU7700011", "estado": "descarregado", "escala_id": "ESC-021"},
        {"_id": "BMOU1111002", "numero": "BMOU1111002", "tipo_iso": "45G1", "peso_carga_kg": 8000, "porto": "PTLEI", "numero_bl": "COSU7700011", "estado": "descarregado", "escala_id": "ESC-021"},
        {"_id": "TCKU9988776", "numero": "TCKU9988776", "tipo_iso": "45G1", "peso_carga_kg": 11000, "porto": "PTENT", "numero_bl": "CIMYIWU2026088", "estado": "descarregado", "escala_id": None},
        {"_id": "MSCU4455661", "numero": "MSCU4455661", "tipo_iso": "22R1", "peso_carga_kg": 7200, "porto": "PTLEI", "numero_bl": "MEDU4455667", "estado": "embarcado", "escala_id": "ESC-030"},
    ],
    "conhecimentos_embarque": [
        {"_id": "COSU6123457", "numero_bl": "COSU6123457", "tipo_documento": "Master BL", "sentido": "entrada", "numero_contrato": "CN-2026-001", "eori_parte_pt": "PT517890123", "nome_parte_pt": "CALB Portugal, S.A.", "papel_parte_pt": "consignatario", "eori_transitario": "PT501112223", "porto_carga": "CNSHA", "porto_descarga": "PTSIE", "data_emissao": "20/02/2026", "incoterm": "FOB"},
        {"_id": "COSU7700011", "numero_bl": "COSU7700011", "tipo_documento": "Master BL", "sentido": "entrada", "numero_contrato": "CN-2026-002", "eori_parte_pt": "PT500234567", "nome_parte_pt": "Salvador Caetano Auto, S.A.", "papel_parte_pt": "consignatario", "eori_transitario": "PT501112223", "porto_carga": "CNNGB", "porto_descarga": "PTLEI", "data_emissao": "22/02/2026", "incoterm": "CIF"},
        {"_id": "CIMYIWU2026088", "numero_bl": "CIMYIWU2026088", "tipo_documento": "CIM/SMGS", "sentido": "entrada", "numero_contrato": "CN-2026-003", "eori_parte_pt": "PT504998877", "nome_parte_pt": "Varziela Chinarte, Lda.", "papel_parte_pt": "consignatario", "eori_transitario": "PT503334445", "porto_carga": "CNYIU", "porto_descarga": "PTENT", "data_emissao": "28/02/2026", "incoterm": "FCA"},
        {"_id": "MEDU4455667", "numero_bl": "MEDU4455667", "tipo_documento": "Master BL", "sentido": "saida", "numero_contrato": "CN-2026-005", "eori_parte_pt": "PT509998887", "nome_parte_pt": "Douro Wine Export, Lda.", "papel_parte_pt": "expedidor", "eori_transitario": "PT505556667", "porto_carga": "PTLEI", "porto_descarga": "CNSHA", "data_emissao": "01/03/2026", "incoterm": "CIF"},
    ],
    "percursos_terrestres": [
        {"_id": "PER-001", "numero_bl": "COSU6123457", "numero_contentor": "CSNU1234567", "modo": "rodoviario", "origem": "PTSIE", "destino": "ARM-ZILS-01", "eori_transportador": "PT502223334", "data": "15/03/2026", "km": 12},
        {"_id": "PER-002", "numero_bl": "COSU7700011", "numero_contentor": "BMOU1111001", "modo": "rodoviario", "origem": "PTLEI", "destino": "ARM-GAIA-01", "eori_transportador": "PT502223334", "data": "20/03/2026", "km": 22},
        {"_id": "PER-003", "numero_bl": "COSU7700011", "numero_contentor": "BMOU1111002", "modo": "rodoviario", "origem": "PTLEI", "destino": "ARM-GAIA-01", "eori_transportador": "PT502223334", "data": "20/03/2026", "km": 22},
        {"_id": "PER-004", "numero_bl": "CIMYIWU2026088", "numero_contentor": "TCKU9988776", "modo": "ferroviario", "origem": "PTVFS", "destino": "ARM-ENT-01", "eori_transportador": "PT503334445", "data": "16/03/2026", "km": 280},
        {"_id": "PER-005", "numero_bl": "MEDU4455667", "numero_contentor": "MSCU4455661", "modo": "rodoviario", "origem": "ARM-GAIA-02", "destino": "PTLEI", "eori_transportador": "PT505556667", "data": "07/03/2026", "km": 15},
    ],
    "armazens": [
        {"_id": "ARM-ZILS-01", "nome": "Armazém ZILS Sines", "tipo": "entreposto aduaneiro", "no": "PTSIE", "capacidade_teu": 800},
        {"_id": "ARM-GAIA-01", "nome": "Plataforma Logística de Gaia", "tipo": "armazém geral", "no": "PTLEI", "capacidade_teu": 400},
        {"_id": "ARM-ENT-01", "nome": "Plataforma do Entroncamento", "tipo": "terminal ferroviário", "no": "PTENT", "capacidade_teu": 200},
        {"_id": "ARM-GAIA-02", "nome": "Entreposto frigorífico de Leixões", "tipo": "entreposto frigorífico", "no": "PTLEI", "capacidade_teu": 150},
    ],
    "cargas_aereas": [
        {
            "_id": "784-12345678",
            "numero_awb": "784-12345678",
            "numero_bl_integracao": "AWB78412345678",
            "numero_contrato": "CN-2026-004",
            "sentido": "entrada",
            "eori_parte_pt": "PT500246810",
            "nome_parte_pt": "Worten - Equipamentos para o Lar, S.A.",
            "papel_parte_pt": "consignatario",
            "eori_transitario": "PT504445556",
            "aeroporto_origem": "CNPVG",
            "aeroporto_destino": "PTLIS",
            "voo": "TP864",
            "data_chegada": "07/03/2026",
            "peso_bruto_kg": 860,
            "incoterm": "CIP",
            "estado": "entregue",
        }
    ],
}

TEXTOS = {
    "01_protesto_maritimo_sines.txt": """CARTA DE PROTESTO MARÍTIMO

Porto de Sines (PTSIE), 12/03/2026.

O comandante do navio COSCO SHIPPING AZALEA, viagem 026E, apresenta protesto
pelas condições de mau tempo registadas à chegada ao Porto de Sines. O
conhecimento COSU6123457 e o contentor CSNU1234567 ficaram retidos no
fundeadouro, com um atraso de 2 dias face à escala prevista. A carga de
células de bateria não apresenta danos visíveis. O transitário Transinsular
foi informado no próprio dia.

Gravidade: alta
""",
    "02_diario_bordo_leixoes.txt": """DIÁRIO DE BORDO — ESCALA EM LEIXÕES

Porto de Leixões (PTLEI), 18/03/2026.

Navio COSCO SHIPPING PEONY, viagem 019W. Descarga concluída sem anomalias.
Conhecimento COSU7700011. Contentores BMOU1111001 e BMOU1111002 entregues
ao parque do terminal no mesmo dia. Sem espera de cais e sem danos à carga
de packs de bateria.

Gravidade: nenhuma
""",
    "03_telemetria_frio_vinho.txt": """REGISTO DE TELEMETRIA — CADEIA DE FRIO

Entreposto frigorífico de Leixões (PTLEI), 08/03/2026.

Contentor reefer MSCU4455661, conhecimento MEDU4455667, carga de vinho do Douro.
Leituras de temperatura ao longo do dia: 04:00 4.1 C; 08:00 4.0 C; 12:00 9.2 C;
16:00 5.0 C. O pico das 12:00 ultrapassou o limite de 6 C durante a estadia
no cais, antes da saída do navio MSC DOURO. A temperatura foi reposta no
mesmo turno e a carga seguiu para embarque.

Gravidade: media
""",
    "04_oficio_at_textil_entroncamento.txt": """AUTORIDADE TRIBUTÁRIA E ADUANEIRA
Alfândega de Lisboa — Delegação do Entroncamento

Ofício de inspeção física
Terminal Ferroviário do Entroncamento (PTENT), 17/03/2026.

Notifica-se a retenção do contentor TCKU9988776, carta de porte CIMYIWU2026088,
consignatário com EORI PT504998877 (Varziela Chinarte, Lda.). A mercadoria,
calças de algodão, fica sob inspeção física. A retenção prevista é de 3 dias.
O operador ferroviário Medway deve manter o contentor na plataforma.

Gravidade: alta
""",
}


ESQUEMAS_MONGODB = {
    "operadores_logisticos": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "eori", "nif", "nome", "tipo", "oea", "modos"],
            "additionalProperties": False,
            "properties": {
                "_id": {"bsonType": "string"},
                "eori": {"bsonType": "string"},
                "nif": {"bsonType": "string"},
                "nome": {"bsonType": "string"},
                "tipo": {
                    "bsonType": "string",
                    "enum": [
                        "Transitário",
                        "Transportador rodoviário",
                        "Operador ferroviário",
                        "Handling aéreo",
                    ],
                },
                "oea": {"bsonType": "bool"},
                "modos": {
                    "bsonType": "array",
                    "items": {
                        "bsonType": "string",
                        "enum": ["maritimo", "rodoviario", "ferroviario", "aereo"],
                    },
                },
            },
        }
    },
    "portos_terminais": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "unlocode", "nome", "tipo", "autoridade"],
            "additionalProperties": False,
            "properties": {
                "_id": {"bsonType": "string"},
                "unlocode": {"bsonType": "string"},
                "nome": {"bsonType": "string"},
                "tipo": {
                    "bsonType": "string",
                    "enum": ["maritimo", "ferroviario", "aereo"],
                },
                "autoridade": {"bsonType": "string"},
                "codigo_interno": {"bsonType": "bool"},
            },
        }
    },
    "escalas_navios": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "navio", "imo", "viagem", "porto", "sentido", "eta", "etd", "numeros_bl"],
            "additionalProperties": False,
            "properties": {
                "_id": {"bsonType": "string"},
                "navio": {"bsonType": "string"},
                "imo": {"bsonType": "string"},
                "viagem": {"bsonType": "string"},
                "porto": {"bsonType": "string"},
                "sentido": {"bsonType": "string", "enum": ["entrada", "saida"]},
                "eta": {"bsonType": "string"},
                "etd": {"bsonType": "string"},
                "numeros_bl": {
                    "bsonType": "array",
                    "items": {"bsonType": "string"},
                },
            },
        }
    },
    "contentores": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "numero", "tipo_iso", "peso_carga_kg", "porto", "numero_bl", "estado", "escala_id"],
            "additionalProperties": False,
            "properties": {
                "_id": {"bsonType": "string"},
                "numero": {"bsonType": "string"},
                "tipo_iso": {"bsonType": "string", "enum": ["45G1", "22R1"]},
                "peso_carga_kg": {"bsonType": "int"},
                "porto": {"bsonType": "string"},
                "numero_bl": {"bsonType": "string"},
                "estado": {"bsonType": "string", "enum": ["descarregado", "embarcado"]},
                "escala_id": {"bsonType": ["string", "null"]},
            },
        }
    },
    "conhecimentos_embarque": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": [
                "_id",
                "numero_bl",
                "tipo_documento",
                "sentido",
                "numero_contrato",
                "eori_parte_pt",
                "nome_parte_pt",
                "papel_parte_pt",
                "eori_transitario",
                "porto_carga",
                "porto_descarga",
                "data_emissao",
                "incoterm",
            ],
            "additionalProperties": False,
            "properties": {
                "_id": {"bsonType": "string"},
                "numero_bl": {"bsonType": "string"},
                "tipo_documento": {"bsonType": "string", "enum": ["Master BL", "CIM/SMGS"]},
                "sentido": {"bsonType": "string", "enum": ["entrada", "saida"]},
                "numero_contrato": {"bsonType": "string"},
                "eori_parte_pt": {"bsonType": "string"},
                "nome_parte_pt": {"bsonType": "string"},
                "papel_parte_pt": {"bsonType": "string", "enum": ["consignatario", "expedidor"]},
                "eori_transitario": {"bsonType": "string"},
                "porto_carga": {"bsonType": "string"},
                "porto_descarga": {"bsonType": "string"},
                "data_emissao": {"bsonType": "string"},
                "incoterm": {
                    "bsonType": "string",
                    "enum": ["FOB", "CIF", "CFR", "CIP", "EXW", "FCA", "DAP", "DDP"],
                },
            },
        }
    },
    "percursos_terrestres": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": [
                "_id",
                "numero_bl",
                "numero_contentor",
                "modo",
                "origem",
                "destino",
                "eori_transportador",
                "data",
                "km",
            ],
            "additionalProperties": False,
            "properties": {
                "_id": {"bsonType": "string"},
                "numero_bl": {"bsonType": "string"},
                "numero_contentor": {"bsonType": "string"},
                "modo": {"bsonType": "string", "enum": ["rodoviario", "ferroviario"]},
                "origem": {"bsonType": "string"},
                "destino": {"bsonType": "string"},
                "eori_transportador": {"bsonType": "string"},
                "data": {"bsonType": "string"},
                "km": {"bsonType": "int"},
            },
        }
    },
    "armazens": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "nome", "tipo", "no", "capacidade_teu"],
            "additionalProperties": False,
            "properties": {
                "_id": {"bsonType": "string"},
                "nome": {"bsonType": "string"},
                "tipo": {
                    "bsonType": "string",
                    "enum": [
                        "entreposto aduaneiro",
                        "armazém geral",
                        "terminal ferroviário",
                        "entreposto frigorífico",
                    ],
                },
                "no": {"bsonType": "string"},
                "capacidade_teu": {"bsonType": "int"},
            },
        }
    },
    "cargas_aereas": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": [
                "_id",
                "numero_awb",
                "numero_bl_integracao",
                "numero_contrato",
                "sentido",
                "eori_parte_pt",
                "nome_parte_pt",
                "papel_parte_pt",
                "eori_transitario",
                "aeroporto_origem",
                "aeroporto_destino",
                "voo",
                "data_chegada",
                "peso_bruto_kg",
                "incoterm",
                "estado",
            ],
            "additionalProperties": False,
            "properties": {
                "_id": {"bsonType": "string"},
                "numero_awb": {"bsonType": "string"},
                "numero_bl_integracao": {"bsonType": "string"},
                "numero_contrato": {"bsonType": "string"},
                "sentido": {"bsonType": "string", "enum": ["entrada", "saida"]},
                "eori_parte_pt": {"bsonType": "string"},
                "nome_parte_pt": {"bsonType": "string"},
                "papel_parte_pt": {"bsonType": "string", "enum": ["consignatario", "expedidor"]},
                "eori_transitario": {"bsonType": "string"},
                "aeroporto_origem": {"bsonType": "string"},
                "aeroporto_destino": {"bsonType": "string"},
                "voo": {"bsonType": "string"},
                "data_chegada": {"bsonType": "string"},
                "peso_bruto_kg": {"bsonType": "int"},
                "incoterm": {
                    "bsonType": "string",
                    "enum": ["FOB", "CIF", "CFR", "CIP", "EXW", "FCA", "DAP", "DDP"],
                },
                "estado": {
                    "bsonType": "string",
                    "enum": ["descarregado", "embarcado", "entregue"],
                },
            },
        }
    },
}


def _tipo_bson_valido(valor, bson_type) -> bool:
    tipos = bson_type if isinstance(bson_type, list) else [bson_type]
    for tipo in tipos:
        if tipo == "string" and isinstance(valor, str):
            return True
        if tipo == "int" and isinstance(valor, int) and not isinstance(valor, bool):
            return True
        if tipo == "bool" and isinstance(valor, bool):
            return True
        if tipo == "array" and isinstance(valor, list):
            return True
        if tipo == "object" and isinstance(valor, dict):
            return True
        if tipo == "null" and valor is None:
            return True
    return False


def validar_documentos_mongodb(pasta: Path, esquema_path: Path) -> int:
    esquemas = json.loads(esquema_path.read_text(encoding="utf-8"))
    ficheiros = {p.stem: p for p in sorted(pasta.glob("*.json"))}
    if set(esquemas) != set(ficheiros):
        raise SystemExit(f"Coleções no esquema {sorted(esquemas)} != ficheiros {sorted(ficheiros)}")
    erros: list[str] = []
    total_docs = 0
    for nome, wrapper in esquemas.items():
        schema = wrapper.get("$jsonSchema", wrapper)
        docs = json.loads(ficheiros[nome].read_text(encoding="utf-8"))
        if not isinstance(docs, list):
            erros.append(f"{nome}: raiz não é array")
            continue
        ids_vistos: set[str] = set()
        props = schema["properties"]
        obrigatorios = set(schema.get("required", []))
        sem_extras = schema.get("additionalProperties") is False
        for idx, doc in enumerate(docs):
            total_docs += 1
            if not isinstance(doc, dict):
                erros.append(f"{nome}[{idx}]: documento não é objeto")
                continue
            doc_id = doc.get("_id", f"#{idx}")
            if doc_id in ids_vistos:
                erros.append(f"{nome}[{doc_id}]: _id duplicado")
            ids_vistos.add(doc_id)
            em_falta = obrigatorios - set(doc)
            if em_falta:
                erros.append(f"{nome}[{doc_id}]: campos obrigatórios em falta {sorted(em_falta)}")
            if sem_extras:
                extras = set(doc) - set(props)
                if extras:
                    erros.append(f"{nome}[{doc_id}]: campos não declarados {sorted(extras)}")
            for campo, valor in doc.items():
                regra = props.get(campo)
                if not regra:
                    continue
                if not _tipo_bson_valido(valor, regra["bsonType"]):
                    erros.append(
                        f"{nome}[{doc_id}].{campo}: valor {valor!r} não cumpre bsonType {regra['bsonType']!r}"
                    )
                    continue
                if "enum" in regra and valor not in regra["enum"]:
                    erros.append(
                        f"{nome}[{doc_id}].{campo}: valor {valor!r} fora do enum {regra['enum']!r}"
                    )
                if regra["bsonType"] == "array" and "items" in regra:
                    item_regra = regra["items"]
                    for j, elem in enumerate(valor):
                        if not _tipo_bson_valido(elem, item_regra["bsonType"]):
                            erros.append(
                                f"{nome}[{doc_id}].{campo}[{j}]: elemento {elem!r} não cumpre bsonType {item_regra['bsonType']!r}"
                            )
                        elif "enum" in item_regra and elem not in item_regra["enum"]:
                            erros.append(
                                f"{nome}[{doc_id}].{campo}[{j}]: elemento {elem!r} fora do enum {item_regra['enum']!r}"
                            )
    if erros:
        raise SystemExit("Falhas na validação $jsonSchema:\n  - " + "\n  - ".join(erros))
    return total_docs


def construir_afonso() -> int:
    pasta = AFONSO / "data" / "mongodb"
    pasta.mkdir(parents=True, exist_ok=True)
    if len(COLECOES) != 8:
        raise SystemExit("Afonso deve ter 8 coleções")
    for nome, docs in COLECOES.items():
        (pasta / f"{nome}.json").write_text(
            json.dumps(docs, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    modelo = AFONSO / "models"
    modelo.mkdir(parents=True, exist_ok=True)
    esquema_path = modelo / "mongodb_json_schemas.json"
    esquema_path.write_text(
        json.dumps(ESQUEMAS_MONGODB, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    total_validos = validar_documentos_mongodb(pasta, esquema_path)

    textos = AFONSO / "data" / "nao_estruturado"
    textos.mkdir(parents=True, exist_ok=True)
    for nome, corpo in TEXTOS.items():
        (textos / nome).write_text(corpo, encoding="utf-8")
    extracoes = extrair_pasta(textos)
    if len(extracoes) != 4:
        raise SystemExit(f"Esperava 4 extrações, obtive {len(extracoes)}")
    por_bl = {item["numero_bl"]: item for item in extracoes}
    esperado = {
        "COSU6123457": "alta",
        "COSU7700011": "nenhuma",
        "MEDU4455667": "media",
        "CIMYIWU2026088": "alta",
    }
    if set(por_bl) != set(esperado):
        raise SystemExit(f"BLs extraídos inesperados: {sorted(por_bl)}")
    for bl, gravidade in esperado.items():
        if por_bl[bl]["gravidade"] != gravidade:
            raise SystemExit(f"Gravidade errada em {bl}")
    (AFONSO / "data" / "extracoes_logistica.json").write_text(
        json.dumps(extracoes, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return total_validos


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--validar-mongodb":
        total = validar_documentos_mongodb(
            AFONSO / "data" / "mongodb",
            AFONSO / "models" / "mongodb_json_schemas.json",
        )
        print(f"Validação $jsonSchema: {total} documentos em 8 coleções válidos (0 falhas).")
        return
    construir_david()
    total_validos = construir_afonso()
    print("Fontes geradas.")
    print("  David:  8 tabelas SQLite + 4 XML")
    print(f"  Afonso: 8 coleções JSON ({total_validos} documentos validados por $jsonSchema, 0 falhas) + 4 textos")


if __name__ == "__main__":
    main()
