# P1 — Comércio na China e Logística em Portugal

Modelação e Integração de Dados (14741095), Mestrado em Engenharia Informática, Universidade do Algarve, 2026/2027.  
Afonso Bitoque (79925) e David Rodrigues (79994).

Este repositório (`main`) contém a versão final do projeto P1 e o código, dados, modelos e consultas necessários para a reproduzir e validar, diretamente na raiz.

---

## Resumo do Modelo (24 entidades, 4 fontes heterogéneas)

Cinco expedições ligam os dois subtópicos. O David guarda o lado comercial na China e o Afonso guarda o lado físico em Portugal. Cada aluno tem duas fontes e 12 entidades.

| Aluno | Subtópico | Fonte 1 | Fonte 2 |
| --- | --- | --- | --- |
| David Rodrigues (79994) | Comércio na China | 8 tabelas SQLite em 3FN | 4 documentos XML com XSD |
| Afonso Bitoque (79925) | Logística e transporte em Portugal | 8 coleções JSON (`$jsonSchema`) | 4 textos livres (extração por regex) |

---

## Estrutura do Repositório

```text
.
├── .gitignore
├── README.md
├── AI_DECLARATION.md
├── executar.sh
├── report/
│   ├── ENTREGA_CONJUNTA_P1_AFONSO_DAVID.pdf          # Entrega conjunta final (única cópia)
│   ├── ENTREGA_UNICA_15PAG_AFONSO_BITOQUE_P1.pdf     # Entrega individual Afonso final
│   ├── ENTREGA_UNICA_15PAG_AFONSO_BITOQUE_P1.html    # Fonte HTML Afonso final
│   ├── ENTREGA_UNICA_15PAG_DAVID_RODRIGUES_P1.pdf    # Entrega individual David final
│   ├── ENTREGA_UNICA_15PAG_DAVID_RODRIGUES_P1.html   # Fonte HTML David final
│   └── RELATORIO_P1.md                                  # Relatório técnico em Markdown
├── src/
│   ├── build_p1.py                                      # Recria SQLite, XML, JSON e valida esquemas
│   ├── extract_unstructured.py                          # Extração determinística (regex) dos 4 textos
│   ├── gerar_pdfs_apresentacao.py                       # Gera os relatórios HTML/PDF final (requer pdfunite/pdfinfo)
│   └── relatorio_modelos.py                             # Diagramas e tabelas de modelos para o gerador de relatórios
├── queries/
│   ├── run_queries.py                                   # Executa e valida as 12 consultas (Q01–Q12)
│   └── expected_results.json                            # Resultados esperados para verificação
├── Afonso_Bitoque_Logistica_Portugal/
│   ├── README.md
│   ├── data/
│   │   ├── extracoes_logistica.json
│   │   ├── mongodb/                                     # 8 coleções JSON
│   │   └── nao_estruturado/                             # 4 textos livres
│   └── models/
│       └── mongodb_json_schemas.json                    # $jsonSchema tipado
└── David_Rodrigues_Comercio_China/
    ├── README.md
    ├── data/
    │   ├── comercio_china.sqlite                        # Base SQLite (8 tabelas em 3FN)
    │   └── xml/                                         # 4 documentos XML
    ├── database/
    │   ├── schema.sql
    │   └── seed.sql
    └── models/
        └── comercio_china.xsd                           # Esquema XSD
```

---

## Como Correr e Validar

É necessário **Python 3** (stdlib apenas). O `xmllint` é opcional e valida os 4 documentos XML contra o XSD.

```bash
# Reconstruir as 4 fontes e conferir as 12 consultas (Q01–Q12)
./executar.sh
```

Em passos separados:

```bash
python3 src/build_p1.py
python3 queries/run_queries.py todos
```

Consultas por âmbito:

```bash
python3 queries/run_queries.py afonso   # Q01–Q02
python3 queries/run_queries.py david    # Q03–Q04
python3 queries/run_queries.py grupo    # Q05–Q12
```

Validação XSD (opcional):

```bash
xmllint --noout --schema David_Rodrigues_Comercio_China/models/comercio_china.xsd David_Rodrigues_Comercio_China/data/xml/*.xml
```

---

## Notas de Revisão de Código

- Todos os scripts em `src/` e `queries/` usam caminhos relativos a partir de `ROOT = Path(__file__).resolve().parents[1]`, pelo que funcionam diretamente a partir da raiz do repositório.
- `src/gerar_pdfs_apresentacao.py` (linha 199) gera links GitHub a apontar para `AfonsoBitoque/mid-p01/.../main/...`.
- `src/relatorio_modelos.py` (linha 797) indica que os comandos correm diretamente na raiz do repositório (branch `main`).
- Para regenerar os PDFs com `src/gerar_pdfs_apresentacao.py`, são necessários `pdfunite` e `pdfinfo` no sistema (não usados por `./executar.sh`).

---

## Conteúdo Incluído

- Todo o código, modelos, dados, consultas e documentação do P1.
- Exclusivamente os relatórios finais: `ENTREGA_CONJUNTA_P1_AFONSO_DAVID.pdf`, `ENTREGA_UNICA_15PAG_AFONSO_BITOQUE_P1.{pdf,html}`, `ENTREGA_UNICA_15PAG_DAVID_RODRIGUES_P1.{pdf,html}` e `RELATORIO_P1.md`.
- `.gitignore` para evitar `__pycache__/` e ficheiros temporários.

Os nomes de empresas reais que aparecem nos dados são só contexto. NIF, EORI, USCC, IMO, contratos e montantes são fictícios.
