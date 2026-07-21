-- PostgreSQL 14+
-- Estrutura para os dados de Contas Anuais (DCA) extraidos do SICONFI.

BEGIN;

CREATE SCHEMA IF NOT EXISTS financas_publicas;

CREATE TABLE IF NOT EXISTS financas_publicas.dca_municipios (
    id                       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ano                      SMALLINT       NOT NULL,
    instituicao_responsavel  TEXT           NOT NULL,
    codigo_ibge              CHAR(7)        NOT NULL,
    uf                       CHAR(2)        NOT NULL,
    demonstrativo_contabil   TEXT           NOT NULL,
    tabela_anexo             TEXT           NOT NULL,
    tipo_valor               TEXT           NOT NULL,
    codigo_conta             TEXT           NOT NULL,
    descricao_conta          TEXT           NOT NULL,
    valor_reais              NUMERIC(20, 2) NOT NULL,
    populacao_estimada       INTEGER        NOT NULL,
    municipio                TEXT           NOT NULL,
    importado_em             TIMESTAMPTZ    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT ck_dca_ano
        CHECK (ano BETWEEN 2000 AND 2100),
    CONSTRAINT ck_dca_codigo_ibge
        CHECK (codigo_ibge ~ '^[0-9]{7}$'),
    CONSTRAINT ck_dca_uf
        CHECK (uf ~ '^[A-Z]{2}$'),
    CONSTRAINT ck_dca_populacao
        CHECK (populacao_estimada >= 0)
);

-- Migra tabelas criadas por versoes antigas deste script, nas quais alguns
-- campos textuais ainda possuíam limites VARCHAR(40/50/100).
ALTER TABLE financas_publicas.dca_municipios
    ALTER COLUMN demonstrativo_contabil TYPE TEXT,
    ALTER COLUMN codigo_conta TYPE TEXT,
    ALTER COLUMN municipio TYPE TEXT;

CREATE INDEX IF NOT EXISTS idx_dca_municipio_ano
    ON financas_publicas.dca_municipios (municipio, ano);

CREATE INDEX IF NOT EXISTS idx_dca_ibge_ano
    ON financas_publicas.dca_municipios (codigo_ibge, ano);

CREATE INDEX IF NOT EXISTS idx_dca_demonstrativo_tipo
    ON financas_publicas.dca_municipios
       (demonstrativo_contabil, tipo_valor);

CREATE INDEX IF NOT EXISTS idx_dca_codigo_conta
    ON financas_publicas.dca_municipios (codigo_conta);

COMMENT ON TABLE financas_publicas.dca_municipios IS
    'Declaracoes de Contas Anuais de municipios extraidas da API SICONFI.';

COMMENT ON COLUMN financas_publicas.dca_municipios.ano IS
    'Ano de referencia dos dados.';
COMMENT ON COLUMN financas_publicas.dca_municipios.instituicao_responsavel IS
    'Orgao que enviou e publicou os dados no SICONFI.';
COMMENT ON COLUMN financas_publicas.dca_municipios.codigo_ibge IS
    'Codigo IBGE de sete digitos do municipio.';
COMMENT ON COLUMN financas_publicas.dca_municipios.demonstrativo_contabil IS
    'Anexo da DCA ao qual o registro pertence.';
COMMENT ON COLUMN financas_publicas.dca_municipios.tabela_anexo IS
    'Identificador da tabela existente dentro do anexo.';
COMMENT ON COLUMN financas_publicas.dca_municipios.tipo_valor IS
    'Coluna contabil: receita realizada, despesa empenhada, paga etc.';
COMMENT ON COLUMN financas_publicas.dca_municipios.codigo_conta IS
    'Codigo tecnico da linha contabil.';
COMMENT ON COLUMN financas_publicas.dca_municipios.descricao_conta IS
    'Descricao legivel da conta ou linha contabil.';
COMMENT ON COLUMN financas_publicas.dca_municipios.valor_reais IS
    'Valor monetario informado, em reais.';
COMMENT ON COLUMN financas_publicas.dca_municipios.populacao_estimada IS
    'Estimativa populacional do municipio no ano de referencia.';
COMMENT ON COLUMN financas_publicas.dca_municipios.importado_em IS
    'Data e hora em que o registro foi inserido no banco.';

COMMIT;

-- Importacao pelo terminal psql (comando executado no cliente):
--
-- \copy financas_publicas.dca_municipios
--     (ano, instituicao_responsavel, codigo_ibge, uf,
--      demonstrativo_contabil, tabela_anexo, tipo_valor,
--      codigo_conta, descricao_conta, valor_reais,
--      populacao_estimada, municipio)
-- FROM 'C:/Users/Samuel/Downloads/dca_baixada_fluminense_colunas_legiveis.csv'
-- WITH (FORMAT CSV, HEADER TRUE, DELIMITER ',', ENCODING 'UTF8');
--
-- No pgAdmin, use Import/Export Data na tabela e mantenha a mesma ordem das
-- colunas acima. Nao inclua as colunas id e importado_em na importacao.
