import pandas as pd

from function import cisp_com_muns, cisp_com_muns_ant
from const import (
    SCHEMA_API,
    con,
    situ_ex,
    AREAS,
    DSCR_ETIT,
    LISTA_ETIT,
    CISP_MUN,
    origemrodescr,
)


def bases(mes, ano):
    # TABELA PROCEDIMENTO
    df = pd.read_sql_query(
        f"SELECT * FROM {SCHEMA_API}.procedimento WHERE (EXTRACT(MONTH FROM procdata) = {mes} and EXTRACT(YEAR FROM procdata) = {ano})",
        con,
    )
    if df.shape[0] == 0:
        return None, None, None, None, None

    df["procdata"] = pd.to_datetime(df["procdata"]).dt.tz_convert("America/Sao_Paulo")
    df = df.sort_values("datahora_ro").drop_duplicates("procnumero", keep="last")
    df = df[~df.situ.isin(situ_ex)]
    df = df[~df.origemrodescr.isin(origemrodescr)]
    df = df[df.desmembrado_de == " "]
    df = df[df.reautuacao == " "]
    df.situ = df.situ.str.lower()

    df["cisp"] = df["dpcirc"].str[:3]
    df["cisp"].replace({"045": "022"}, inplace=True)
    df = df.query(" cisp != 'Un.' ")
    df = df[df["cisp"].notna()]
    df.cisp = df.cisp.astype(int)
    df["aisp"] = df["cisp"].map(dict(zip(AREAS["cisp"], AREAS["aisp"]))).astype(int)
    df["risp"] = df["cisp"].map(dict(zip(AREAS["cisp"], AREAS["risp"]))).astype(int)

    # TABELA OCORRENCIAS

    ocor = pd.read_sql_query(
        f"SELECT * FROM {SCHEMA_API}.ocorrencias WHERE chave in {tuple(df['chave'])}", con
    )
    ocor["tpdldescricao"] = (
        ocor["tpdldescricao"].str.lower().replace(r"\s+", " ", regex=True).str.strip()
    )
    ocor["etit"] = ocor["tpdldescricao"].map(DSCR_ETIT)
    ocor["delito_do"] = ocor["etit"].map(
        dict(zip(LISTA_ETIT["etit"], LISTA_ETIT["delito_do"]))
    )
    # ocor = ocor[ocor['endfato_uf']=="RJ"]#
    ocor = pd.merge(ocor, LISTA_ETIT[["etit", "contagem"]], on="etit", how="left")
    ocor = pd.merge(
        ocor,
        df[["chave", "cisp", "aisp", "risp", "procnumero", "procdata"]],
        on="chave",
        how="left",
    )
    ocor["munic"] = ocor["cisp"].map(CISP_MUN)  #

    cisp_com_muns(ocor)
    cisp_com_muns_ant(ocor)
    # TABELA QUALIFICADO OCORRENCIAS
    qualif_oco = pd.read_sql_query(
        f"SELECT * FROM {SCHEMA_API}.qualificadoocorrencias WHERE chave in {tuple(df['chave'])}",
        con,
    )

    # TABELA QUALIFICADOS
    qualif = pd.read_sql_query(
        f"SELECT * FROM {SCHEMA_API}.qualificados where chave in {tuple(df['chave'])}", con
    )

    # TABELA ARMAS
    armas = pd.read_sql_query(
        f"SELECT * FROM {SCHEMA_API}.armas where chave in {tuple(df['chave'])}", con
    )

    return df, ocor, qualif, qualif_oco, armas
