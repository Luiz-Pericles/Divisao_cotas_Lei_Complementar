# Divisão de itens de licitação em cotas ME/EPP

Classifica os itens de uma licitação conforme o art. 48, I e III, da Lei Complementar nº 123/2006, com duas versões da regra:

| Versão | Item exclusivo para ME/EPP | Fundamento |
|---|---|---|
| 2026 | até R$ 80.000,00 | LC 123/2006, art. 48, I (redação da LC 147/2014) |
| 2027 | até o valor do art. 75, *caput*, I, da Lei 14.133/2021, atualizado | LC 123/2006, art. 48, I (redação da LC 238/2026, efeitos em 1º/01/2027) |

Acima do teto, o item é dividido: cota de até 25% para ME/EPP e o restante para ampla concorrência. A ferramenta também limita o valor da cota ao teto da versão escolhida.

## Atualizar o teto de 2027

O valor inicial da versão 2027 é R$ 130.984,20 (Decreto 12.807/2025, vigente em 2026). Quando sair a atualização, troque em dois lugares: `REGRAS`, em `classificar_itens.py`, e `REGRAS`, em `index.html`.

## Versão web (GitHub Pages)

`index.html` e `xlsx.full.min.js` rodam inteiros no navegador; a planilha não é enviada a nenhum servidor. Para publicar: Settings > Pages > Deploy from a branch > `main` / `(root)` > Save.

## Versão Streamlit

    pip install -r requirements.txt
    streamlit run app.py
