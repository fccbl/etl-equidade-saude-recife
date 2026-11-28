# Relatório SBC (Machine Learning I e Projeto 3)

Artigo no formato SBC (A4, coluna única, Times 12, margens 3,5/2,5/3,0 cm, sem cabeçalho nem número de página):

- `EquiDados_Relatorio_SBC.pdf`: versão para entregar (21 páginas, 12 figuras e 8 tabelas).
- `EquiDados_Relatorio_SBC.docx`: a mesma versão, editável. **O DOCX não foi aberto no Word**: confira a paginação ao abrir.
- `figuras/`: extraídas dos notebooks executados (`notebooks/01_eda.ipynb` e `02_modelagem.ipynb`).

## O que completar antes de entregar
1. **Autores e e-mails** na primeira página, lidos da página Equipe do Google Sites. O site mostra "Anna Clara F." só com a inicial do sobrenome: complete em `scripts/relatorio_sbc/conteudo.py` (`AUTORES`, `EMAILS`) e rode o gerador, ou edite o DOCX.
2. **Conferir o template.** As medidas seguem o texto do template SBC que veio no enunciado (Times 12, título 16, seções 13, legendas Helvetica 10, resumo recuado 0,8 cm). Se o professor exigir o arquivo `.doc`/`.tex` oficial, cole o conteúdo no template dele.
3. **Conferir as referências.** As que mais pesam foram verificadas na web (MLflow, Obermeyer, Cerqueira, Bergstra, Portarias 992/2009 e 2.836/2011). Os **autores** de Souza, Araújo e Silva Filho (2024) vieram da lista de referências de outro artigo, e não da página do próprio artigo: confirme em https://www.scielo.br/j/csc/a/Ltrw8MwFtyc57P5RGPSH6XN/. As demais (Breiman, Freund e Schapire, Friedman, Efron, Wilson, Brier, Fawcett, Saito, Kaufman, Merkel, Pedregosa, Spizzirri etc.) são clássicas, mas confira volumes e páginas.
4. **Números.** O texto cita resultados de `data/ml/resultados/`; o teste `tests/test_relatorio.py` falha se o texto e os CSVs divergirem. Se regerar os dados (`python -m src.ml.exportar_dataset` e `python -m src.ml.exportar_resultados`), reexecute os notebooks e o gerador.

## Regenerar
```powershell
pip install -r requirements-relatorio.txt
python -m scripts.relatorio_sbc.gerar
```
