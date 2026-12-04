import hashlib
import io
import json
import zipfile
from pathlib import Path

import pandas as pd
import requests

RAIZ = Path(__file__).resolve().parent.parent
BRUTO = RAIZ / "data" / "raw" / "Online Retail.xlsx"
RFM_CSV = RAIZ / "data" / "processed" / "rfm.csv"
LIMPEZA_JSON = RAIZ / "results" / "limpeza.json"

# zip da UCI; dentro dele a planilha tem esse nome fixo
URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
NOME_PLANILHA = "Online Retail.xlsx"


def baixar():
    """So baixa se data/raw ainda nao tiver a planilha."""
    if BRUTO.exists():
        return

    BRUTO.parent.mkdir(parents=True, exist_ok=True)
    print("buscando a planilha na UCI...")
    resposta = requests.get(URL, timeout=120)
    resposta.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(resposta.content)) as arquivo_zip:
        BRUTO.write_bytes(arquivo_zip.read(NOME_PLANILHA))


def carregar_bruto():
    baixar()
    return pd.read_excel(BRUTO)


def _tirar(tabela, fica, contagens, nome):
    """Filtra as linhas e anota quantas sairam nessa etapa."""
    tamanho_antes = len(tabela)
    filtrada = tabela.loc[fica].copy()
    contagens[nome] = tamanho_antes - len(filtrada)
    return filtrada


def limpar(df):
    """Tira cliente vazio, nota cancelada, quantidade <= 0 e preco <= 0."""
    contagens = {"linhas_originais": len(df)}

    df = _tirar(df, df["CustomerID"].notna(), contagens, "removidas_sem_cliente")

    nota = df["InvoiceNo"].astype(str)
    df = _tirar(df, ~nota.str.startswith("C"), contagens, "removidas_cancelamento")

    df = _tirar(df, df["Quantity"] > 0, contagens, "removidas_quantidade_nao_positiva")
    df = _tirar(df, df["UnitPrice"] > 0, contagens, "removidas_preco_nao_positivo")

    contagens["linhas_finais"] = len(df)
    return df, contagens


def calcular_rfm(df):
    """Uma linha por cliente. Frequencia = notas diferentes, nao itens."""
    compras = df.copy()
    compras["CustomerID"] = compras["CustomerID"].astype(int)
    compras["valor_item"] = compras["Quantity"] * compras["UnitPrice"]

    # referencia = dia seguinte a ultima compra valida, ignorando a hora
    ultima = compras["InvoiceDate"].dt.normalize().max()
    referencia = ultima + pd.Timedelta(days=1)

    por_cliente = compras.groupby("CustomerID")
    rfm = pd.DataFrame({
        "recencia": (referencia - por_cliente["InvoiceDate"].max().dt.normalize()).dt.days,
        "frequencia": por_cliente["InvoiceNo"].nunique(),
        "valor": por_cliente["valor_item"].sum(),
    })
    return rfm.reset_index(), referencia


def main():
    bruto = carregar_bruto()
    limpo, contagens = limpar(bruto)
    rfm, referencia = calcular_rfm(limpo)

    contagens["clientes"] = int(len(rfm))
    contagens["data_referencia"] = str(referencia.date())
    contagens["arquivo"] = BRUTO.name
    contagens["bytes"] = BRUTO.stat().st_size
    contagens["sha256"] = hashlib.sha256(BRUTO.read_bytes()).hexdigest()

    LIMPEZA_JSON.parent.mkdir(parents=True, exist_ok=True)
    RFM_CSV.parent.mkdir(parents=True, exist_ok=True)
    LIMPEZA_JSON.write_text(json.dumps(contagens, indent=2, ensure_ascii=False), encoding="utf-8")
    rfm.to_csv(RFM_CSV, index=False)
    print(json.dumps(contagens, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
