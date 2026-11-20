-- 006 - Reversao de lote: o importador pode renomear (apenas) a chave externa dos registros de um
-- lote revertido, liberando a chave para o reenvio corrigido sem apagar nada (auditavel).
DO $$
BEGIN
    IF current_schema() = 'pec' THEN
        GRANT UPDATE (id_externo) ON pessoa, atendimento TO v2_importador;
    END IF;
END $$;
