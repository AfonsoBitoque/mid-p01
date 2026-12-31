# P1 — Fontes heterogéneas

**Modelação e Integração de Dados (14741095)**  
Mestrado em Engenharia Informática, Universidade do Algarve, 2026/2027  
Docente: Paula Cristina Negrão Ventura Martins

**Grupo:** Afonso Bitoque (79925) e David Rodrigues (79994)

O Afonso trata a logística e o transporte em Portugal. O David trata o comércio na China. O relatório de grupo fica neste ficheiro. O detalhe de cada fonte está na pasta do respectivo aluno. As listagens longas e os resultados completos estão no repositório e no apêndice.

## 1. Domínio e objectivo

O domínio é o percurso de uma mercadoria entre uma empresa chinesa e uma empresa portuguesa. O David regista quem vende, o quê, a que preço, com que contrato, fatura, declaração aduaneira e liquidação cambial. O Afonso regista como a carga chega ou sai: porto ou terminal, navio, contentor, camião ou comboio, armazém e os textos operacionais que acompanham a viagem.

O P1 constrói estas fontes como sistemas autónomos. O P2 terá de as integrar. Para isso já existem chaves comuns: número de contrato, documento de transporte, EORI da parte portuguesa e os primeiros seis dígitos do código aduaneiro.

A amostra tem cinco expedições. Quatro saem da China. Uma, o vinho do Douro, faz o caminho inverso.

| Contrato | Partes | Mercadoria | Documento | Modo | Em Portugal |
| --- | --- | --- | --- | --- | --- |
| CN-2026-001 | CALB → CALB Portugal | 3 000 células | COSU6123457 | marítimo | Sines, com atraso |
| CN-2026-002 | BYD → Salvador Caetano | 40 packs | COSU7700011 | marítimo | Leixões, sem incidente |
| CN-2026-003 | Yiwu LusoTex → Varziela | 20 000 calças | CIMYIWU2026088 | ferroviário | Entroncamento, inspeção da AT |
| CN-2026-004 | DJI → Worten | 500 drones | 784-12345678 | aéreo | Lisboa, peso bruto diferente do líquido |
| CN-2026-005 | Douro Wine Export → Shanghai Porto Wine | 6 000 garrafas | MEDU4455667 | marítimo | sai de Leixões; pico de frio |

## 2. Partes interessadas e requisitos

Do lado chinês: o exportador ou importador, a alfândega (GACC), o banco que liquida a divisa e emite a carta de crédito, e a CCPIT, que emite o certificado de origem.

Do lado português: o transitário, o transportador, a administração portuária, o armazém e a Autoridade Tributária quando há inspeção.

Requisitos que as consultas demonstram:

1. Filtrar contentores por porto e estado.
2. Ver, por transitário, documentos, quilómetros e alertas escritos em texto livre.
3. Filtrar contratos de exportação por moeda e valor.
4. Somar o valor em euros de cada empresa e contar certificados válidos.
5. Emparelhar uma declaração chinesa com o conhecimento português.
6. Saber o porto de descarga de um contrato de exportação.
7. Calcular o valor por quilograma à chegada.
8. Contar contentores por porto e por posição pautal.
9. Comparar o peso da fatura com o peso logístico e marcar incidentes.
10. Medir os dias entre a declaração chinesa e o marco português.
11. Localizar carga que já tem certificado de origem válido.
12. Resumir valor, peso e incidentes por modo de transporte.

Atributos de qualidade pedidos a este P1: as fontes reconstroem-se com um comando, as chaves cruzam os dois lados, e a base relacional recusa moedas, incoterms e estados fora da lista.

## 3. Glossário e restrições

| Termo | Sentido neste trabalho |
| --- | --- |
| USCC | Identificador da empresa chinesa, 18 caracteres |
| EORI | Identificador do operador na União Europeia; aqui começa por PT |
| HS | Código aduaneiro. A China guarda 10 dígitos; a chave partilhada são os primeiros 6 |
| BL / AWB / CIM | Conhecimento marítimo, guia aérea e carta de porte ferroviária |
| Jin | Unidade chinesa de peso. Neste trabalho, 1 jin = 0,5 kg |
| Incoterm | Quem paga o transporte e onde a responsabilidade muda de mãos |
| Liquidação | Conversão do valor da fatura para euros, já feita no lado chinês |

Restrições do modelo: uma linha de fatura pertence a uma fatura e a um produto; cada fatura tem uma declaração e uma liquidação; o valor da fatura é a quantidade vezes o preço; o peso em jin da linha é a quantidade vezes o peso unitário. O schema relacional impõe estas regras com chaves estrangeiras e `CHECK`. O JSON e o XML não as impõem: essa diferença faz parte da heterogeneidade.

## 4. Casos de utilização

```mermaid
flowchart LR
  transitario[Transitário]
  exportador[Empresa chinesa]
  analista[Analista do grupo]
  transitario --> c1[Ver contentores de um porto]
  transitario --> c2[Ver alertas dos seus documentos]
  exportador --> c3[Filtrar contratos em USD]
  exportador --> c4[Ver euros e certificados]
  analista --> c5[Reconstruir uma expedição dos dois lados]
```

O transitário trabalha só com as fontes do Afonso. A empresa chinesa trabalha só com as fontes do David. O analista do grupo é quem precisa das consultas cruzadas. No P2, esse papel passa a ser uma consulta sobre o esquema global.

## 5. As quatro fontes

| Fonte | Aluno | Tecnologia | Porque esta tecnologia | Entidades |
| --- | --- | --- | --- | --- |
| D1 | David | SQLite, modelo relacional em 3FN | Contrato, fatura e linha têm cardinalidade estável e totais que têm de bater certo | 8 tabelas |
| D2 | David | XML com XSD | A ficha técnica muda de atributos conforme o produto; a carta de crédito traz uma lista de documentos | 4 tipos de documento |
| A1 | Afonso | JSON, no formato de coleções MongoDB | Uma escala traz vários conhecimentos; um operador trabalha vários modos | 8 coleções |
| A2 | Afonso | Texto livre | Protesto, diário de bordo, telemetria e ofício da AT chegam em prosa | 4 textos |

O grupo usa quatro tecnologias. Cada aluno implementa e popula duas. Os ficheiros JSON são a fonte populada: o script de consultas lê-os directamente. Há um comando `mongoimport` descrito no README do Afonso, se se quiser carregá-los num MongoDB.

## 6. Modelo do David — comércio na China

Conceito: uma empresa chinesa classifica produtos na pauta, celebra um contrato com uma parte portuguesa, emite a fatura, declara a mercadoria e liquida a divisa. À volta disto circulam documentos que não cabem bem em colunas fixas.

```mermaid
erDiagram
  EMPRESA ||--o{ PRODUTO : fabrica
  PAUTA ||--o{ PRODUTO : classifica
  EMPRESA ||--o{ CONTRATO : celebra
  CONTRATO ||--o{ FATURA : origina
  FATURA ||--|{ LINHA : detalha
  PRODUTO ||--o{ LINHA : refere
  FATURA ||--|| DECLARACAO : declara
  FATURA ||--|| LIQUIDACAO : converte
```

Tabelas de D1, em `David_Rodrigues_Comercio_China/database/schema.sql`:

| Tabela | Chave | O que guarda |
| --- | --- | --- |
| cn_empresas | uscc | Nome em inglês e em chinês, cidade, tipo de propriedade, nível AEO |
| cn_pauta_hs | hs_10 | Designação, unidade estatutária, direito, IVA e reembolso |
| cn_produtos | sku | Empresa, pauta, peso em jin, preço EXW em CNY e FOB em USD |
| cn_contratos | numero_contrato | Parte chinesa, EORI português, sentido, data, incoterm, moeda, valor |
| cn_faturas | numero_fatura | Contrato, data, moeda, valor, número de BL |
| cn_fatura_linhas | linha_id | SKU, quantidade, preço, peso total em jin |
| cn_declaracoes | numero_declaracao | Fatura, data, porto, BL, sentido, estado |
| cn_liquidacoes_cambiais | liquidacao_id | Fatura, taxa e montante em euros |

Está em terceira forma normal: o nome da empresa não se repete no contrato, a designação pautal não se repete no produto, e a linha não repete o cabeçalho da fatura. Não há dependências transitivas entre atributos não chave.

Estados aduaneiros, de propósito em inglês: `Released`, `Inspected`, `Pending`. Sentido: `EXPORT_PT` ou `IMPORT_PT`. Datas em `AAAA-MM-DD`.

Documentos de D2, validados por `models/comercio_china.xsd`:

| Ficheiro | Ligação ao SQL |
| --- | --- |
| 01_especificacoes_produto.xml | sku do produto; os atributos mudam (química, composição, colheita) |
| 02_certificados_origem.xml | número da fatura; estado `valido` ou `por_confirmar` |
| 03_creditos_documentarios.xml | número do contrato; o têxtil e o vinho não têm carta de crédito |
| 04_feiras_comerciais.xml | USCC; Canton Fair e CIIE, antes dos contratos |

## 7. Modelo do Afonso — logística e transporte em Portugal

Conceito: um operador trata um documento de transporte, a carga passa por um nó da rede (porto, terminal ou aeroporto), segue num percurso terrestre e pode ficar num armazém. O que corre mal fica escrito num texto, não numa tabela.

```mermaid
erDiagram
  OPERADOR ||--o{ CONHECIMENTO : trata
  CONHECIMENTO ||--o{ CONTENTOR : inclui
  ESCALA ||--o{ CONTENTOR : descarrega
  PORTO ||--o{ ESCALA : recebe
  CONHECIMENTO ||--o{ PERCURSO : segue
  ARMAZEM ||--o{ PERCURSO : destino
```

Coleções de A1, em `Afonso_Bitoque_Logistica_Portugal/data/mongodb/`:

| Coleção | Documento |
| --- | --- |
| operadores_logisticos | EORI, nome, tipo, OEA, lista de modos |
| portos_terminais | Sines, Leixões, Setúbal, Entroncamento, aeroporto de Lisboa |
| escalas_navios | Navio, porto, ETA e ETD em DD/MM/AAAA, lista de BL |
| contentores | Número ISO, tipo, peso em kg, porto, BL, estado |
| conhecimentos_embarque | BL ou CIM, contrato, parte portuguesa, transitário, portos, incoterm |
| percursos_terrestres | Contentor, modo, origem, destino, transportador, data, km |
| armazens | Nome, tipo, nó da rede, capacidade |
| cargas_aereas | AWB com hífen, chave de integração sem hífen, voo, peso bruto, estado |

A guia aérea não foi metida dentro do conhecimento marítimo. Os campos não são os mesmos. Setúbal existe como porto de referência e não tem escala nesta amostra. O Entroncamento usa o código interno `PTENT`, que não é um UN/LOCODE oficial.

Fonte A2, quatro textos em `data/nao_estruturado/`:

| Texto | Documento que menciona | Gravidade |
| --- | --- | --- |
| Protesto marítimo em Sines | COSU6123457 | alta |
| Diário de bordo em Leixões | COSU7700011 | nenhuma |
| Telemetria de frio do vinho | MEDU4455667 | media |
| Ofício da AT no Entroncamento | CIMYIWU2026088 | alta |

`src/extract_unstructured.py` relê estes textos e tira o BL, os contentores, a data, o local e a gravidade. Não chama nenhum serviço externo. O resultado materializado fica em `data/extracoes_logistica.json`, mas as consultas voltam a ler os `.txt`.

## 8. População e qualidade

Os dados são sintéticos e foram gerados por `src/build_p1.py`. O script recusa a base se o total da fatura não for quantidade vezes preço, se o jin da linha não for quantidade vezes peso unitário, ou se a liquidação não for montante vezes taxa. As taxas usadas são hipóteses de trabalho, não cotações do BCE: 0,92 e 0,91 euros por dólar, 0,128 euros por yuan, e 1 no contrato em euros.

Há cinco empresas, cinco posições pautais, cinco produtos, cinco contratos e cinco faturas de cada lado da cadeia comercial. Do lado logístico há cinco contentores, três escalas, cinco percursos e uma guia aérea.

Problemas de qualidade deixados de propósito, porque o P2 tem de os tratar:

- o drone pesa 200 kg líquidos na fatura e 860 kg brutos na guia aérea;
- o certificado do vinho está `por_confirmar`;
- a declaração do têxtil está `Inspected` e a do vinho está `Pending`;
- o têxtil e o vinho não têm carta de crédito;
- Setúbal não tem movimentos;
- a pauta do vinho está em litros e a fatura em garrafas.

O comboio do têxtil sai de Yiwu com o código `CNYIU` deste conjunto de dados. Sines, Leixões, Ningbo, Xangai e Pudong usam os UN/LOCODE `PTSIE`, `PTLEI`, `CNNGB`, `CNSHA` e `CNPVG`.

O que foi verificado e está consistente: todas as faturas têm declaração, liquidação e documento de transporte; os BL marítimos e ferroviários coincidem nos dois lados; a soma dos contentores de cada BL coincide com o peso comercial, excepto no aéreo, onde a diferença é explicada.

## 9. Heterogeneidade a resolver no P2

| Conflito | Tipo | China | Portugal | Regra a adoptar |
| --- | --- | --- | --- | --- |
| Data | sintático | 2026-03-12 | 12/03/2026 | ISO 8601 |
| Peso | semântico | jin | kg | kg, com 1 jin = 0,5 kg |
| Peso do drone | semântico | 200 kg líquidos | 860 kg brutos | conservar os dois valores |
| Guia aérea | sintático | AWB78412345678 | 784-12345678 | comparar sem hífen |
| Empresa | estrutural | USCC | EORI | a ligação já está no contrato |
| Estado | semântico | Released, Inspected, Pending | descarregado, embarcado, entregue | vocabulário global |
| Código de porto | semântico | UN/LOCODE | UN/LOCODE e o código interno PTENT | código mais nome |
| Moeda | semântico | USD, CNY, EUR | a logística não tem valor | euro da liquidação |
| Campos | sintático | nome_en, porto_unlocode | nome, porto_descarga | mapeamento explícito |
| Vinho | semântico | quantidade em garrafas, pauta em litros | contentor em kg | não converter sem os 750 ml da ficha XML |

A Q05 mostra o caso fácil: o mesmo BL nos dois lados. A Q06 mostra o buraco: o contrato da DJI não aparece, porque a guia aérea está noutra coleção e com outro formato. A Q09 e a Q10 são o ensaio do que o P2 terá de fazer sempre.

## 10. Consultas

São doze: quatro simples, quatro intermédias e quatro complexas. Cada aluno define duas sobre o seu subtópico. As outras oito cruzam os dois. O texto executável está em `queries/run_queries.py` e o resultado completo em `queries/expected_results.json`.

| Id | Nível | Quem | O que devolve |
| --- | --- | --- | --- |
| Q01 | Simples | Afonso | 1 contentor descarregado em Sines, o CSNU1234567, 1 800 kg |
| Q02 | Intermédia | Afonso | 4 transitários; a Transinsular tem 2 documentos, 56 km e 1 alerta |
| Q03 | Simples | David | 3 contratos de exportação em USD acima de 100 000 |
| Q04 | Intermédia | David | 5 empresas; a Yiwu tem 122 880 EUR e 2 certificados; o vinho tem 0 certificados válidos |
| Q05 | Simples | Grupo | 4 BL iguais nos dois lados; a guia aérea não entra |
| Q06 | Simples | Grupo | Porto de descarga de 3 exportações; a DJI fica de fora |
| Q07 | Intermédia | Grupo | Euros por kg logístico, de 6,67 no vinho a 164,01 nos drones |
| Q08 | Intermédia | Grupo | Contentores por porto e HS6; Leixões tem 2 contentores 850760 |
| Q09 | Complexa | Grupo | Jin convertido para kg; só o drone difere, em 660 kg |
| Q10 | Complexa | Grupo | 3, 19, 22, 24 e 24 dias, conforme o modo e o sentido |
| Q11 | Complexa | Grupo | 5 certificados válidos e a localização em Portugal; o vinho não entra |
| Q12 | Complexa | Grupo | Por modo, só com certificado válido: marítimo 483 920 EUR, ferroviário 122 880, aéreo 141 050 |

Justificação curta do nível:

- Simples: um filtro, ou uma junção por uma chave, sem agregação e sem conversão.
- Intermédia: várias tabelas ou coleções, com uma soma ou uma divisão, ainda sem converter unidades nem formatos.
- Complexa: entra conversão de jin, de datas ou de identificadores, ou entram três ou quatro fontes ao mesmo tempo.

A Q12 usa as quatro fontes: o certificado vem do XML, o euro do SQL, o modo e o peso do JSON, e o incidente do texto. O vinho sai porque o certificado não está válido. No marítimo ficam duas expedições, 483 920 euros, 17 800 kg e um incidente, o de Sines.

## 11. Como executar

Na raiz do repositório (branch `main`):

```bash
python3 src/build_p1.py
python3 queries/run_queries.py todos
```

O primeiro comando apaga e recria o SQLite, os XML, os JSON e os textos. O segundo lê essas fontes, extrai os textos e termina com erro se algum resultado mudar. Para a discussão chega correr `afonso`, `david` ou `grupo`.

Dependência obrigatória: Python 3. O `xmllint` valida o XSD durante a geração, se estiver instalado.

## 12. Contribuição

| Trabalho | Afonso Bitoque (79925) | David Rodrigues (79994) |
| --- | --- | --- |
| Subtópico | Logística e transporte em Portugal | Comércio na China |
| Fontes | A1 JSON e A2 texto | D1 SQL e D2 XML |
| Consultas próprias | Q01 e Q02 | Q03 e Q04 |
| Consultas de grupo | Lado logístico de Q05 a Q12 | Lado comercial de Q05 a Q12 |

O domínio, as chaves de ligação e a tabela de heterogeneidade foram feitos em conjunto.

## Apêndice A — resultados

Os quadros seguintes são a saída de `queries/run_queries.py`. Se divergirem do script, vale o script.

**Q01.** CSNU1234567, PTSIE, 1 800 kg, BL COSU6123457, descarregado.

**Q02.**

| Transitário | EORI | Documentos | km | Alertas |
| --- | --- | ---: | ---: | ---: |
| Medway | PT503334445 | 1 | 280 | 1 |
| Portway | PT504445556 | 1 | 0 | 0 |
| Rangel | PT505556667 | 1 | 15 | 1 |
| Transinsular | PT501112223 | 2 | 56 | 1 |

O Luís Simões faz os quilómetros de camião, mas a Q02 agrupa pelo transitário do documento, não pelo transportador.

**Q03.** CN-2026-002, 340 000 USD, CIF. CN-2026-001, 186 000 USD, FOB. CN-2026-004, 155 000 USD, CIP.

**Q04.**

| Empresa | Faturas | EUR | Certificados válidos |
| --- | ---: | ---: | ---: |
| BYD Company Limited | 1 | 312 800 | 1 |
| CALB Co., Ltd. | 1 | 171 120 | 1 |
| SZ DJI Technology Co., Ltd. | 1 | 141 050 | 1 |
| Shanghai Porto Wine Import Co. | 1 | 48 000 | 0 |
| Yiwu LusoTex Trading Co. | 1 | 122 880 | 2 |

**Q05.** CIMYIWU2026088 para PTENT; COSU6123457 para PTSIE; COSU7700011 para PTLEI; MEDU4455667, importação, porto português PTLEI.

**Q06.** CN-2026-001 CALB para PTSIE; CN-2026-002 BYD para PTLEI; CN-2026-003 Yiwu para PTENT.

**Q07.** Euros por kg: 95,07; 19,55; 11,17; 164,01; 6,67, pela ordem dos contratos 001 a 005.

**Q08.** PTENT/620342: 1. PTLEI/220421: 1. PTLEI/850760: 2. PTSIE/850760: 1.

**Q09.** Diferença de peso 0, 0, 0, 660 e 0 kg. Incidentes em 001, 003 e 005.

**Q10.**

| Documento | Marco português | Dias | Incidente |
| --- | --- | ---: | --- |
| AWB78412345678 | chegada aérea em 2026-03-07 | 3 | não |
| CIMYIWU2026088 | chegada ferroviária em 2026-03-16 | 19 | sim |
| COSU6123457 | ETA em 2026-03-12 | 22 | sim |
| COSU7700011 | ETA em 2026-03-18 | 24 | não |
| MEDU4455667 | ETD em 2026-03-09, declaração chinesa depois | 24 | sim |

**Q11.** CO-2026-001 no Armazém ZILS; CO-2026-002 na Plataforma de Gaia; CO-2026-003 e CO-2026-003B na Plataforma do Entroncamento, declaração `Inspected`; CO-2026-004 entregue ao consignatário.

**Q12.** Aéreo: 1 expedição, 141 050 EUR, 860 kg, 0 incidentes. Ferroviário: 1, 122 880 EUR, 11 000 kg, 1 incidente. Marítimo: 2, 483 920 EUR, 17 800 kg, 1 incidente.
