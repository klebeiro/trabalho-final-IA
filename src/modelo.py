import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

KS = [2, 3, 4, 5, 6]
SEMENTES = [0, 1, 2, 3, 4]
N_INIT = 10
MAX_ITER = 300
NOMES_REGRAS = {
    0: "freq baixa / valor baixo",
    1: "freq baixa / valor alto",
    2: "freq alta / valor baixo",
    3: "freq alta / valor alto",
}


def padronizar(rfm):
    x = rfm[["recencia", "frequencia", "valor"]].astype(float).copy()
    x["frequencia"] = np.log1p(x["frequencia"])
    x["valor"] = np.log1p(x["valor"])
    return StandardScaler().fit_transform(x)


def rodar_kmeans(x, k, semente):
    km = KMeans(n_clusters=k, random_state=semente, n_init=N_INIT, max_iter=MAX_ITER).fit(x)
    return km.labels_, km.inertia_


def segmentar_regras(rfm):
    # igualdade vai pro grupo acima
    f_alta = (rfm["frequencia"] >= rfm["frequencia"].median()).astype(int)
    v_alto = (rfm["valor"] >= rfm["valor"].median()).astype(int)
    return (2 * f_alta + v_alto).to_numpy()


def grupos_vazios(rotulos):
    return [g for g in NOMES_REGRAS if g not in set(rotulos)]


def perfil(rfm, rotulos):
    df = rfm.copy()
    df["grupo"] = rotulos
    p = df.groupby("grupo").agg(
        clientes=("CustomerID", "count"),
        recencia_media=("recencia", "mean"),
        recencia_mediana=("recencia", "median"),
        frequencia_media=("frequencia", "mean"),
        frequencia_mediana=("frequencia", "median"),
        valor_medio=("valor", "mean"),
        valor_mediano=("valor", "median"),
    ).round(2)
    p["percentual"] = (100 * p["clientes"] / len(df)).round(1)
    return p.reset_index()
