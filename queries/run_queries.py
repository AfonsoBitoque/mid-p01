#!/usr/bin/env python3
"""Executa as 12 consultas do P1 e confere os resultados.

Q01 e Q02 pertencem ao Afonso (logística em Portugal).
Q03 e Q04 pertencem ao David (comércio na China).
Q05 a Q12 cruzam os dois subtópicos.

A parte relacional corre em SQLite. As coleções JSON e os XML são lidos
diretamente: a instalação de MongoDB ou de BaseX é opcional. O texto livre
é relido e extraído em cada execução.
"""

from __future__ import annotations

import json
import sqlite3
import sys
import xml.etree.ElementTree as ET
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from extract_unstructured import extrair_pasta  # noqa: E402

DAVID_DB = ROOT / "David_Rodrigues_Comercio_China" / "data" / "comercio_china.sqlite"
DAVID_XML = ROOT / "David_Rodrigues_Comercio_China" / "data" / "xml"
AFONSO_JSON = ROOT / "Afonso_Bitoque_Logistica_Portugal" / "data" / "mongodb"
AFONSO_TXT = ROOT / "Afonso_Bitoque_Logistica_Portugal" / "data" / "nao_estruturado"
ESPERADO = Path(__file__).resolve().parent / "expected_results.json"


def dinheiro(valor: Decimal) -> str:
    return format(valor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f")


def data_pt(texto: str) -> date:
    dia, mes, ano = texto.split("/")
    return date(int(ano), int(mes), int(dia))


def carregar() -> dict:
    if not DAVID_DB.exists():
        raise SystemExit("Base do David em falta. Corre primeiro: python3 src/build_p1.py")
    conn = sqlite3.connect(DAVID_DB)
    conn.row_factory = sqlite3.Row
    colecoes = {}
    for caminho in sorted(AFONSO_JSON.glob("*.json")):
        colecoes[caminho.stem] = json.loads(caminho.read_text(encoding="utf-8"))
    extracoes = extrair_pasta(AFONSO_TXT)
    xml = {caminho.name: ET.parse(caminho).getroot() for caminho in sorted(DAVID_XML.glob("*.xml"))}
    return {"sql": conn, "json": colecoes, "xml": xml, "extracoes": extracoes}


def inteiro(valor) -> int:
    numero = round(float(valor), 2)
    if abs(numero - round(numero)) > 0.001:
        raise ValueError(valor)
    return int(round(numero))


def consulta(identificador, dificuldade, responsavel, titulo, justificacao, fontes, texto, linhas):
    return {
        "id": identificador,
        "dificuldade": dificuldade,
        "responsavel": responsavel,
        "titulo": titulo,
        "justificacao": justificacao,
        "fontes": fontes,
        "consulta": texto,
        "linhas": linhas,
    }


def q01(ctx):
    linhas = [
        {
            "numero": doc["numero"],
            "porto": doc["porto"],
            "peso_carga_kg": doc["peso_carga_kg"],
            "numero_bl": doc["numero_bl"],
            "estado": doc["estado"],
        }
        for doc in ctx["json"]["contentores"]
        if doc["porto"] == "PTSIE" and doc["estado"] == "descarregado"
    ]
    return consulta(
        "Q01", "Simples", "Afonso Bitoque",
        "Contentores descarregados no Porto de Sines",
        "Filtro sobre uma coleção, sem junção nem agregação.",
        ["A1 JSON contentores"],
        'db.contentores.find({ porto: "PTSIE", estado: "descarregado" },'
        ' { numero: 1, peso_carga_kg: 1, numero_bl: 1, estado: 1 })',
        linhas,
    )


def q02(ctx):
    nomes = {op["eori"]: op["nome"] for op in ctx["json"]["operadores_logisticos"]}
    documentos = []
    for bl in ctx["json"]["conhecimentos_embarque"]:
        documentos.append((bl["numero_bl"], bl["eori_transitario"]))
    for awb in ctx["json"]["cargas_aereas"]:
        documentos.append((awb["numero_bl_integracao"], awb["eori_transitario"]))
    km_por_bl: dict[str, int] = {}
    for percurso in ctx["json"]["percursos_terrestres"]:
        km_por_bl[percurso["numero_bl"]] = km_por_bl.get(percurso["numero_bl"], 0) + percurso["km"]
    incidente = {item["numero_bl"]: item["incidente"] for item in ctx["extracoes"]}
    grupos: dict[str, dict] = {}
    for bl, eori in documentos:
        grupo = grupos.setdefault(eori, {"documentos": 0, "km": 0, "alertas": 0})
        grupo["documentos"] += 1
        grupo["km"] += km_por_bl.get(bl, 0)
        grupo["alertas"] += 1 if incidente.get(bl) else 0
    linhas = [
        {
            "transitario": nomes[eori],
            "eori": eori,
            "documentos": dados["documentos"],
            "km": dados["km"],
            "alertas": dados["alertas"],
        }
        for eori, dados in grupos.items()
    ]
    linhas.sort(key=lambda linha: linha["transitario"])
    return consulta(
        "Q02", "Intermédia", "Afonso Bitoque",
        "Documentos, quilómetros e alertas por transitário",
        "Junta conhecimentos, carga aérea e percursos, e cruza o resultado com os alertas extraídos do texto livre.",
        ["A1 JSON conhecimentos, cargas aéreas, percursos, operadores", "A2 texto livre"],
        "Agrupar conhecimentos_embarque e cargas_aereas por eori_transitario;\n"
        "somar percursos_terrestres.km do mesmo numero_bl;\n"
        "contar extracoes em que incidente = true.",
        linhas,
    )


def q03(ctx):
    sql = """
        SELECT numero_contrato, nome_parte_pt, incoterm, moeda, valor_total
        FROM cn_contratos
        WHERE sentido = 'EXPORT_PT' AND moeda = 'USD' AND valor_total > 100000
        ORDER BY valor_total DESC
    """
    linhas = [
        {
            "numero_contrato": row["numero_contrato"],
            "comprador_pt": row["nome_parte_pt"],
            "incoterm": row["incoterm"],
            "moeda": row["moeda"],
            "valor_total": inteiro(row["valor_total"]),
        }
        for row in ctx["sql"].execute(sql)
    ]
    return consulta(
        "Q03", "Simples", "David Rodrigues",
        "Contratos de exportação para Portugal acima de 100 000 USD",
        "Filtro e ordenação sobre uma tabela, sem junção.",
        ["D1 SQL cn_contratos"],
        " ".join(sql.split()),
        linhas,
    )


def q04(ctx):
    sql = """
        SELECT e.nome_en AS empresa, e.uscc,
               COUNT(f.numero_fatura) AS n_faturas,
               SUM(l.montante_eur) AS total_eur
        FROM cn_empresas e
        JOIN cn_contratos c ON c.uscc_parte_cn = e.uscc
        JOIN cn_faturas f ON f.numero_contrato = c.numero_contrato
        JOIN cn_liquidacoes_cambiais l ON l.numero_fatura = f.numero_fatura
        GROUP BY e.uscc, e.nome_en
        ORDER BY e.nome_en
    """
    fatura_uscc = {
        row["numero_fatura"]: row["uscc"]
        for row in ctx["sql"].execute(
            """
            SELECT f.numero_fatura, c.uscc_parte_cn AS uscc
            FROM cn_faturas f
            JOIN cn_contratos c ON c.numero_contrato = f.numero_contrato
            """
        )
    }
    certs_por_uscc: dict[str, int] = {}
    for cert in ctx["xml"]["02_certificados_origem.xml"].findall("certificado"):
        if cert.get("estado") != "valido":
            continue
        uscc = fatura_uscc[cert.findtext("numeroFatura")]
        certs_por_uscc[uscc] = certs_por_uscc.get(uscc, 0) + 1
    linhas = []
    for row in ctx["sql"].execute(sql):
        linhas.append({
            "empresa": row["empresa"],
            "n_faturas": row["n_faturas"],
            "total_eur": inteiro(row["total_eur"]),
            "certificados_validos": certs_por_uscc.get(row["uscc"], 0),
        })
    return consulta(
        "Q04", "Intermédia", "David Rodrigues",
        "Valor em euros e certificados de origem por empresa chinesa",
        "Agrega quatro tabelas e junta o resultado aos certificados de origem em XML. A conversão cambial já está na liquidação SAFE.",
        ["D1 SQL empresas, contratos, faturas, liquidações", "D2 XML certificados de origem"],
        " ".join(sql.split()) + "\n"
        "// certificadosOrigem/certificado[@estado='valido'] agrupado pela empresa da fatura",
        linhas,
    )


def q05(ctx):
    declaracoes = {
        row["numero_bl"]: row
        for row in ctx["sql"].execute("SELECT numero_bl, sentido, porto_unlocode FROM cn_declaracoes")
    }
    linhas = []
    for conhecimento in ctx["json"]["conhecimentos_embarque"]:
        declaracao = declaracoes[conhecimento["numero_bl"]]
        porto_pt = conhecimento["porto_descarga"] if conhecimento["sentido"] == "entrada" else conhecimento["porto_carga"]
        linhas.append({
            "numero_bl": conhecimento["numero_bl"],
            "numero_contrato": conhecimento["numero_contrato"],
            "sentido_cn": declaracao["sentido"],
            "porto_cn": declaracao["porto_unlocode"],
            "porto_pt": porto_pt,
        })
    linhas.sort(key=lambda linha: linha["numero_bl"])
    return consulta(
        "Q05", "Simples", "Afonso Bitoque e David Rodrigues",
        "Correspondência direta entre a declaração chinesa e o conhecimento português",
        "Uma chave igual nos dois lados, sem agregação e sem conversão. A guia aérea fica de fora: o identificador público tem hífen e vive noutra coleção.",
        ["D1 SQL cn_declaracoes", "A1 JSON conhecimentos_embarque"],
        "SELECT d.numero_bl, d.porto_unlocode FROM cn_declaracoes d\n"
        "JOIN conhecimentos_embarque k ON k.numero_bl = d.numero_bl",
        linhas,
    )


def q06(ctx):
    empresas = {row["numero_contrato"]: row["nome_en"] for row in ctx["sql"].execute(
        """
        SELECT c.numero_contrato, e.nome_en
        FROM cn_contratos c
        JOIN cn_empresas e ON e.uscc = c.uscc_parte_cn
        WHERE c.sentido = 'EXPORT_PT'
        """
    )}
    conhecimentos = {doc["numero_contrato"]: doc for doc in ctx["json"]["conhecimentos_embarque"]}
    linhas = []
    for contrato, empresa in sorted(empresas.items()):
        conhecimento = conhecimentos.get(contrato)
        if not conhecimento:
            continue
        linhas.append({
            "numero_contrato": contrato,
            "empresa_cn": empresa,
            "numero_bl": conhecimento["numero_bl"],
            "porto_descarga_pt": conhecimento["porto_descarga"],
        })
    return consulta(
        "Q06", "Simples", "Afonso Bitoque e David Rodrigues",
        "Porto de descarga em Portugal dos contratos de exportação chineses",
        "Junção por número de contrato. O contrato aéreo não tem conhecimento marítimo, por isso não entra.",
        ["D1 SQL cn_contratos, cn_empresas", "A1 JSON conhecimentos_embarque"],
        "Contratos EXPORT_PT ligados a conhecimentos_embarque pelo numero_contrato.",
        linhas,
    )


def pesos_logisticos(ctx) -> dict[str, int]:
    pesos: dict[str, int] = {}
    for contentor in ctx["json"]["contentores"]:
        pesos[contentor["numero_bl"]] = pesos.get(contentor["numero_bl"], 0) + contentor["peso_carga_kg"]
    for awb in ctx["json"]["cargas_aereas"]:
        pesos[awb["numero_bl_integracao"]] = awb["peso_bruto_kg"]
    return pesos


def expedicoes(ctx) -> list[dict]:
    """Uma linha por contrato, com o lado comercial e o lado logístico já alinhados."""
    pesos = pesos_logisticos(ctx)
    incidente = {item["numero_bl"]: item["incidente"] for item in ctx["extracoes"]}
    modo_conhecimento = {
        doc["numero_contrato"]: ("maritimo" if doc["tipo_documento"] == "Master BL" else "ferroviario", doc["numero_bl"])
        for doc in ctx["json"]["conhecimentos_embarque"]
    }
    for awb in ctx["json"]["cargas_aereas"]:
        modo_conhecimento[awb["numero_contrato"]] = ("aereo", awb["numero_bl_integracao"])
    linhas = []
    sql = """
        SELECT c.numero_contrato, e.nome_en, c.sentido, f.numero_bl,
               l.montante_eur, lin.peso_total_jin
        FROM cn_contratos c
        JOIN cn_empresas e ON e.uscc = c.uscc_parte_cn
        JOIN cn_faturas f ON f.numero_contrato = c.numero_contrato
        JOIN cn_fatura_linhas lin ON lin.numero_fatura = f.numero_fatura
        JOIN cn_liquidacoes_cambiais l ON l.numero_fatura = f.numero_fatura
        ORDER BY c.numero_contrato
    """
    for row in ctx["sql"].execute(sql):
        modo, bl = modo_conhecimento[row["numero_contrato"]]
        if bl != row["numero_bl"]:
            raise SystemExit(f"BL divergente no contrato {row['numero_contrato']}")
        kg_comercial = round(float(row["peso_total_jin"]) * 0.5)
        kg_logistica = pesos[bl]
        linhas.append({
            "numero_contrato": row["numero_contrato"],
            "empresa_cn": row["nome_en"],
            "sentido": row["sentido"],
            "numero_bl": bl,
            "modo": modo,
            "montante_eur": inteiro(row["montante_eur"]),
            "kg_comercial": int(kg_comercial),
            "kg_logistica": kg_logistica,
            "incidente": bool(incidente.get(bl, False)),
        })
    return linhas


def q07(ctx):
    linhas = []
    for item in expedicoes(ctx):
        ratio = Decimal(item["montante_eur"]) / Decimal(item["kg_logistica"])
        linhas.append({
            "numero_contrato": item["numero_contrato"],
            "empresa_cn": item["empresa_cn"],
            "montante_eur": item["montante_eur"],
            "kg_logistica": item["kg_logistica"],
            "eur_por_kg": dinheiro(ratio),
        })
    return consulta(
        "Q07", "Intermédia", "Afonso Bitoque e David Rodrigues",
        "Valor comercial por quilograma logístico",
        "Junta o euro já liquidado ao peso registado na chegada. Ainda não converte o jin chinês: essa conversão fica para a Q09.",
        ["D1 SQL faturas e liquidações", "A1 JSON contentores e cargas aéreas"],
        "montante_eur / peso logístico (soma dos contentores, ou peso bruto da guia aérea).",
        linhas,
    )


def q08(ctx):
    hs_por_bl = {
        row["numero_bl"]: row["hs_6"]
        for row in ctx["sql"].execute(
            """
            SELECT f.numero_bl, p.hs_6
            FROM cn_faturas f
            JOIN cn_fatura_linhas lin ON lin.numero_fatura = f.numero_fatura
            JOIN cn_produtos prod ON prod.sku = lin.sku
            JOIN cn_pauta_hs p ON p.hs_10 = prod.hs_10
            """
        )
    }
    grupos: dict[tuple[str, str], int] = {}
    for contentor in ctx["json"]["contentores"]:
        chave = (contentor["porto"], hs_por_bl[contentor["numero_bl"]])
        grupos[chave] = grupos.get(chave, 0) + 1
    linhas = [
        {"porto_pt": porto, "hs_6": hs, "contentores": total}
        for (porto, hs), total in sorted(grupos.items())
    ]
    return consulta(
        "Q08", "Intermédia", "Afonso Bitoque e David Rodrigues",
        "Contentores por porto português e posição HS a 6 dígitos",
        "Relaciona o contentor com a pauta chinesa através do conhecimento e da linha de fatura. A carga aérea não tem contentor ISO.",
        ["A1 JSON contentores", "D1 SQL faturas, linhas, produtos, pauta"],
        "Agrupar contentores por porto e pelos primeiros 6 dígitos do HS da fatura associada ao BL.",
        linhas,
    )


def q09(ctx):
    linhas = []
    for item in expedicoes(ctx):
        linhas.append({
            "numero_contrato": item["numero_contrato"],
            "empresa_cn": item["empresa_cn"],
            "kg_comercial": item["kg_comercial"],
            "kg_logistica": item["kg_logistica"],
            "diferenca_kg": item["kg_logistica"] - item["kg_comercial"],
            "montante_eur": item["montante_eur"],
            "incidente": "sim" if item["incidente"] else "nao",
        })
    return consulta(
        "Q09", "Complexa", "Afonso Bitoque e David Rodrigues",
        "Peso comercial em jin convertido para kg, contra o peso logístico, com incidentes",
        "Converte 1 jin = 0,5 kg, compara com o peso operacional e marca os documentos citados nos textos com gravidade alta ou média. A diferença de 660 kg no aéreo é peso bruto contra peso líquido.",
        ["D1 SQL linhas de fatura e liquidações", "A1 JSON contentores e cargas aéreas", "A2 texto livre"],
        "kg_comercial = peso_total_jin * 0.5; diferenca = kg_logistica - kg_comercial.",
        linhas,
    )


def q10(ctx):
    declaracoes = {
        row["numero_bl"]: row
        for row in ctx["sql"].execute("SELECT numero_bl, data_declaracao, sentido FROM cn_declaracoes")
    }
    escalas_por_bl = {}
    for escala in ctx["json"]["escalas_navios"]:
        for bl in escala["numeros_bl"]:
            escalas_por_bl[bl] = escala
    percurso_por_bl = {}
    for percurso in ctx["json"]["percursos_terrestres"]:
        if percurso["modo"] == "ferroviario":
            percurso_por_bl[percurso["numero_bl"]] = percurso
    incidente = {item["numero_bl"]: item["incidente"] for item in ctx["extracoes"]}
    marcos = []
    for conhecimento in ctx["json"]["conhecimentos_embarque"]:
        bl = conhecimento["numero_bl"]
        if conhecimento["tipo_documento"] == "CIM/SMGS":
            data = data_pt(percurso_por_bl[bl]["data"])
            marco = "chegada_ferroviaria"
        elif conhecimento["sentido"] == "saida":
            data = data_pt(escalas_por_bl[bl]["etd"])
            marco = "etd_escala"
        else:
            data = data_pt(escalas_por_bl[bl]["eta"])
            marco = "eta_escala"
        marcos.append((bl, data, marco))
    for awb in ctx["json"]["cargas_aereas"]:
        marcos.append((awb["numero_bl_integracao"], data_pt(awb["data_chegada"]), "chegada_aerea"))
    linhas = []
    for bl, data_logistica, marco in marcos:
        declaracao = declaracoes[bl]
        data_cn = date.fromisoformat(declaracao["data_declaracao"])
        linhas.append({
            "numero_bl": bl,
            "sentido_cn": declaracao["sentido"],
            "data_cn": declaracao["data_declaracao"],
            "marco_pt": marco,
            "data_pt": data_logistica.isoformat(),
            "dias": abs((data_logistica - data_cn).days),
            "incidente": "sim" if incidente.get(bl) else "nao",
        })
    linhas.sort(key=lambda linha: linha["numero_bl"])
    return consulta(
        "Q10", "Complexa", "Afonso Bitoque e David Rodrigues",
        "Tempo entre a declaração chinesa e o marco logístico português",
        "Lê a data chinesa em AAAA-MM-DD e a data portuguesa em DD/MM/AAAA. No aéreo alinha AWB78412345678 com 784-12345678. Na importação de vinho o marco português é a saída do navio, anterior à declaração chinesa.",
        ["D1 SQL cn_declaracoes", "A1 JSON escalas, percursos e cargas aéreas", "A2 texto livre"],
        "dias = |data_logistica_pt - data_declaracao_cn|, depois de normalizar os dois formatos.",
        linhas,
    )


def q11(ctx):
    declaracao_por_fatura = {
        row["numero_fatura"]: row
        for row in ctx["sql"].execute(
            "SELECT d.numero_fatura, d.numero_bl, d.estado FROM cn_declaracoes d"
        )
    }
    percursos: dict[str, list] = {}
    for percurso in ctx["json"]["percursos_terrestres"]:
        percursos.setdefault(percurso["numero_bl"], []).append(percurso)
    armazens = {arm["_id"]: arm["nome"] for arm in ctx["json"]["armazens"]}
    aereos = {awb["numero_bl_integracao"]: awb for awb in ctx["json"]["cargas_aereas"]}
    linhas = []
    for cert in ctx["xml"]["02_certificados_origem.xml"].findall("certificado"):
        if cert.get("estado") != "valido":
            continue
        fatura = cert.findtext("numeroFatura")
        declaracao = declaracao_por_fatura[fatura]
        bl = declaracao["numero_bl"]
        if bl in aereos:
            local = "Entregue ao consignatário"
        else:
            ultimo = max(percursos[bl], key=lambda item: data_pt(item["data"]))
            destino = ultimo["destino"]
            local = armazens.get(destino, destino)
        linhas.append({
            "certificado": cert.get("numero"),
            "numero_fatura": fatura,
            "numero_bl": bl,
            "estado_declaracao": declaracao["estado"],
            "localizacao_pt": local,
        })
    linhas.sort(key=lambda linha: linha["certificado"])
    return consulta(
        "Q11", "Complexa", "Afonso Bitoque e David Rodrigues",
        "Certificado de origem válido, estado aduaneiro e localização em Portugal",
        "Percorre o XML, a declaração e o último percurso (ou o estado da guia aérea). O vinho fica de fora porque o certificado ainda está por confirmar.",
        ["D2 XML certificados", "D1 SQL cn_declaracoes", "A1 JSON percursos, armazéns e cargas aéreas"],
        "certificado[@estado='valido'] -> fatura -> BL -> último destino logístico.",
        linhas,
    )


def contratos_com_certificado(ctx) -> set[str]:
    fatura_contrato = {
        row["numero_fatura"]: row["numero_contrato"]
        for row in ctx["sql"].execute("SELECT numero_fatura, numero_contrato FROM cn_faturas")
    }
    validos = set()
    for cert in ctx["xml"]["02_certificados_origem.xml"].findall("certificado"):
        if cert.get("estado") == "valido":
            validos.add(fatura_contrato[cert.findtext("numeroFatura")])
    return validos


def q12(ctx):
    validos = contratos_com_certificado(ctx)
    grupos: dict[str, dict] = {}
    for item in expedicoes(ctx):
        if item["numero_contrato"] not in validos:
            continue
        grupo = grupos.setdefault(item["modo"], {"n": 0, "eur": 0, "kg": 0, "incidentes": 0})
        grupo["n"] += 1
        grupo["eur"] += item["montante_eur"]
        grupo["kg"] += item["kg_logistica"]
        grupo["incidentes"] += 1 if item["incidente"] else 0
    linhas = [
        {
            "modo": modo,
            "expedicoes": dados["n"],
            "total_eur": dados["eur"],
            "total_kg": dados["kg"],
            "incidentes": dados["incidentes"],
        }
        for modo, dados in sorted(grupos.items())
    ]
    return consulta(
        "Q12", "Complexa", "Afonso Bitoque e David Rodrigues",
        "Valor, peso e incidentes por modo, só com certificado de origem válido",
        "Cruza as quatro fontes. O certificado válido vem do XML, o valor da liquidação SQL, o modo e o peso do JSON, e o incidente do texto livre. O vinho sai da conta porque o certificado ainda está por confirmar.",
        ["D2 XML certificados", "D1 SQL liquidações", "A1 JSON conhecimentos, contentores e cargas aéreas", "A2 texto livre"],
        "Filtrar expedições com certificado[@estado='valido'] e agrupar por modo.",
        linhas,
    )


FUNCOES = [q01, q02, q03, q04, q05, q06, q07, q08, q09, q10, q11, q12]

RESPONSAVEL = {
    "afonso": {"Q01", "Q02"},
    "david": {"Q03", "Q04"},
    "grupo": {"Q05", "Q06", "Q07", "Q08", "Q09", "Q10", "Q11", "Q12"},
    "todos": {f"Q{n:02d}" for n in range(1, 13)},
}


def verificar(resultados: list[dict]) -> None:
    por_id = {item["id"]: item["linhas"] for item in resultados}
    dificuldades = [item["dificuldade"] for item in resultados]
    if dificuldades.count("Simples") != 4 or dificuldades.count("Intermédia") != 4 or dificuldades.count("Complexa") != 4:
        raise SystemExit(f"Distribuição de dificuldade errada: {dificuldades}")
    if [linha["numero"] for linha in por_id["Q01"]] != ["CSNU1234567"]:
        raise SystemExit(f"Q01 inesperada: {por_id['Q01']}")
    if [(l["eori"], l["documentos"], l["km"], l["alertas"]) for l in por_id["Q02"]] != [
        ("PT503334445", 1, 280, 1),
        ("PT504445556", 1, 0, 0),
        ("PT505556667", 1, 15, 1),
        ("PT501112223", 2, 56, 1),
    ]:
        raise SystemExit(f"Q02 inesperada: {por_id['Q02']}")
    if [l["numero_contrato"] for l in por_id["Q03"]] != ["CN-2026-002", "CN-2026-001", "CN-2026-004"]:
        raise SystemExit(f"Q03 inesperada: {por_id['Q03']}")
    if [l["total_eur"] for l in por_id["Q04"]] != [312800, 171120, 141050, 48000, 122880]:
        raise SystemExit(f"Q04 inesperada: {por_id['Q04']}")
    if [l["certificados_validos"] for l in por_id["Q04"]] != [1, 1, 1, 0, 2]:
        raise SystemExit(f"Q04 certificados: {por_id['Q04']}")
    if len(por_id["Q05"]) != 4 or any(l["numero_bl"].startswith("AWB") for l in por_id["Q05"]):
        raise SystemExit(f"Q05 inesperada: {por_id['Q05']}")
    if [l["numero_contrato"] for l in por_id["Q06"]] != ["CN-2026-001", "CN-2026-002", "CN-2026-003"]:
        raise SystemExit(f"Q06 inesperada: {por_id['Q06']}")
    if [l["eur_por_kg"] for l in por_id["Q07"]] != ["95.07", "19.55", "11.17", "164.01", "6.67"]:
        raise SystemExit(f"Q07 inesperada: {por_id['Q07']}")
    if por_id["Q08"] != [
        {"porto_pt": "PTENT", "hs_6": "620342", "contentores": 1},
        {"porto_pt": "PTLEI", "hs_6": "220421", "contentores": 1},
        {"porto_pt": "PTLEI", "hs_6": "850760", "contentores": 2},
        {"porto_pt": "PTSIE", "hs_6": "850760", "contentores": 1},
    ]:
        raise SystemExit(f"Q08 inesperada: {por_id['Q08']}")
    if [l["diferenca_kg"] for l in por_id["Q09"]] != [0, 0, 0, 660, 0]:
        raise SystemExit(f"Q09 inesperada: {por_id['Q09']}")
    if [l["dias"] for l in por_id["Q10"]] != [3, 19, 22, 24, 24]:
        raise SystemExit(f"Q10 inesperada: {por_id['Q10']}")
    if [l["certificado"] for l in por_id["Q11"]] != [
        "CO-2026-001", "CO-2026-002", "CO-2026-003", "CO-2026-003B", "CO-2026-004"
    ]:
        raise SystemExit(f"Q11 inesperada: {por_id['Q11']}")
    if por_id["Q12"] != [
        {"modo": "aereo", "expedicoes": 1, "total_eur": 141050, "total_kg": 860, "incidentes": 0},
        {"modo": "ferroviario", "expedicoes": 1, "total_eur": 122880, "total_kg": 11000, "incidentes": 1},
        {"modo": "maritimo", "expedicoes": 2, "total_eur": 483920, "total_kg": 17800, "incidentes": 1},
    ]:
        raise SystemExit(f"Q12 inesperada: {por_id['Q12']}")


def imprimir(item: dict) -> None:
    print(f"\n{item['id']}  {item['dificuldade']}  —  {item['titulo']}")
    print(f"Responsável: {item['responsavel']}")
    print(f"Fontes: {', '.join(item['fontes'])}")
    print(item["consulta"])
    if not item["linhas"]:
        print("(sem linhas)")
        return
    colunas = list(item["linhas"][0].keys())
    larguras = {
        coluna: max(len(coluna), *(len(str(linha[coluna])) for linha in item["linhas"]))
        for coluna in colunas
    }
    cabecalho = "  ".join(coluna.ljust(larguras[coluna]) for coluna in colunas)
    print(cabecalho)
    print("  ".join("-" * larguras[coluna] for coluna in colunas))
    for linha in item["linhas"]:
        print("  ".join(str(linha[coluna]).ljust(larguras[coluna]) for coluna in colunas))
    print(f"{len(item['linhas'])} linha(s)")


def main() -> None:
    pedido = sys.argv[1] if len(sys.argv) > 1 else "todos"
    if pedido not in RESPONSAVEL:
        raise SystemExit("Uso: python3 queries/run_queries.py [afonso|david|grupo|todos]")
    ctx = carregar()
    todos = [funcao(ctx) for funcao in FUNCOES]
    verificar(todos)
    escolhidos = [item for item in todos if item["id"] in RESPONSAVEL[pedido]]
    for item in escolhidos:
        imprimir(item)
    gravado = [
        {chave: item[chave] for chave in ("id", "dificuldade", "responsavel", "titulo", "linhas")}
        for item in todos
    ]
    if pedido == "todos":
        ESPERADO.write_text(json.dumps(gravado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        guardado = json.loads(ESPERADO.read_text(encoding="utf-8"))
        if guardado != gravado:
            raise SystemExit("O ficheiro de resultados não coincide com a execução")
    ctx["sql"].close()
    print(f"\n{len(escolhidos)} consulta(s) conferida(s).")


if __name__ == "__main__":
    main()
