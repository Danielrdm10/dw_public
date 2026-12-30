import pandas as pd
import warnings


from function import remover_acentos, idade, sql
from const import (
    DELITO_DO,
    roubo_outros,
    ordem,
    total_ft,
    total_rb,
    furto_outros,
    posse_dr,
    traf_dr,
    con_dw,
)

warnings.filterwarnings("ignore")


def base_dp(df, ocor, qualif, qualif_oco, armas, mes, ano):
    # deli por casos
    casos = ocor[ocor["contagem"] == "Caso"].pivot_table(
        index=["cisp", "aisp", "risp", "munic"], columns="delito_do", aggfunc="size"
    )
    # deli por vitimas
    vitimas = qualif_oco[
        qualif_oco["ocorid"].isin(ocor[ocor["contagem"] == "Vítima"]["ocorid"])
    ]
    vitimas = vitimas[vitimas["tpevdescricao"].isin(["Vítima", "Opositor"])]
    vitimas = pd.merge(
        vitimas,
        ocor[["ocorid", "etit", "delito_do", "cisp", "aisp", "risp", "munic"]],
        how="left",
    )
    vitimas = vitimas.pivot_table(
        index=["cisp", "aisp", "risp", "munic"], columns="delito_do", aggfunc="size"
    )

    base_dp = pd.concat([vitimas, casos], axis=1)
    base_dp.columns = base_dp.columns.map(DELITO_DO).str.lower()
    base_dp.reset_index(inplace=True)

    #######apf_aaapai
    apf_aaapai = tuple(
        df[
            (df["situ"].str.contains("flagrante", case=False))
            | (df["situ"].str.contains("aaapai", case=False))
        ]["chave"]
    )
    apf_aaapai = qualif_oco[qualif_oco["chave"].isin(apf_aaapai)]

    qlfcoriginalid_apf = apf_aaapai[apf_aaapai["tpevdescricao"] == "Autor"][
        "qlfcoriginalid"
    ]
    qlfcoriginalid_aaapai = apf_aaapai[
        apf_aaapai["tpevdescricao"] == "Adolescente Infrator"
    ]["qlfcoriginalid"]

    apf = qualif[qualif["qlfcoriginalid"].isin(qlfcoriginalid_apf)]
    aaapai = qualif[qualif["qlfcoriginalid"].isin(qlfcoriginalid_aaapai)]

    apf = idade(apf, ocor, df)
    apf = apf[apf["idade"] >= 18].groupby("cisp").size()
    apf.name = "apf"
    aaapai = idade(aaapai, ocor, df)
    aaapai = aaapai[aaapai["idade"] < 18].groupby("cisp").size()
    aaapai.name = "aaapai"

    base_dp = pd.merge(base_dp, apf, left_on="cisp", right_on=apf.index, how="left")
    base_dp = pd.merge(
        base_dp, aaapai, left_on="cisp", right_on=aaapai.index, how="left"
    )

    ####CMP
    cmp = tuple(
        ocor[
            ocor["etit"].isin(
                [742, 768, 769, 771, 772, 773, 774, 778, 806, 664, 1177, 762]
            )
        ]["chave"]
    )
    cmp = qualif_oco[qualif_oco["chave"].isin(cmp)]
    cmp = cmp[(cmp["tpevdescricao"].isin(["Autor", "Adolescente Infrator"]))]
    cmp = pd.merge(
        cmp,
        ocor[["chave", "ocorid", "etit", "cisp"]],
        on=["chave", "ocorid"],
        how="left",
    )
    cmp = (
        cmp[
            (
                (cmp["etit"].isin([742, 768, 769, 771, 772, 773, 774, 778, 806]))
                & (cmp["idade"] >= 18)
            )
            | ((cmp["etit"].isin([664, 1177, 762])) & (cmp["idade"] >= 21))
            | (cmp["idade"].isna())
        ]
        .groupby("cisp")
        .size()
    )
    cmp.name = "cmp"

    base_dp = pd.merge(base_dp, cmp, left_on="cisp", right_on=cmp.index, how="left")

    ####CMBA
    cmba = tuple(
        ocor[
            ocor["etit"].isin(
                [742, 768, 769, 771, 772, 773, 774, 778, 806, 664, 1177, 762]
            )
        ]["chave"]
    )
    cmba = qualif_oco[qualif_oco["chave"].isin(cmba)]
    cmba = cmba[(cmba["tpevdescricao"].isin(["Autor", "Adolescente Infrator"]))]
    cmba = pd.merge(
        cmba,
        ocor[["chave", "ocorid", "etit", "cisp"]],
        on=["chave", "ocorid"],
        how="left",
    )
    cmba = (
        cmba[
            (
                (cmba["etit"].isin([742, 768, 769, 771, 772, 773, 774, 778, 806]))
                & (cmba["idade"] >= 12)
                & (cmba["idade"] < 18)
            )
            | (
                (cmba["etit"].isin([664, 1177, 762]))
                & (cmba["idade"] >= 12)
                & (cmba["idade"] < 21)
            )
            | (cmba["idade"].isna())
        ]
        .groupby("cisp")
        .size()
    )
    cmba.name = "cmba"

    base_dp = pd.merge(base_dp, cmba, left_on="cisp", right_on=cmba.index, how="left")

    #####armas
    armas = pd.merge(armas, df[["chave", "cisp"]], on="chave", how="left")
    armas = (
        armas[
            (armas["tipo_bem"] == "Arma de Fogo")
            & (armas["patrimoniada"].isin(["Não Identificada", "Não Patrimoniada"]))
        ]
        .groupby("cisp")
        .size()
    )
    armas.name = "armas_apreendidas"
    base_dp = pd.merge(base_dp, armas, left_on="cisp", right_on=armas.index, how="left")
    base_dp.rename(columns={"munic": "mcirc"}, inplace=True)

    for col in ordem:
        if col not in base_dp.columns:
            base_dp[col] = 0

    base_dp["mes"] = mes
    base_dp["ano"] = ano
    base_dp["letalidade violenta"] = base_dp[
        [
            "homicídio doloso",
            "lesão corporal seguida de morte",
            "latrocínio (roubo seguido de morte)",
            "morte por intervenção de agente do estado",
        ]
    ].sum(axis=1)
    base_dp["roubo de rua"] = base_dp[
        ["roubo a transeunte", "roubo em coletivo", "roubo de aparelho celular"]
    ].sum(axis=1)
    base_dp["cvli"] = base_dp[
        [
            "homicídio doloso",
            "lesão corporal seguida de morte",
            "latrocínio (roubo seguido de morte)",
        ]
    ].sum(axis=1)
    base_dp["fase"] = 1
    base_dp["total_roubos"] = base_dp["cisp"].map(
        ocor[ocor["etit"].isin(total_rb)].groupby("cisp").size()
    )
    base_dp["outros roubos"] = base_dp["cisp"].map(
        ocor[ocor["etit"].isin(roubo_outros)].groupby("cisp").size()
    )
    base_dp["outros furtos"] = base_dp["cisp"].map(
        ocor[ocor["etit"].isin(furto_outros)].groupby("cisp").size()
    )
    base_dp["total_furtos"] = (
        base_dp["cisp"]
        .map(ocor[ocor["etit"].isin(total_ft)].groupby("cisp").size())
        .fillna(0)
    )
    base_dp["posse_drogas"] = (
        base_dp["cisp"]
        .map(ocor[ocor["etit"].isin(posse_dr)].groupby("cisp").size())
        .fillna(0)
    )
    base_dp["tráfico_drogas"] = (
        base_dp["cisp"]
        .map(ocor[ocor["etit"].isin(traf_dr)].groupby("cisp").size())
        .fillna(0)
    )
    base_dp["apreensao_drogas_sem_autor"] = (
        base_dp["cisp"].map(ocor[ocor["etit"] == 905].groupby("cisp").size()).fillna(0)
    )
    base_dp["registro_ocorrencias"] = (
        base_dp["cisp"].map(df.groupby("cisp").size()).fillna(0)
    )
    base_dp = base_dp[ordem]
    base_dp.columns = base_dp.columns.str.replace(" ", "_")

    base_dp.fillna(0, inplace=True)

    base_dp.columns = [remover_acentos(col) for col in base_dp.columns]

    for i in base_dp.columns:
        if base_dp[i].dtype == "float64":
            base_dp[i] = base_dp[i].astype(int)

    base_dp.rename(
        columns={
            "extorsao_com_momentanea_privacao_da_liberdade_(sequestro_relampago)": "sequestro_relampago",
            "extorsao_mediante_sequestro_(sequestro_classico)": "sequestro",
            "latrocinio_(roubo_seguido_de_morte)": "latrocinio",
            "morte_por_intervencao_de_agente_do_estado": "miae",
            "roubo_apos_saque_em_instituicao_financeira": "roubo_apos_saque",
            "roubo_com_conducao_da_vitima_para_saque_em_instituicao_financeira": "roubo_para_saque",
        },
        inplace=True,
    )

    sql(f"DELETE FROM bronze.base_dp WHERE ano={ano} and mes={mes}", con_dw)
    base_dp.to_sql(
        name="base_dp", schema="bronze", if_exists="append", con=con_dw, index=False
    )

    print("base_dp ok")
