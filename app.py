import pandas as pd
from src.modelo import padronizar, rodar_kmeans, segmentar_regras

rfm=pd.read_csv("data/processed/rfm.csv")
x=padronizar(rfm)

print("k3 s0", rodar_kmeans(x,3,0)[1])
print("k4 s0", rodar_kmeans(x,4,0)[1])
print("k4 s2",rodar_kmeans(x,4,2)[1])

regras = segmentar_regras(rfm)
print(regras[:15])
print("grupos", set(regras))
