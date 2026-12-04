import json
import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

DB = Path(__file__).resolve().parent.parent / "data" / "historico.db"


def _conectar():
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    con.execute(
        "CREATE TABLE IF NOT EXISTS execucoes ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, data_hora TEXT, "
        "parametros TEXT, metricas TEXT)"
    )
    return con


def salvar(parametros, metricas):
    con = _conectar()
    with con:
        con.execute(
            "INSERT INTO execucoes (data_hora, parametros, metricas) VALUES (?, ?, ?)",
            (datetime.now().isoformat(timespec="seconds"), json.dumps(parametros), json.dumps(metricas)),
        )
    con.close()


def listar():
    con = _conectar()
    linhas = con.execute("SELECT id, data_hora, parametros, metricas FROM execucoes ORDER BY id DESC").fetchall()
    con.close()
    regs = []
    for i, dh, p, m in linhas:
        regs.append({"id": i, "data_hora": dh, **json.loads(p), **json.loads(m)})
    return pd.DataFrame(regs)
