# Afonso Bitoque (79925) — logística e transporte em Portugal

Subtópico individual do P1. O colega David Rodrigues fica com o comércio na China. O relatório de grupo, com as oito consultas cruzadas, está em `../report/RELATORIO_P1.md`.

## Fontes

**A1 — JSON, 8 coleções**, em `data/mongodb/`. O esquema dos campos está em `models/mongodb_json_schemas.json`.

1. `operadores_logisticos` — transitários, transportador, operador ferroviário e handling
2. `portos_terminais` — Sines, Leixões, Setúbal, Entroncamento e o aeroporto de Lisboa
3. `escalas_navios` — navio, ETA e ETD, lista de conhecimentos
4. `contentores` — número, tipo ISO, peso em kg, estado
5. `conhecimentos_embarque` — BL ou carta CIM, contrato, transitário, portos
6. `percursos_terrestres` — camião ou comboio, quilómetros, data
7. `armazens` — ZILS, Gaia, Entroncamento e o entreposto de frio
8. `cargas_aereas` — a guia da DJI, que não cabe no conhecimento marítimo

**A2 — 4 textos**, em `data/nao_estruturado/`: protesto em Sines, diário de bordo em Leixões, telemetria de frio do vinho e ofício da AT no Entroncamento. A extracção está em `../src/extract_unstructured.py`. Lê o texto com expressões regulares e devolve o BL, os contentores, a data, o local e a gravidade. Não usa um serviço externo.

São 12 entidades. O JSON serve para os documentos operacionais, que trazem listas (vários BL numa escala, vários modos num operador). O texto serve para o que chega em prosa.

Para carregar o JSON num MongoDB local, a partir desta pasta:

```bash
for f in data/mongodb/*.json; do
  mongoimport --db logistica_pt --collection "$(basename "$f" .json)" --file "$f" --jsonArray --drop
done
```

As consultas do projeto lêem os ficheiros directamente, por isso o MongoDB é opcional.

## As minhas consultas

```bash
python3 ../queries/run_queries.py afonso
```

- **Q01, simples.** Contentores com porto `PTSIE` e estado `descarregado`. Devolve só o CSNU1234567, 1 800 kg, BL COSU6123457.
- **Q02, intermédia.** Por transitário: número de documentos, soma dos quilómetros dos percursos com o mesmo BL, e alertas extraídos dos textos (gravidade alta ou média). A Transinsular fica com 2 documentos, 56 km e 1 alerta. O Luís Simões conduz os camiões, mas não é o transitário do conhecimento, por isso não aparece nesta agregação.

## O que eu uso dos dados do David

Em cada conhecimento gravei o `numero_contrato` e o `numero_bl` iguais aos da fatura chinesa. A parte portuguesa tem EORI. As datas estão em `DD/MM/AAAA`. O peso do contentor está em quilogramas. Na guia aérea há dois identificadores: `numero_awb` = `784-12345678` e `numero_bl_integracao` = `AWB78412345678`, que é a forma como a declaração chinesa o guarda.

## Reconstruir

A partir da raiz do repositório (branch `main`):

```bash
python3 src/build_p1.py
```
