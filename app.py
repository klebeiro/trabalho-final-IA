import json

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

from src import historico
from src.dados import LIMPEZA_JSON, RFM_CSV
from src.experimentos import amostra_fixa
from src.modelo import KS, NOMES_REGRAS, SEMENTES, padronizar, perfil, rodar_kmeans, segmentar_regras

st.set_page_config(page_title="Segmentação RFM", layout="wide")
st.title("Segmentação de clientes (RFM) - UCI Online Retail")

if not RFM_CSV.exists():
    st.error("Arquivo data/processed/rfm.csv não encontrado. Rode primeiro: python -m src.dados")
    st.stop()


@st.cache_data
def carregar():
    rfm = pd.read_csv(RFM_CSV)
    return rfm, padronizar(rfm)


@st.cache_data
def agrupar(k, semente):
    rfm, x = carregar()
    rot, ine = rodar_kmeans(x, k, semente)
    idx = amostra_fixa(len(rfm))
    sil = silhouette_score(x[idx], rot[idx])
    return rot, ine, sil


@st.cache_data
def projetar():
    _, x = carregar()
    pca = PCA(n_components=2).fit(x)
    return pca.transform(x), pca.explained_variance_ratio_


rfm, x = carregar()
st.sidebar.header("Parâmetros")
k = st.sidebar.selectbox("Número de grupos (k)", KS, index=2)
semente = st.sidebar.selectbox("Semente", SEMENTES)

st.sidebar.header("Filtros")
rec = st.sidebar.slider("Recência (dias)", int(rfm["recencia"].min()), int(rfm["recencia"].max()),
                        (int(rfm["recencia"].min()), int(rfm["recencia"].max())))
freq = st.sidebar.slider("Frequência (notas)", int(rfm["frequencia"].min()), int(rfm["frequencia"].max()),
                         (int(rfm["frequencia"].min()), int(rfm["frequencia"].max())))
val = st.sidebar.slider("Valor total", float(rfm["valor"].min()), float(rfm["valor"].max()),
                        (float(rfm["valor"].min()), float(rfm["valor"].max())))

rotulos, inercia, sil = agrupar(k, semente)
df = rfm.copy()
df["grupo"] = rotulos
df["grupo_regras"] = segmentar_regras(rfm)
grupos_sel = st.sidebar.multiselect("Grupos", sorted(df["grupo"].unique()), default=sorted(df["grupo"].unique()))

mask = (
    df["recencia"].between(*rec) & df["frequencia"].between(*freq)
    & df["valor"].between(*val) & df["grupo"].isin(grupos_sel)
)
filtrado = df[mask]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Clientes (total)", len(df))
c2.metric("Clientes (filtrados)", len(filtrado))
c3.metric("Silhueta (amostra)", f"{sil:.3f}")
c4.metric("Inércia", f"{inercia:.1f}")

aba1, aba2, aba3, aba4, aba5 = st.tabs(["Grupos", "Cliente e exportação", "Comparação com regras", "Histórico", "Verificações"])

with aba1:
    if filtrado.empty:
        st.warning("Nenhum cliente passou pelos filtros. Amplie os intervalos na barra lateral.")
    else:
        esq, dir_ = st.columns(2)
        with esq:
            st.subheader("Distribuição dos grupos")
            st.bar_chart(filtrado["grupo"].value_counts().sort_index())
        with dir_:
            st.subheader("Projeção PCA 2D (só visualização)")
            proj, var = projetar()
            fig, ax = plt.subplots(figsize=(5, 4))
            p = proj[mask.to_numpy()]
            ax.scatter(p[:, 0], p[:, 1], c=filtrado["grupo"], cmap="tab10", s=6)
            ax.set_xlabel(f"PC1 ({var[0]:.1%})")
            ax.set_ylabel(f"PC2 ({var[1]:.1%})")
            st.pyplot(fig)
            st.caption(
                f"Visualização apenas: as 2 componentes explicam {var.sum():.1%} da variância "
                f"dos atributos padronizados; os outros {1 - var.sum():.1%} se perdem na projeção."
            )
        st.subheader("Perfil dos grupos (unidades originais)")
        st.dataframe(perfil(filtrado, filtrado["grupo"].to_numpy()), hide_index=True)

with aba2:
    st.subheader("Buscar cliente")
    st.caption("Casos para conferir: 12347 (cliente válido), 12503 (só cancelamento, não entra no RFM) e abc (entrada inválida).")
    busca = st.text_input("CustomerID (anonimizado)")
    if busca:
        if not busca.strip().isdigit():
            st.error("Digite apenas números, por exemplo 12347.")
        else:
            achado = df[df["CustomerID"] == int(busca)]
            if achado.empty:
                st.warning("Cliente não encontrado. Ele pode ter sido removido na limpeza (sem compras válidas).")
            else:
                st.dataframe(achado, hide_index=True)
    st.subheader("Exportar")
    st.download_button(
        "Baixar CSV cliente -> grupo",
        filtrado[["CustomerID", "grupo", "grupo_regras"]].to_csv(index=False).encode("utf-8"),
        file_name=f"segmentos_k{k}_semente{semente}.csv",
        mime="text/csv",
    )

with aba3:
    p_reg = perfil(rfm, df["grupo_regras"].to_numpy())
    p_reg.insert(1, "descricao", p_reg["grupo"].map(NOMES_REGRAS))
    sil_reg = silhouette_score(x[amostra_fixa(len(rfm))], df["grupo_regras"].to_numpy()[amostra_fixa(len(rfm))])
    st.metric("Silhueta das regras (4 grupos)", f"{sil_reg:.3f}")
    st.metric(f"Silhueta do k-means (k={k})", f"{sil:.3f}")
    vazios = [NOMES_REGRAS[g] for g in NOMES_REGRAS if g not in set(df["grupo_regras"])]
    st.write("Grupos vazios nas regras:", ", ".join(vazios) if vazios else "nenhum")
    st.dataframe(p_reg, hide_index=True)
    st.caption("Os grupos não são classes verdadeiras e não há rótulo de referência, então não calculamos acurácia.")
    if LIMPEZA_JSON.exists():
        st.subheader("Limpeza dos dados")
        st.json(json.loads(LIMPEZA_JSON.read_text()))

with aba4:
    if st.button("Registrar esta execução no histórico"):
        historico.salvar({"k": k, "semente": semente},
                         {"silhueta": round(float(sil), 4), "inercia": round(float(inercia), 2),
                          "clientes": len(df)})
        st.success("Execução registrada.")
    hist = historico.listar()
    if hist.empty:
        st.info("Nenhuma execução registrada ainda.")
    else:
        st.dataframe(hist, hide_index=True)

with aba5:
    st.subheader("Casos de aceitação")
    st.write("RFM conferido na mão para três clientes da base (data de referência 2011-12-10):")
    st.dataframe(pd.DataFrame([
        {"CustomerID": 12347, "recencia": 3, "frequencia": 7, "valor": 4310.00},
        {"CustomerID": 12583, "recencia": 3, "frequencia": 15, "valor": 7281.38},
        {"CustomerID": 14911, "recencia": 2, "frequencia": 201, "valor": 143825.06},
    ]), hide_index=True)
    conferidos = df[df["CustomerID"].isin([12347, 12583, 14911])][["CustomerID", "recencia", "frequencia", "valor", "grupo"]]
    st.write("Valores atuais no painel:")
    st.dataframe(conferidos, hide_index=True)

    st.subheader("Exclusão de cancelamento e de cliente ausente")
    st.write(
        "A nota C540271 (cliente 12503, quantidade -1, preço 1126) é um cancelamento. "
        "Esse cliente só tem essa nota e não aparece no RFM."
    )
    st.write(
        "A nota 536414 (quantidade 56, preço 0) não tem CustomerID e foi removida na primeira etapa da limpeza."
    )
    if 12503 in set(df["CustomerID"]):
        st.error("Falha: o cliente 12503 não deveria estar no RFM.")
    else:
        st.success("O cliente 12503 não está no RFM, como esperado.")

    st.subheader("Entrada inválida e caso-limite")
    st.write("Na busca, um texto não numérico (por exemplo abc) mostra erro. Um identificador inexistente (99999 ou 12503) avisa que o cliente não foi encontrado.")
    st.write("Se os filtros da barra lateral não deixarem nenhum cliente, o painel avisa para ampliar os intervalos.")
    st.caption("A evidência automatizada está em tests/test_aceitacao.py e a descrição completa em VERIFICACOES.md.")
