import pandas as pd
import pytest

from src.dados import BRUTO, calcular_rfm, carregar_bruto, limpar
from src.modelo import padronizar, rodar_kmeans


def linha(nota, cliente, qtd, preco, data):
    return {"InvoiceNo": nota, "CustomerID": cliente, "Quantity": qtd,
            "UnitPrice": preco, "InvoiceDate": pd.Timestamp(data)}


@pytest.fixture
def bruto_pequeno():
    return pd.DataFrame([
        linha("1001", 1.0, 2, 3.0, "2011-01-01 10:00"),
        linha("1001", 1.0, 1, 4.0, "2011-01-01 10:00"),
        linha("1002", 1.0, 5, 1.0, "2011-01-10 09:00"),
        linha("1003", 2.0, 10, 2.5, "2011-01-05 12:00"),
        linha("1004", 3.0, 1, 100.0, "2011-01-09 08:00"),
        linha("1005", 3.0, 2, 50.0, "2011-01-09 18:00"),
        linha("C1006", 4.0, -3, 5.0, "2011-01-08 11:00"),
        linha("1007", None, 3, 5.0, "2011-01-08 11:00"),
    ])


def test_rfm_tres_clientes_conferido_na_mao(bruto_pequeno):
    limpo, _ = limpar(bruto_pequeno)
    rfm = calcular_rfm(limpo)[0].set_index("CustomerID")
    # data de referencia = 2011-01-10 + 1 dia
    assert rfm.loc[1, "recencia"] == 1
    assert rfm.loc[1, "frequencia"] == 2
    assert rfm.loc[1, "valor"] == 2 * 3 + 1 * 4 + 5 * 1
    assert rfm.loc[2, "recencia"] == 6
    assert rfm.loc[2, "frequencia"] == 1
    assert rfm.loc[2, "valor"] == 25
    assert rfm.loc[3, "recencia"] == 2
    assert rfm.loc[3, "frequencia"] == 2
    assert rfm.loc[3, "valor"] == 200


def test_cancelamento_excluido(bruto_pequeno):
    limpo, c = limpar(bruto_pequeno)
    assert c["removidas_cancelamento"] == 1
    assert not limpo["InvoiceNo"].astype(str).str.startswith("C").any()
    assert 4 not in calcular_rfm(limpo)[0]["CustomerID"].values


def test_cliente_ausente_excluido(bruto_pequeno):
    limpo, c = limpar(bruto_pequeno)
    assert c["removidas_sem_cliente"] == 1
    assert limpo["CustomerID"].notna().all()


@pytest.mark.skipif(not BRUTO.exists(), reason="base bruta não baixada")
def test_rfm_base_real_tres_clientes():
    bruto = carregar_bruto()
    limpo, _ = limpar(bruto)
    rfm = calcular_rfm(limpo)[0].set_index("CustomerID")
    ref = limpo["InvoiceDate"].dt.normalize().max() + pd.Timedelta(days=1)
    for cid in [12347, 12583, 14911]:
        linhas = limpo[limpo["CustomerID"] == cid]
        ultima = max(linhas["InvoiceDate"]).normalize()
        assert rfm.loc[cid, "recencia"] == (ref - ultima).days
        assert rfm.loc[cid, "frequencia"] == len(set(linhas["InvoiceNo"]))
        total = sum(q * p for q, p in zip(linhas["Quantity"], linhas["UnitPrice"]))
        assert rfm.loc[cid, "valor"] == pytest.approx(total)


def test_mesma_semente_reproduz_rotulos():
    rfm = pd.DataFrame({
        "recencia": [1, 5, 20, 40, 60, 100, 200, 300, 3, 7, 90, 150],
        "frequencia": [10, 8, 5, 4, 3, 2, 1, 1, 9, 6, 2, 1],
        "valor": [900, 700, 400, 300, 200, 150, 50, 30, 800, 500, 120, 40],
    })
    x = padronizar(rfm)
    r1, i1 = rodar_kmeans(x, 3, 0)
    r2, i2 = rodar_kmeans(x, 3, 0)
    assert (r1 == r2).all()
    assert i1 == pytest.approx(i2)


@pytest.mark.skipif(not BRUTO.exists(), reason="base bruta não baixada")
def test_cliente_so_com_cancelamento_nao_entra():
    bruto = carregar_bruto()
    limpo, c = limpar(bruto)
    rfm = calcular_rfm(limpo)[0]
    linhas = bruto[bruto["CustomerID"] == 12503]
    assert len(linhas) >= 1
    assert linhas["InvoiceNo"].astype(str).str.startswith("C").all()
    assert c["removidas_cancelamento"] >= 1
    assert 12503 not in set(rfm["CustomerID"])
