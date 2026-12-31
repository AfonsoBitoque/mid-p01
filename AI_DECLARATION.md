# Declaração de uso de IA generativa

**Unidade curricular:** Modelação e Integração de Dados (14741095), 2026/2027  
**Grupo:** Afonso Bitoque (79925) e David Rodrigues (79994)

Foi usado o Grok, no Cursor, para ajudar a reduzir o âmbito do P1, organizar o modelo, gerar os dados sintéticos coerentes entre os dois subtópicos, escrever os scripts e redigir este relatório.

O grupo verificou o resultado assim:

- cada aluno ficou com 12 entidades, em duas fontes;
- `python3 src/build_p1.py` recria as bases a partir do zero;
- `python3 queries/run_queries.py` volta a ler o SQL, o JSON, o XML e o texto livre e confere as 12 consultas;
- os quatro XML foram validados com `xmllint` contra `comercio_china.xsd`.

Os identificadores, as taxas de câmbio e os montantes são sintéticos. A IA não substitui a defesa oral: cada um tem de conseguir explicar o seu modelo, as suas duas consultas e a forma como os dados se ligam aos do colega.
