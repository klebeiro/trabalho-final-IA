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
URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"


def baixar():
    if BRUTO.exists():
        return
    BRUTO.parent.mkdir(parents=True, exist_ok=True)
    print("baixando a base da UCI...")
    r = requests.get(URL, timeout=120)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        BRUTO.write_bytes(z.read("Online Retail.xlsx"))


def carregar_bruto():
    baixar()
    return pd.read_excel(BRUTO)


def limpar(df):
    contagens = {"linhas_originais": len(df)}
    df = df.dropna(subset=["CustomerID"])
    contagens["removidas_sem_cliente"] = contagens["linhas_originais"] - len(df)

    n = len(df)
    df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]
    contagens["removidas_cancelamento"] = n - len(df)

    n = len(df)
    df = df[df["Quantity"] > 0]
    contagens["removidas_quantidade_nao_positiva"] = n - len(df)

    n = len(df)
    df = df[df["UnitPrice"] > 0]
    contagens["removidas_preco_nao_positivo"] = n - len(df)

    contagens["linhas_finais"] = len(df)
    return df.copy(), contagens


def calcular_rfm(df):
    df = df.copy()
    df["CustomerID"] = df["CustomerID"].astype(int)
    df["valor"] = df["Quantity"] * df["UnitPrice"]
    ref = df["InvoiceDate"].dt.normalize().max() + pd.Timedelta(days=1)
    g = df.groupby("CustomerID")
    rfm = pd.DataFrame({
        "recencia": (ref - g["InvoiceDate"].max().dt.normalize()).dt.days,
        "frequencia": g["InvoiceNo"].nunique(),
        "valor": g["valor"].sum(),
    })
    return rfm.reset_index(), ref


def main():
    bruto = carregar_bruto()
    limpo, contagens = limpar(bruto)
    rfm, ref = calcular_rfm(limpo)
    contagens["clientes"] = len(rfm)
    contagens["data_referencia"] = str(ref.date())
    contagens["arquivo"] = BRUTO.name
    contagens["bytes"] = BRUTO.stat().st_size
    contagens["sha256"] = hashlib.sha256(BRUTO.read_bytes()).hexdigest()

    LIMPEZA_JSON.parent.mkdir(parents=True, exist_ok=True)
    LIMPEZA_JSON.write_text(json.dumps(contagens, indent=2, ensure_ascii=False))
    RFM_CSV.parent.mkdir(parents=True, exist_ok=True)
    rfm.to_csv(RFM_CSV, index=False)
    print(json.dumps(contagens, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
