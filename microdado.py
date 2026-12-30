import pandas as pd
import warnings


from const import ordem_micro, con_dw
from function import faixa, sim, sql

warnings.filterwarnings("ignore")


def microdado(df, ocor, qualif_oco, mes, ano):

    casos = ocor[ocor["contagem"] == "Caso"]
    microdado = casos[
        [
            "procnumero",
            "etit",
            "procdata",
            "datahorafato",
            "cisp",
            "aisp",
            "risp",
            "delito_do",
            "localfato",
            "endfato_uf",
            "munic",
        ]
    ]
    vit = qualif_oco[qualif_oco["tpevdescricao"].isin(["Vítima", "Opositor"])]
    vit = pd.merge(
        vit,
        df[["chave", "cisp", "aisp", "risp", "procnumero", "procdata"]],
        on="chave",
        how="left",
    )
    vit = pd.merge(
        vit,
        ocor[ocor["contagem"] == "Vítima"][
            [
                "chave",
                "ocorid",
                "munic",
                "etit",
                "datahorafato",
                "delito_do",
                "localfato",
                "endfato_uf",
            ]
        ],
        on=["chave", "ocorid"],
        how="inner",
    )

    vit = vit[
        [
            "procnumero",
            "etit",
            "procdata",
            "datahorafato",
            "cisp",
            "aisp",
            "risp",
            "delito_do",
            "localfato",
            "endfato_uf",
            "munic",
        ]
    ]

    microdado = pd.concat([microdado, vit], axis=0)
    microdado = microdado[microdado["endfato_uf"] == "RJ"]

    microdado[["datf", "hora"]] = microdado["datahorafato"].str.split(" ", expand=True)
    microdado["datf"] = pd.to_datetime(
        microdado["datf"], format="%d/%m/%Y", errors="coerce"
    )
    microdado["hora"] = pd.to_datetime(
        microdado["hora"], format="%H:%M:%S", errors="coerce"
    )

    microdado["ano"] = ano
    microdado["mes"] = mes
    microdado["fhora"] = microdado["hora"].dt.hour
    microdado["fmes"] = microdado["datf"].dt.month
    microdado["fdiasem"] = microdado["datf"].dt.weekday + 2
    microdado["fdiasem"] = microdado["fdiasem"].replace({8: 1})
    microdado["fase"] = 1
    microdado["ffaixa"] = microdado["fhora"].apply(faixa)
    microdado["sim"] = microdado["delito_do"].apply(sim)

    microdado.rename(columns={"munic": "codmunibge"}, inplace=True)
    microdado["localfato"] = microdado["localfato"].str.lower()
    microdado["procdata"] = microdado["procdata"].dt.date
    microdado.rename(
        columns={
            "procdata": "datc",
            "localfato": "locf_recode",
            "procnumero": "rgocronu",
        },
        inplace=True,
    )
    microdado = microdado[ordem_micro]
    microdado = microdado[microdado["delito_do"].notna()]

    sql(f"DELETE FROM bronze.microdado_do WHERE ano={ano} and mes={mes}", con_dw)
    microdado.to_sql(
        name="microdado_do",
        schema="bronze",
        if_exists="append",
        con=con_dw,
        index=False,
    )
    print("microdado_do ok")
