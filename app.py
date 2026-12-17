from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st

from classificar_itens import (REGRAS, carregar_instrucoes, classificar_itens,
                               preparar_dados)

PASTA = Path(__file__).parent


def to_excel(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Sheet1')
    return output.getvalue()


def reais(valor):
    return f'R$ {valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def main():
    st.title("Classificação de Itens para ME/EPP e Ampla Concorrência")

    ano = st.radio(
        "Qual versão da regra vai usar?", list(REGRAS), index=None, horizontal=True,
        format_func=lambda a: f"{a} (LC 123/2006)" if a == 2026 else f"{a} (LC 238/2026)")

    if ano:
        regra = REGRAS[ano]
        teto = regra['teto']
        if regra['editavel']:
            teto = st.number_input(
                "Valor do art. 75, I, da Lei 14.133/2021 (R$)",
                min_value=0.01, value=teto, step=0.01, format="%.2f")
            st.warning(
                "O valor inicial, R$ 130.984,20, é o de 2026 (Decreto 12.807/2025). "
                "Confira no PNCP o valor atualizado para 2027 e ajuste o campo.")
        st.info(f"Itens de até {reais(teto)}: exclusivos para ME/EPP. "
                f"Acima disso: cota de até 25%, limitada a {reais(teto)}.")

        uploaded_file = st.file_uploader("Selecione o arquivo Excel", type=["xlsx"])
        if uploaded_file:
            try:
                df = preparar_dados(pd.read_excel(uploaded_file))
            except ValueError as erro:
                st.error(str(erro))
            else:
                resultado = classificar_itens(df, teto)
                # texto na tela para não misturar tipos; o Excel mantém números
                st.dataframe(resultado.astype(str), hide_index=True)
                st.download_button(
                    label=f"Baixar planilha classificada ({ano})",
                    data=to_excel(resultado),
                    file_name=f"planilha_classificada_{ano}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    st.header("O que é a ferramenta e como usar")
    st.download_button("Baixar planilha modelo",
                       data=(PASTA / 'Planilha_Exemplo.xlsx').read_bytes(),
                       file_name="Planilha_Exemplo.xlsx")
    st.text(carregar_instrucoes(PASTA / 'como_usar.txt'))


if __name__ == '__main__':
    main()
