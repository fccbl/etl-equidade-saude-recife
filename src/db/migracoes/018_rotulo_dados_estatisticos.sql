-- 018: a fonte mock passa a se chamar "Dados estatisticos" para o usuario (antes "Simulacao"). So o rotulo muda:
-- a chave tecnica da fonte continua 'mock'. O texto aparece na API (rotas /v1/fontes e /v1/territorio).
-- Sem o caractere de porcentagem neste arquivo (o executor trata como parametro).
UPDATE app.fonte_metadados SET rotulo = 'Dados estatísticos (SINTÉTICOS)', atualizado_em = now() WHERE fonte = 'mock';
