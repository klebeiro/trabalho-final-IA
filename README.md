# Projeto 10 — Segmentação de perfis de consumo

Sistema que agrupa clientes da base UCI Online Retail por recência, frequência e valor (RFM), compara k-means com uma segmentação por regras e mostra o resultado em um painel exploratório.

**Público-alvo:** equipe de marketing ou analista que quer explorar perfis de consumo, sem editar código.

**Equipe:**

- Antonio Romario Carlos de Melo (582864): dados e preparação
- Klênisson Mateus Oliveira Ribeiro (512323): núcleo de IA
- João Marcelo Gomes Vieira (509506): experimentos e resultados
- Kauan Santana de Sousa (514488): interface e persistência

 Opção 10 da disciplina de Inteligência Artificial (UFC — Campus Crateús).

**Técnicas:** RFM, `log1p`, padronização (`StandardScaler`), k-means (k = 2 a 6, sementes 0 a 4), segmentação por medianas, silhueta, inércia, ARI e PCA só para visualização.

**Dados:** UCI Online Retail, https://archive.ics.uci.edu/dataset/352/online+retail. Detalhes, hash e limpeza em `DADOS.md`.

## Requisitos de instalação
Python 3.13 (testado em 3.13.5) e pip. Ambiente conferido em `results/ambiente.json`.

```
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Preparação, experimentos e interface
Não há um arquivo de modelo pré-treinado: o k-means é ajustado de forma reproduzível pelas sementes no script e no painel.

```
python -m src.dados         # baixa a base (se preciso), limpa e gera data/processed/rfm.csv
python -m src.experimentos  # tabelas, gráficos e segmentos em results/
streamlit run app.py        # inicia o painel
pytest                      # casos de aceitação (VERIFICACOES.md)
```

Na primeira execução, `src.dados` baixa cerca de 23 MB da UCI para `data/raw/` (fora do Git). Uma amostra permitida está em `data/samples/transacoes_demonstracao.csv`.

## Estrutura
- `src/dados.py` — download, limpeza e RFM (Romário)
- `src/modelo.py` — padronização, k-means e regras (Klênisson)
- `src/experimentos.py` — silhueta, inércia, ARI e gráficos (Marcelo)
- `app.py` e `src/historico.py` — painel e histórico em SQLite (Kauan)
- `tests/test_aceitacao.py` e `VERIFICACOES.md` — evidências de aceitação

Bibliotecas e uso de ferramentas generativas: `USO_DE_FERRAMENTAS.md`.
