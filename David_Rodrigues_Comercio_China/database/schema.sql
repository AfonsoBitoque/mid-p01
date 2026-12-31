-- P1 DMI 2026/2027 — David Rodrigues (79994)
-- Subtópico: comércio na China
-- Fonte D1: base relacional em 3FN (SQLite; DDL compatível com PostgreSQL)
-- 8 tabelas. Os identificadores USCC, HS, contrato, fatura e BL são as chaves
-- que o P2 pode alinhar com a logística de Portugal.

PRAGMA foreign_keys = ON;

CREATE TABLE cn_empresas (
    uscc CHAR(18) PRIMARY KEY,
    nome_en VARCHAR(160) NOT NULL,
    nome_zh VARCHAR(160) NOT NULL,
    cidade VARCHAR(80) NOT NULL,
    provincia VARCHAR(80) NOT NULL,
    tipo_propriedade VARCHAR(40) NOT NULL CHECK (
        tipo_propriedade IN ('Privada', 'Cotada em bolsa', 'Joint-venture', 'Estatal')
    ),
    nivel_aeo VARCHAR(40) NOT NULL CHECK (
        nivel_aeo IN ('AEO avançado', 'AEO geral', 'Geral')
    )
);

CREATE TABLE cn_pauta_hs (
    hs_10 CHAR(10) PRIMARY KEY,
    hs_6 CHAR(6) NOT NULL,
    designacao_en VARCHAR(180) NOT NULL,
    designacao_zh VARCHAR(180) NOT NULL,
    unidade_estatutaria VARCHAR(20) NOT NULL,
    direito_mfn_pct NUMERIC(5,2) NOT NULL CHECK (direito_mfn_pct >= 0),
    taxa_iva_pct NUMERIC(5,2) NOT NULL CHECK (taxa_iva_pct >= 0),
    reembolso_iva_export_pct NUMERIC(5,2) NOT NULL CHECK (reembolso_iva_export_pct >= 0)
);

CREATE TABLE cn_produtos (
    sku VARCHAR(30) PRIMARY KEY,
    uscc CHAR(18) NOT NULL REFERENCES cn_empresas (uscc),
    hs_10 CHAR(10) NOT NULL REFERENCES cn_pauta_hs (hs_10),
    designacao VARCHAR(160) NOT NULL,
    peso_jin NUMERIC(12,3) NOT NULL CHECK (peso_jin > 0),
    preco_exw_cny NUMERIC(14,2) NOT NULL CHECK (preco_exw_cny >= 0),
    preco_fob_usd NUMERIC(14,2) NOT NULL CHECK (preco_fob_usd >= 0)
);

CREATE TABLE cn_contratos (
    numero_contrato VARCHAR(20) PRIMARY KEY,
    uscc_parte_cn CHAR(18) NOT NULL REFERENCES cn_empresas (uscc),
    eori_parte_pt VARCHAR(15) NOT NULL,
    nome_parte_pt VARCHAR(160) NOT NULL,
    sentido VARCHAR(12) NOT NULL CHECK (sentido IN ('EXPORT_PT', 'IMPORT_PT')),
    data_assinatura DATE NOT NULL,
    incoterm CHAR(3) NOT NULL CHECK (
        incoterm IN ('FOB', 'CIF', 'CFR', 'CIP', 'EXW', 'FCA', 'DAP', 'DDP')
    ),
    moeda CHAR(3) NOT NULL CHECK (moeda IN ('CNY', 'USD', 'EUR')),
    valor_total NUMERIC(15,2) NOT NULL CHECK (valor_total > 0)
);

CREATE TABLE cn_faturas (
    numero_fatura VARCHAR(20) PRIMARY KEY,
    numero_contrato VARCHAR(20) NOT NULL REFERENCES cn_contratos (numero_contrato),
    data_emissao DATE NOT NULL,
    moeda CHAR(3) NOT NULL CHECK (moeda IN ('CNY', 'USD', 'EUR')),
    valor_total NUMERIC(15,2) NOT NULL CHECK (valor_total > 0),
    numero_bl VARCHAR(24) NOT NULL UNIQUE
);

CREATE TABLE cn_fatura_linhas (
    linha_id INTEGER PRIMARY KEY,
    numero_fatura VARCHAR(20) NOT NULL REFERENCES cn_faturas (numero_fatura),
    sku VARCHAR(30) NOT NULL REFERENCES cn_produtos (sku),
    quantidade INTEGER NOT NULL CHECK (quantidade > 0),
    preco_unitario NUMERIC(14,2) NOT NULL CHECK (preco_unitario > 0),
    peso_total_jin NUMERIC(14,3) NOT NULL CHECK (peso_total_jin > 0)
);

CREATE TABLE cn_declaracoes (
    numero_declaracao VARCHAR(20) PRIMARY KEY,
    numero_fatura VARCHAR(20) NOT NULL UNIQUE REFERENCES cn_faturas (numero_fatura),
    data_declaracao DATE NOT NULL,
    porto_unlocode CHAR(5) NOT NULL,
    numero_bl VARCHAR(24) NOT NULL,
    sentido VARCHAR(12) NOT NULL CHECK (sentido IN ('EXPORT_PT', 'IMPORT_PT')),
    estado VARCHAR(20) NOT NULL CHECK (estado IN ('Released', 'Inspected', 'Pending'))
);

CREATE TABLE cn_liquidacoes_cambiais (
    liquidacao_id INTEGER PRIMARY KEY,
    numero_fatura VARCHAR(20) NOT NULL UNIQUE REFERENCES cn_faturas (numero_fatura),
    data_liquidacao DATE NOT NULL,
    moeda_origem CHAR(3) NOT NULL CHECK (moeda_origem IN ('CNY', 'USD', 'EUR')),
    montante_origem NUMERIC(15,2) NOT NULL CHECK (montante_origem > 0),
    taxa_eur_por_unidade NUMERIC(12,6) NOT NULL CHECK (taxa_eur_por_unidade > 0),
    montante_eur NUMERIC(15,2) NOT NULL CHECK (montante_eur > 0)
);

CREATE INDEX idx_contratos_uscc ON cn_contratos (uscc_parte_cn);
CREATE INDEX idx_faturas_contrato ON cn_faturas (numero_contrato);
CREATE INDEX idx_faturas_bl ON cn_faturas (numero_bl);
CREATE INDEX idx_linhas_fatura ON cn_fatura_linhas (numero_fatura);
CREATE INDEX idx_declaracoes_bl ON cn_declaracoes (numero_bl);
CREATE INDEX idx_liquidacoes_fatura ON cn_liquidacoes_cambiais (numero_fatura);
