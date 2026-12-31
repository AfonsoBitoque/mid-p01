# David Rodrigues (79994) — comércio na China

Subtópico individual do P1. O colega Afonso Bitoque fica com a logística e o transporte em Portugal. O relatório de grupo, com as oito consultas cruzadas, está em `../report/RELATORIO_P1.md`.

## Fontes

**D1 — relacional, 8 tabelas em 3FN.** Ficheiros `database/schema.sql`, `database/seed.sql` e `data/comercio_china.sqlite`.

1. `cn_empresas` — USCC, nome em inglês e em chinês, cidade, AEO
2. `cn_pauta_hs` — HS a 10 dígitos, unidade, direito, IVA, reembolso
3. `cn_produtos` — SKU, peso em jin, preço EXW em CNY e FOB em USD
4. `cn_contratos` — parte portuguesa identificada pelo EORI, incoterm, moeda, valor
5. `cn_faturas` — cabeçalho e número de BL, a chave que liga à logística
6. `cn_fatura_linhas` — quantidade, preço e peso
7. `cn_declaracoes` — porto chinês, data ISO, estado `Released`, `Inspected` ou `Pending`
8. `cn_liquidacoes_cambiais` — taxa e valor já em euros

**D2 — XML, 4 documentos**, com esquema em `models/comercio_china.xsd`.

1. Fichas técnicas, com atributos diferentes por categoria de produto
2. Certificados de origem, ligados à fatura
3. Cartas de crédito UCP 600, ligadas ao contrato
4. Feiras (Canton Fair e CIIE)

São 12 entidades. A base relacional existe porque os totais têm de fechar. O XML existe porque uma bateria, umas calças e uma garrafa de vinho não partilham a mesma ficha técnica.

## As minhas consultas

```bash
python3 ../queries/run_queries.py david
```

- **Q03, simples.** Contratos `EXPORT_PT` em USD com valor acima de 100 000. Devolve a BYD (340 000, CIF), a CALB (186 000, FOB) e a DJI (155 000, CIP). O têxtil fica de fora porque está em yuan.
- **Q04, intermédia.** Junta empresa, contrato, fatura e liquidação, e conta certificados `valido` no XML. A Yiwu tem dois certificados e 122 880 euros. A importadora de vinho tem 48 000 euros e zero certificados válidos.

## O que o Afonso usa dos meus dados

O número de contrato e o número de BL estão na fatura. O EORI da parte portuguesa está no contrato. O HS a 6 dígitos está na pauta. As datas estão em `AAAA-MM-DD` e o peso em jin. Do lado dele as datas estão em `DD/MM/AAAA` e o peso em quilogramas. A guia da DJI está gravada como `AWB78412345678`; no JSON dele o mesmo documento aparece como `784-12345678`.

## Reconstruir

A partir da raiz do repositório (branch `main`):

```bash
python3 src/build_p1.py
```

Isto recria o SQLite, o `seed.sql` e os quatro XML, e valida o XSD se o `xmllint` estiver instalado.
