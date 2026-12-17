import math
import unicodedata

import pandas as pd

COLUNAS = ['N', 'DESCRIÇÃO', 'UNIDADE FORNECIMENTO', 'QUANTIDADE', 'VALOR ESTIMADO']

# ---------------------------------------------------------------------------
# REGRAS POR ANO
# 2026: LC 123/2006, art. 48, I, redação da LC 147/2014 -> R$ 80.000,00 (fixo).
# 2027: LC 123/2006, art. 48, I, redação da LC 238/2026 (efeitos em 1º/01/2027)
#       -> valor do art. 75, caput, I, da Lei 14.133/2021, atualizado todo ano
#       (art. 182). R$ 130.984,20 é o valor do Decreto 12.807/2025, vigente em
#       2026. Quando sair o ato com os valores de 2027, troque o 'teto' aqui.
# ---------------------------------------------------------------------------
REGRAS = {
    2026: {'teto': 80000.00, 'editavel': False},
    2027: {'teto': 130984.20, 'editavel': True},
}

PERCENTUAL_COTA = 0.25
EXCLUSIVO = 'Exclusivo para ME/EPP'
AMPLA = 'Ampla concorrência'
TEXTO_COTA = (" - Respeitando o limite de até 25% em cumprimento à LEI COMPLEMENTAR "
              "Nº 123, DE 14 DE DEZEMBRO DE 2006")


def classificar_itens(df, teto=REGRAS[2026]['teto']):
    """Classifica os itens conforme o art. 48, I e III, da LC 123/2006.

    - valor do item <= teto: item inteiro exclusivo para ME/EPP;
    - valor do item > teto: cota de até 25% para ME/EPP, também limitada ao teto,
      e o restante para ampla concorrência.
    """
    nova_tabela = []

    for _, row in df.iterrows():
        valor = row['VALOR ESTIMADO']
        quantidade = row['QUANTIDADE']

        if valor <= teto:
            item = row.copy()
            item['CLASSIFICAÇÃO'] = EXCLUSIVO
            nova_tabela.append(item)
            continue

        # Maior quantidade inteira que respeita os 25% e o teto. O 1e-9 evita que o
        # arredondamento binário tire uma unidade da cota (ex.: 93,99999 -> 94).
        limite = min(quantidade * PERCENTUAL_COTA, quantidade * teto / valor)
        qtd_cota = math.floor(limite + 1e-9)
        valor_cota = round(valor / quantidade * qtd_cota, 2)

        ampla = row.copy()
        ampla['QUANTIDADE'] = quantidade - qtd_cota
        ampla['VALOR ESTIMADO'] = round(valor - valor_cota, 2)
        ampla['CLASSIFICAÇÃO'] = AMPLA
        nova_tabela.append(ampla)

        if qtd_cota > 0:
            cota = row.copy()
            cota['DESCRIÇÃO'] = str(cota['DESCRIÇÃO']) + TEXTO_COTA
            cota['QUANTIDADE'] = qtd_cota
            cota['VALOR ESTIMADO'] = valor_cota
            cota['CLASSIFICAÇÃO'] = EXCLUSIVO
            nova_tabela.append(cota)

    return pd.DataFrame(nova_tabela)


def _normalizar(texto):
    texto = unicodedata.normalize('NFD', str(texto))
    texto = ''.join(c for c in texto if unicodedata.category(c) != 'Mn')
    return ' '.join(texto.upper().split())


def _numero(valor):
    """Aceita número do Excel ou texto no formato brasileiro (R$ 1.234,56)."""
    if isinstance(valor, str):
        texto = valor.replace('R$', '').replace('\xa0', '').replace(' ', '')
        if ',' in texto:
            texto = texto.replace('.', '').replace(',', '.')
        try:
            return float(texto)
        except ValueError:
            return float('nan')
    return valor


def preparar_dados(df):
    """Confere colunas e valores. Levanta ValueError com mensagem para o usuário."""
    padrao = {_normalizar(c): c for c in COLUNAS}
    df = df.rename(columns={c: padrao.get(_normalizar(c), c) for c in df.columns})
    faltando = [c for c in COLUNAS if c not in df.columns]
    if faltando:
        raise ValueError('Faltam colunas na planilha: ' + ', '.join(faltando))

    df = df.dropna(how='all').copy()
    if df.empty:
        raise ValueError('A planilha não tem itens.')
    for coluna in ('QUANTIDADE', 'VALOR ESTIMADO'):
        df[coluna] = pd.to_numeric(df[coluna].map(_numero), errors='coerce')
        ruins = df.index[~(df[coluna] > 0)]
        if len(ruins):
            linhas = ', '.join(str(i + 2) for i in ruins[:10])
            raise ValueError(f'{coluna} vazia ou inválida na(s) linha(s) {linhas} da planilha.')
    # object: permite gravar inteiro na cota sem aviso de tipo
    return df.astype(object)


def carregar_instrucoes(arquivo_txt):
    with open(arquivo_txt, 'r', encoding='utf-8') as arquivo:
        return arquivo.read()
