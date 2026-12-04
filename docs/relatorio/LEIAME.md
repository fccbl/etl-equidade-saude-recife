# Relatório SBC (Machine Learning I e Projeto 3)

Artigo no formato SBC (A4, coluna única, Times 12, margens 3,5/2,5/3,0 cm, sem cabeçalho nem número de página):

- `EquiDados_Relatorio_SBC.pdf`: versão para entregar (23 páginas, 12 figuras e 9 tabelas). O Apêndice A (Tabela 9) liga cada requisito da especificação de Machine Learning I ao ponto do trabalho em que é atendido.
- `EquiDados_Relatorio_SBC.docx`: a mesma versão, editável. **O DOCX não foi aberto no Word**: confira a paginação ao abrir.
- `figuras/`: extraídas dos notebooks executados (`ml/notebooks/01_eda.ipynb` e `02_modelagem.ipynb`).

## O que completar antes de entregar
1. **Autores** na primeira página: Anna Clara F., Fabiana Lima, José Bruno, Felipe Saraiva e Rodrigo Aguiar, só pelos nomes, sem e-mails (decisão do grupo). Lucas e Pedro, de Cloud e Infraestrutura, aparecem no README e no site, não no artigo de ML. "Anna Clara F." fica abreviado por decisão do grupo.
2. **Conferir o template.** As medidas seguem o texto do template SBC que veio no enunciado (Times 12, título 16, seções 13, legendas Helvetica 10, resumo recuado 0,8 cm). Se o professor exigir o arquivo `.doc`/`.tex` oficial, cole o conteúdo no template dele.
3. **Conferir as referências.** As que mais pesam foram verificadas na web (MLflow, Obermeyer, Cerqueira, Bergstra, Portarias 992/2009 e 2.836/2011). Souza, Araújo e Silva Filho (2024) foi conferida na página do artigo em 28/11/2026 (autores, título, volume 29 n. 3, DOI 10.1590/1413-81232024293.05092023). As demais (Breiman, Freund e Schapire, Friedman, Efron, Wilson, Brier, Fawcett, Saito, Kaufman, Merkel, Pedregosa, Spizzirri etc.) são clássicas, mas confira volumes e páginas.
4. **Números.** O texto cita resultados de `ml/data/resultados/`; o teste `tests/test_relatorio.py` falha se o texto e os CSVs divergirem. Se regerar os dados (`python -m ml.exportar_dataset` e `python -m ml.exportar_resultados`), reexecute os notebooks e o gerador.

## Regenerar
```powershell
pip install -r requirements-relatorio.txt
python -m scripts.relatorio_sbc.gerar
```
