#!/usr/bin/env python3
"""Extrai campos estáveis de texto livre da logística portuguesa.

Não usa um serviço externo. Procura o documento de transporte, os contentores,
a data, o local e a gravidade com expressões regulares. O mesmo procedimento
corre em qualquer máquina com Python 3 e produz o mesmo resultado.
"""

from __future__ import annotations

import re
from pathlib import Path

BL = re.compile(r"\b(COSU\d{7}|MEDU\d{7}|CIM[A-Z0-9]+)\b")
CONTENTOR = re.compile(r"\b([A-Z]{4}\d{7})\b")
DATA = re.compile(r"\b(\d{2}/\d{2}/\d{4})\b")
LOCAL = re.compile(r"\b(PT[A-Z]{3})\b")
GRAVIDADE = re.compile(r"Gravidade:\s*(alta|media|média|nenhuma)", re.IGNORECASE)


def extrair_texto(nome: str, texto: str) -> dict:
    bls = BL.findall(texto)
    if len(set(bls)) != 1:
        raise ValueError(f"{nome}: esperava um documento de transporte, encontrei {bls}")
    gravidade = GRAVIDADE.search(texto)
    if not gravidade:
        raise ValueError(f"{nome}: sem gravidade")
    datas = DATA.findall(texto)
    locais = LOCAL.findall(texto)
    nivel = gravidade.group(1).lower().replace("média", "media")
    contentores = sorted({c for c in CONTENTOR.findall(texto) if c not in set(bls)})
    return {
        "documento": nome,
        "numero_bl": bls[0],
        "contentores": contentores,
        "data": datas[0] if datas else None,
        "local": locais[0] if locais else None,
        "gravidade": nivel,
        "incidente": nivel in {"alta", "media"},
    }


def extrair_pasta(pasta: Path) -> list[dict]:
    saida = []
    for caminho in sorted(pasta.glob("*.txt")):
        saida.append(extrair_texto(caminho.name, caminho.read_text(encoding="utf-8")))
    return saida
