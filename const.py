from datetime import datetime
import psycopg2
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_NAME_API = os.getenv("DB_NAME_API")
DB_NAME_DW = os.getenv("DB_NAME_DW")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_PORT = os.getenv("DB_PORT")
SCHEMA_API = os.getenv("SCHEMA_API", "origem")

con = psycopg2.connect(
    host=DB_HOST, database=DB_NAME_API, user=DB_USER, password=DB_PASS
)

con_dw = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME_DW}"
)

mes, ano = datetime.now().month, datetime.now().year

MUN = (
    pd.read_sql_query("SELECT * FROM tbls_aux.cod_mun", con_dw)
    .set_index("cod_munic")
    .to_dict()["munic"]
)
FMUN = {v.lower(): k for k, v in MUN.items()}

DELITO_DO = (
    pd.read_sql_query("SELECT * FROM tbls_aux.delito_do", con_dw)
    .set_index("delito_do")
    .to_dict()["dscr"]
)
LISTA_ETIT = pd.read_sql_query("SELECT * FROM tbls_aux.lista_etit", con_dw)
LISTA_ETIT["dscr"] = LISTA_ETIT["dscr"].str.lower()
DSCR_ETIT = LISTA_ETIT.set_index("dscr").to_dict()["etit"]
AREAS = pd.read_sql_query("SELECT * FROM tbls_aux.areas", con_dw)

CISP_MUN = pd.read_sql_query("SELECT * FROM tbls_aux.cisp_mun", con_dw)
CISP_MUN = CISP_MUN.set_index("cisp").to_dict()["cod_mun"]

total_rb = [
    91,
    93,
    105,
    106,
    107,
    108,
    109,
    112,
    113,
    114,
    115,
    122,
    136,
    138,
    142,
    144,
    158,
    307,
    394,
    395,
    412,
    417,
    457,
    552,
    799,
    802,
    803,
    851,
    860,
    954,
    955,
    960,
    967,
    1381,
    7017,
    7029,
    7030,
    7036,
    7089,
    7161,
]
total_ft = [
    92,
    94,
    96,
    97,
    98,
    99,
    100,
    101,
    102,
    103,
    104,
    133,
    143,
    146,
    148,
    152,
    160,
    279,
    280,
    281,
    282,
    283,
    301,
    404,
    551,
    563,
    965,
    969,
    1175,
    1380,
    1383,
    1384,
    7007,
    7028,
]
posse_dr = [20, 37, 1023, 179, 528, 529, 673, 654, 910]
traf_dr = [
    4,
    6,
    176,
    649,
    202,
    205,
    510,
    533,
    536,
    541,
    546,
    561,
    566,
    648,
    679,
    680,
    681,
    682,
    683,
    684,
    685,
    686,
    687,
    905,
]
roubo_outros = [
    93,
    105,
    106,
    122,
    395,
    417,
    457,
    802,
    803,
    860,
    954,
    955,
    967,
    1381,
    7017,
    7030,
    7036,
    7161,
]
furto_outros = [
    94,
    96,
    97,
    100,
    102,
    103,
    104,
    133,
    143,
    146,
    148,
    152,
    160,
    279,
    280,
    281,
    282,
    404,
    563,
    965,
    969,
    1175,
    1380,
    1383,
    1384,
    7007,
]

origemrodescr = ["Carta Precatória", "Re Autuação", "PAD"]

situ_ex = (
    "Carta Precatória Em Andamento",
    "RO Cancelado",
    "Sindicância Disciplinar Enc.Outros Órgãos",
    "Carta Precatória Cumprida",
    "Carta Precatória Trans. DP não Inform",
    "Sindicancia Sumária Em Andamento",
    "Carta Precatória Apensado",
    "Sindicância Disciplinar Em Andamento",
    "Carta Precatória Transf.outra DP",
    "Reserva de RO Cancelado",
    "VPI Cumprida",
    "Sindicância Disciplinar Arquivada DP",
    "Sindicancia Sumária Enc.Outros Órgãos",
    "Sindicância Disciplinar Enviado Corregedoria",
    "SAD - Sindicância Adm Disciplinar Em Andamento",
    "VPI Cancelado",
)

ordem = [
    "cisp",
    "mes",
    "ano",
    "aisp",
    "risp",
    "mcirc",
    "homicídio doloso",
    "lesão corporal seguida de morte",
    "latrocínio (roubo seguido de morte)",
    "cvli",
    "morte por intervenção de agente do estado",
    "letalidade violenta",
    "tentativa de homicídio",
    "lesão corporal dolosa",
    "estupro",
    "homicídio culposo de trânsito",
    "lesão corporal culposa de trânsito",
    "roubo a transeunte",
    "roubo de aparelho celular",
    "roubo em coletivo",
    "roubo de rua",
    "roubo de veículo",
    "roubo de carga",
    "roubo a estabelecimento comercial",
    "roubo a residência",
    "roubo a banco",
    "roubo a caixa eletrônico",
    "roubo com condução da vítima para saque em instituição financeira",
    "roubo após saque em instituição financeira",
    "roubo a turista",
    "roubo de bicicleta",
    "outros roubos",
    "total_roubos",
    "furto de veículos",
    "furto a transeunte",
    "furto em coletivo",
    "furto de telefone celular",
    "furto a turista",
    "furto de bicicleta",
    "outros furtos",
    "total_furtos",
    "extorsão mediante seqüestro (sequestro clássico)",
    "extorsão",
    "extorsão com momentânea privação da liberdade (sequestro relâmpago)",
    "estelionato",
    "apreensão de drogas",
    "posse_drogas",
    "tráfico_drogas",
    "apreensao_drogas_sem_autor",
    "recuperação de veículo",
    "armas_apreendidas",
    "apf",
    "aaapai",
    "cmp",
    "cmba",
    "ameaça",
    "pessoas desaparecidas",
    "encontro de cadáver",
    "encontro de ossada",
    "pol_militares_mortos_serv",
    "pol_militares_mortos_folga",
    "pol_civis_mortos_serv",
    "pol_civis_mortos_folga",
    "registro_ocorrencias",
    "fase",
]

ordem_micro = [
    "rgocronu",
    "ano",
    "etit",
    "datc",
    "datf",
    "cisp",
    "aisp",
    "fhora",
    "fdiasem",
    "ffaixa",
    "mes",
    "risp",
    "delito_do",
    "sim",
    "fase",
    "fmes",
    "locf_recode",
    "codmunibge",
]

meses = {
    1: "Janeiro",
    2: "Fevereiro",
    3: "Março",
    4: "Abril",
    5: "Maio",
    6: "Junho",
    7: "Julho",
    8: "Agosto",
    9: "Setembro",
    10: "Outubro",
    11: "Novembro",
    12: "Dezembro",
}

n_dias = {
    1: 31,
    2: 28,
    3: 31,
    4: 30,
    5: 31,
    6: 30,
    7: 31,
    8: 31,
    9: 30,
    10: 31,
    11: 30,
    12: 31,
}
dias = n_dias[mes]
