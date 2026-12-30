from datetime import datetime

from bases import bases
from base_dp import base_dp
from microdado import microdado
from const import mes, ano


def main():
    df, ocor, qualif, qualif_oco, armas = bases(mes, ano)
    if df is None:
        print(f"nada a incluir - {datetime.now()}")
        return

    microdado(df, ocor, qualif_oco, mes, ano)
    base_dp(df, ocor, qualif, qualif_oco, armas, mes, ano)

    if datetime.now().day == 1:
        df, ocor, qualif, qualif_oco, armas = bases(
            12 if mes == 1 else mes - 1, ano - 1 if mes == 1 else ano
        )
        microdado(
            df,
            ocor,
            qualif_oco,
            12 if mes == 1 else mes - 1,
            ano - 1 if mes == 1 else ano,
        )
        base_dp(
            df,
            ocor,
            qualif,
            qualif_oco,
            armas,
            12 if mes == 1 else mes - 1,
            ano - 1 if mes == 1 else ano,
        )

    print(f"dw atualizado - {datetime.now()}")


if __name__ == "__main__":
    main()
