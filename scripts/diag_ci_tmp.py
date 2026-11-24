import pandas as pd
from sqlalchemy import create_engine, text
from src.core.config import database_url
from src.mock_service.validacao import preparar_da_view, validar
e = create_engine(database_url())
with e.connect() as c:
    print("schemas:", [r[0] for r in c.execute(text("select nspname from pg_namespace where nspname !~ '^(pg_|information)' order by 1"))])
    print("migracoes:", c.execute(text("select count(distinct versao) from app.schema_migracoes")).scalar(),
          c.execute(text("select max(versao) from app.schema_migracoes")).scalar())
    print("meta:", c.execute(text("select fonte, versao_parametros, semente, cenario from app.fonte_metadados order by 1")).fetchall())
    v = pd.read_sql(text("select * from mock.v_atendimentos"), c)
d = v[v.deficiencia_tipo.notna() & (v.idade >= 2)]
print("atendimentos", len(v), "idade media 2+", round(d.idade.mean(), 2), "def obs", round((d.deficiencia_tipo != "Nenhuma").mean(), 4))
t, g = validar(preparar_da_view(v))
print(len(t), "testes; fora tol", int((~t.dentro_tolerancia).sum()))
print(t[~t.dentro_tolerancia][["variavel", "categoria", "referencia", "estimativa", "n", "p_valor"]].to_string())
print(g[["variavel", "p_valor"]].to_string())
