import pandas as pd
import unicodedata
from sqlalchemy import text
import numpy as np


def sql(query, con):
    with con.begin() as conn:
        conn.execute(text(query))


def idade(db, ocor, df):
    # calculo de idade
    db = pd.merge(db, ocor[["chave", "datahorafato"]], on="chave", how="left")
    db["datahorafato"] = db["datahorafato"].str[
        :10
    ]  # tirar a hora, tem data que não tem hora
    db["datahorafato"] = pd.to_datetime(
        db["datahorafato"], format="%d/%m/%Y", errors="coerce"
    )  # formatação
    db["qlfcdatanascimento"] = pd.to_datetime(db["qlfcdatanascimento"], errors="coerce")
    db["idade"] = db.apply(
        lambda row: (
            row["datahorafato"].year
            - row["qlfcdatanascimento"].year
            - (
                (row["datahorafato"].month, row["datahorafato"].day)
                < (row["qlfcdatanascimento"].month, row["qlfcdatanascimento"].day)
            )
        ),
        axis=1,
    )
    db = db.drop_duplicates("qlfcoriginalid")
    db = pd.merge(db, df[["chave", "cisp"]], on="chave", how="left")

    return db


# Função para remover acentos dos nomes das colunas
def remover_acentos(texto):
    return "".join(
        c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c)
    )


# criar faixa de horário do microdado
def faixa(x):
    if x in [0, 1, 2, 3, 4, 5]:
        return 1
    elif x in [6, 7, 8, 9, 10, 11]:
        return 2
    elif x in [12, 13, 14, 15, 16, 17]:
        return 3
    elif x in [18, 19, 20, 21, 22, 23]:
        return 4
    else:
        return np.nan


# cria variável do sim do microdado
def sim(x):
    if x in [1, 2, 3, 34]:
        return 1
    elif x in [15, 16, 19]:
        return 2
    elif x == 13:
        return 3
    elif x == 14:
        return 4
    else:
        return np.nan


def cisp_com_muns(df):
    df.loc[
        (df["cisp"].eq(96))
        & df["endfato_municipio"].str.upper().str.contains("PATY", case=False),
        "munic",
    ] = 3303856
    df.loc[
        (df["cisp"].eq(96))
        & df["endfato_municipio"].str.upper().str.contains("PATI", case=False),
        "munic",
    ] = 3303856
    df.loc[
        (df["cisp"].eq(100))
        & df["endfato_municipio"].str.upper().str.contains("QUAT", case=False),
        "munic",
    ] = 3304128
    df.loc[
        (df["cisp"].eq(108))
        & df["endfato_municipio"].str.upper().str.contains("GASPA", case=False),
        "munic",
    ] = 3300951
    df.loc[
        (df["cisp"].eq(108))
        & df["endfato_municipio"].str.upper().str.contains("AREAL", case=False),
        "munic",
    ] = 3300225
    df.loc[
        (df["cisp"].eq(130))
        & df["endfato_municipio"].str.upper().str.contains("CARAPE", case=False),
        "munic",
    ] = 3300936
    df.loc[
        (df["cisp"].eq(136))
        & df["endfato_municipio"].str.upper().str.contains("APERIB", case=False),
        "munic",
    ] = 3300159
    df.loc[
        (df["cisp"].eq(140))
        & df["endfato_municipio"].str.upper().str.contains("VARRE", case=False),
        "munic",
    ] = 3306156
    df.loc[
        (df["cisp"].eq(143))
        & df["endfato_municipio"].str.upper().str.contains("UBA", case=False),
        "munic",
    ] = 3305133
    df.loc[
        (df["cisp"].eq(148))
        & df["endfato_municipio"].str.upper().str.contains("ITALVA", case=False),
        "munic",
    ] = 3302056
    df.loc[
        (df["cisp"].eq(154))
        & df["endfato_municipio"].str.upper().str.contains("MACUCO", case=False),
        "munic",
    ] = 3302452


def cisp_com_muns_ant(df):
    df.loc[
        (df["cisp"].eq(55))
        & df["endfato_municipio"].str.upper().str.contains("JAPER", case=False)
        & (df["procdata"] <= pd.Timestamp(2004, 1, 1, tz="America/Sao_Paulo")),
        "munic",
    ] = 3302270
    df.loc[
        (df["cisp"].eq(65))
        & df["endfato_municipio"].str.upper().str.contains("GUAPIMI", case=False)
        & (df["procdata"] <= pd.Timestamp(2011, 1, 1, tz="America/Sao_Paulo")),
        "munic",
    ] = 3301850
    df.loc[
        (df["cisp"].eq(71))
        & df["endfato_municipio"].str.upper().str.contains("TANGU", case=False)
        & (df["procdata"] <= pd.Timestamp(2011, 1, 1, tz="America/Sao_Paulo")),
        "munic",
    ] = 3305752
    df.loc[
        (df["cisp"].eq(94))
        & df["endfato_municipio"].str.upper().str.contains("PINHERA", case=False)
        & (df["procdata"] <= pd.Timestamp(2004, 1, 1, tz="America/Sao_Paulo")),
        "munic",
    ] = 3303955
    df.loc[
        (df["cisp"].eq(123))
        & df["endfato_municipio"].str.upper().str.contains("QUISSAM", case=False)
        & (df["procdata"] <= pd.Timestamp(2008, 6, 1, tz="America/Sao_Paulo")),
        "munic",
    ] = 3304151
    df.loc[
        (df["cisp"].eq(123))
        & df["endfato_municipio"].str.upper().str.contains("CARAPEB", case=False)
        & (df["procdata"] <= pd.Timestamp(2008, 6, 1, tz="America/Sao_Paulo")),
        "munic",
    ] = 3300936
    df.loc[
        (df["cisp"].eq(126))
        & df["endfato_municipio"].str.upper().str.contains("ARRAIA", case=False)
        & (df["procdata"] <= pd.Timestamp(2011, 1, 1, tz="America/Sao_Paulo")),
        "munic",
    ] = 3300258
    df.loc[
        (df["cisp"].eq(146))
        & df["endfato_municipio"].str.upper().str.contains("ITABAPO", case=False)
        & (df["procdata"] <= pd.Timestamp(2003, 8, 1, tz="America/Sao_Paulo")),
        "munic",
    ] = 3300605
    df.loc[
        (df["cisp"].eq(143))
        & df["endfato_municipio"].str.upper().str.contains("CARDOSO MOR", case=False)
        & (df["procdata"] <= pd.Timestamp(2010, 8, 1, tz="America/Sao_Paulo")),
        "munic",
    ] = 3301157
    df.loc[
        (df["cisp"].eq(143))
        & df["endfato_municipio"].str.upper().str.contains("ITALV", case=False)
        & (df["procdata"] <= pd.Timestamp(2010, 8, 1, tz="America/Sao_Paulo")),
        "munic",
    ] = 3302056
