import json
import platform
import time
from itertools import combinations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.metrics import adjusted_rand_score, silhouette_score

from src.dados import RAIZ, RFM_CSV
from src.modelo import KS, MAX_ITER, N_INIT, NOMES_REGRAS, SEMENTES, grupos_vazios, padronizar, perfil, rodar_kmeans, segmentar_regras

RES = RAIZ / "results"
SEMENTE_AMOSTRA = 42
TAM_AMOSTRA = 2000


def amostra_fixa(n):
    rng = np.random.default_rng(SEMENTE_AMOSTRA)
    return rng.choice(n, size=min(TAM_AMOSTRA, n), replace=False)


def silhueta(x, rotulos, idx):
    r = rotulos[idx]
    if len(set(r)) < 2:
        return np.nan
    return silhouette_score(x[idx], r)


def main():
    RES.mkdir(exist_ok=True)
    rfm = pd.read_csv(RFM_CSV)
    x = padronizar(rfm)
    idx = amostra_fixa(len(rfm))

    inicio = time.perf_counter()
    linhas = []
    particoes = {}
    vazios_kmeans = []
    for k in KS:
        for s in SEMENTES:
            rot, ine = rodar_kmeans(x, k, s)
            particoes[(k, s)] = rot
            ausentes = [g for g in range(k) if g not in set(rot)]
            if ausentes:
                vazios_kmeans.append({"k": k, "semente": s, "grupos_vazios": ausentes})
            linhas.append({"k": k, "semente": s, "inercia": ine, "silhueta": silhueta(x, rot, idx)})
    por_semente = pd.DataFrame(linhas)
    por_semente.to_csv(RES / "kmeans_por_semente.csv", index=False)

    resumo = []
    for k in KS:
        sub = por_semente[por_semente["k"] == k]
        aris = [adjusted_rand_score(particoes[(k, a)], particoes[(k, b)]) for a, b in combinations(SEMENTES, 2)]
        resumo.append({
            "k": k,
            "silhueta_media": sub["silhueta"].mean(),
            "silhueta_desvio": sub["silhueta"].std(),
            "inercia_media": sub["inercia"].mean(),
            "inercia_desvio": sub["inercia"].std(),
            "ari_medio": np.mean(aris),
            "ari_minimo": np.min(aris),
        })
    resumo = pd.DataFrame(resumo)
    resumo.to_csv(RES / "kmeans_resumo_por_k.csv", index=False)

    regras = segmentar_regras(rfm)
    vazios = grupos_vazios(regras)
    sil_regras = silhueta(x, regras, idx)
    pd.DataFrame([{
        "silhueta_regras": sil_regras,
        "grupos_vazios": ",".join(str(NOMES_REGRAS[g]) for g in vazios) or "nenhum",
    }]).to_csv(RES / "regras_resumo.csv", index=False)

    p = perfil(rfm, regras)
    p.insert(1, "descricao", p["grupo"].map(NOMES_REGRAS))
    p.to_csv(RES / "regras_perfil.csv", index=False)

    # k-means com semente 0 pra cada k: tamanhos e perfis
    perfis = []
    for k in KS:
        pk = perfil(rfm, particoes[(k, 0)])
        pk.insert(0, "k", k)
        perfis.append(pk)
    pd.concat(perfis).to_csv(RES / "kmeans_perfis_semente0.csv", index=False)

    rotulos = rfm[["CustomerID"]].copy()
    for k in KS:
        rotulos[f"kmeans_k{k}"] = particoes[(k, 0)]
    rotulos["regras"] = regras
    rotulos.to_csv(RES / "segmentos_semente0.csv", index=False)

    elapsed = time.perf_counter() - inicio
    ambiente = {
        "python": platform.python_version(),
        "sistema": platform.platform(),
        "scikit-learn": sklearn.__version__,
        "pandas": pd.__version__,
        "numpy": np.__version__,
        "matplotlib": matplotlib.__version__,
        "k_testados": KS,
        "sementes_kmeans": SEMENTES,
        "n_init": N_INIT,
        "max_iter": MAX_ITER,
        "semente_amostra_silhueta": SEMENTE_AMOSTRA,
        "tamanho_amostra_silhueta": int(len(idx)),
        "clientes": int(len(rfm)),
        "grupos_vazios_kmeans": vazios_kmeans or "nenhum",
        "tempo_experimentos_s": round(elapsed, 2),
        "limite_tempo": "sem orçamento externo; k-means usa max_iter e n_init acima",
    }
    (RES / "ambiente.json").write_text(json.dumps(ambiente, indent=2, ensure_ascii=False))

    plt.figure(figsize=(5, 3.5))
    plt.errorbar(resumo["k"], resumo["inercia_media"], yerr=resumo["inercia_desvio"], marker="o")
    plt.xlabel("k"); plt.ylabel("inércia"); plt.title("Inércia do k-means (média das sementes)")
    plt.tight_layout(); plt.savefig(RES / "inercia.png", dpi=120); plt.close()

    plt.figure(figsize=(5, 3.5))
    plt.errorbar(resumo["k"], resumo["silhueta_media"], yerr=resumo["silhueta_desvio"], marker="o", label="k-means")
    plt.axhline(sil_regras, color="red", linestyle="--", label="regras (4 grupos)")
    plt.xlabel("k"); plt.ylabel("silhueta"); plt.title("Silhueta (amostra fixa)"); plt.legend()
    plt.tight_layout(); plt.savefig(RES / "silhueta.png", dpi=120); plt.close()

    plt.figure(figsize=(5, 3.5))
    plt.plot(resumo["k"], resumo["ari_medio"], marker="o", label="média")
    plt.plot(resumo["k"], resumo["ari_minimo"], marker="s", label="mínimo")
    plt.xlabel("k"); plt.ylabel("ARI entre sementes"); plt.title("Estabilidade"); plt.legend()
    plt.tight_layout(); plt.savefig(RES / "estabilidade_ari.png", dpi=120); plt.close()

    print(resumo.round(4).to_string(index=False))
    print("silhueta regras:", round(sil_regras, 4), "| grupos vazios:", vazios)


if __name__ == "__main__":
    main()
