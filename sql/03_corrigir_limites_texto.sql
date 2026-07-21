-- Corrige tabelas criadas pela versao antiga do projeto.
-- Necessario antes de repetir o arquivo 02_inserir_dados_dca.sql.

BEGIN;

ALTER TABLE financas_publicas.dca_municipios
    ALTER COLUMN demonstrativo_contabil TYPE TEXT,
    ALTER COLUMN codigo_conta TYPE TEXT,
    ALTER COLUMN municipio TYPE TEXT;

COMMIT;
