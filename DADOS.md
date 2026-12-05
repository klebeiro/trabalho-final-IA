# Dados

- **Base:** Online Retail
- **Responsável / doador:** Dr. Daqing Chen, School of Engineering, London South Bank University; repositório UCI Machine Learning Repository
- **URL:** https://archive.ics.uci.edu/dataset/352/online+retail
- **DOI:** https://doi.org/10.24432/C5BW33
- **Acesso:** 2026-12-02
- **Licença / condições de uso:** CC BY 4.0 (pode compartilhar e adaptar com atribuição). A planilha completa não entra no Git (~23 MB); o script `python -m src.dados` baixa e o hash abaixo confere o arquivo. Há uma amostra permitida em `data/samples/transacoes_demonstracao.csv`.
- **Arquivo utilizado:** `Online Retail.xlsx`, 23.715.344 bytes, 541.909 linhas (transações de 01/12/2010 a 09/12/2011)
- **SHA-256:** `43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d` (também em `results/limpeza.json` após rodar a preparação)

## Citação
Chen, D. (2015). Online Retail [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33

Chen, D., Sain, S. L. e Guo, K. (2012). Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining. International Journal of Computer Applications in Technology, 45(4), 241–249.

Agrupamento e pré-processamento: scikit-learn 1.9.1, [User Guide — Clustering](https://scikit-learn.org/stable/modules/clustering.html).

## Dicionário de atributos (planilha original)

| Atributo | Tipo | Uso | Significado |
|---|---|---|---|
| InvoiceNo | texto/número | sim | Número da nota. Prefixo C indica cancelamento. |
| StockCode | texto | não | Código do produto. |
| Description | texto | não | Nome do produto. |
| Quantity | inteiro | sim | Quantidade do item na nota. |
| InvoiceDate | data/hora | sim | Data e hora da nota. |
| UnitPrice | decimal | sim | Preço unitário em libras. |
| CustomerID | número | sim | Identificador anonimizado do cliente. |
| Country | texto | não | País do cliente. |

## Recorte e reprodução
A unidade de análise é o cliente (`CustomerID`). O recorte é o das compras válidas, não a receita líquida de devoluções.

```
python -m src.dados
```

O script baixa o zip da UCI (se `data/raw/Online Retail.xlsx` ainda não existir), aplica os filtros na ordem abaixo, agrega o RFM e grava `data/processed/rfm.csv` e `results/limpeza.json`. Conferir o SHA-256 com o valor deste arquivo.

## Limpeza (contagens em `results/limpeza.json`)

| Etapa | Linhas removidas |
|---|---|
| Sem CustomerID | 135.080 |
| Nota com prefixo C (cancelamento) | 8.905 |
| Quantidade <= 0 | 0 (as negativas já estavam nos cancelamentos) |
| Preço unitário <= 0 | 40 |
| **Linhas finais** | **397.884** |

Resultado: 4.338 clientes. Data de referência do RFM: 2011-12-10 (maior data válida 2011-12-09 + 1 dia).

## Atributos RFM (uma linha por cliente)
- recência: dias entre a última compra e a data de referência
- frequência: número de notas distintas (`InvoiceNo`), não o número de linhas de produto
- valor: soma de quantidade × preço unitário

Antes do k-means: `log1p` em frequência e valor, e `StandardScaler` nos três atributos (`src/modelo.py`, função `padronizar`).

## Limitações e exemplos de falha
- Loja online do Reino Unido (2010–2011), com muitos atacadistas; os grupos não generalizam para outro varejo ou período.
- Cerca de 25% das linhas (135.080) não têm cliente e foram descartadas. Exemplo: nota 536414, quantidade 56, preço 0, sem `CustomerID`.
- 33 clientes só têm cancelamento e não entram no RFM. Exemplo: cliente 12503, apenas a nota C540271 (quantidade -1, preço 1126). Na busca do painel ele não é encontrado.
- O cliente 14911 tem frequência 201 e valor 143.825, muito acima da mediana (2 notas, valor 674). Sem `log1p`, o k-means tenderia a isolar esses extremos.
- Os grupos não são classes verdadeiras e não há rótulos de referência, por isso não há acurácia. A segmentação por regras teve silhueta 0,162, bem abaixo do k-means (melhor 0,415 em k = 3): os cortes pela mediana separam menos do que os centróides.
- Filtros estreitos no painel podem deixar a tabela vazia; a interface pede para ampliar os intervalos.
