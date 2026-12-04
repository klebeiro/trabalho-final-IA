# Dados

Base Online Retail, doada pelo Dr. Daqing Chen (London South Bank University) no repositório UCI.

- URL: https://archive.ics.uci.edu/dataset/352/online+retail
- DOI: https://doi.org/10.24432/C5BW33
- Acesso: 2026-12-02
- Licença: CC BY 4.0. Pode compartilhar e adaptar, com atribuição.
- Arquivo: `Online Retail.xlsx`, 23.715.344 bytes, 541.909 linhas (01/12/2010 a 09/12/2011)
- SHA-256: `43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d`

A planilha inteira não entra no git. `python -m src.dados` baixa o zip se `data/raw/Online Retail.xlsx` ainda não existir. Tem uma amostra em `data/samples/transacoes_demonstracao.csv`.

Chen, D. (2015). Online Retail [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33

Chen, D., Sain, S. L. e Guo, K. (2012). Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining. International Journal of Computer Applications in Technology, 45(4), 241–249.

## Colunas da planilha

| Atributo | Tipo | Usada | O que é |
|---|---|---|---|
| InvoiceNo | texto/número | sim | Número da nota. Prefixo C é cancelamento. |
| StockCode | texto | não | Código do produto. |
| Description | texto | não | Nome do produto. |
| Quantity | inteiro | sim | Quantidade do item. |
| InvoiceDate | data/hora | sim | Data e hora da nota. |
| UnitPrice | decimal | sim | Preço unitário em libras. |
| CustomerID | número | sim | Id anonimizado do cliente. |
| Country | texto | não | País. |

## O que ficou de fora

Unidade é o cliente. O recorte é compra válida, não receita líquida de devolução. Ordem dos filtros:

| Etapa | Linhas removidas |
|---|---|
| Sem CustomerID | 135.080 |
| Nota com prefixo C | 8.905 |
| Quantidade <= 0 | 0 |
| Preço <= 0 | 40 |
| Linhas que sobraram | 397.884 |

4338 clientes. Data de referência do RFM: 2011-12-10 (última compra válida em 2011-12-09, mais um dia).

- recência: dias da última compra até essa data
- frequência: notas distintas, não linhas de produto
- valor: soma de quantidade × preço

Exemplos que saem na limpeza: nota 536414 (quantidade 56, preço 0, sem cliente) e cliente 12503, que só tem o cancelamento C540271. A base é loja do Reino Unido em 2010–2011, com bastante atacado, então o recorte não vale para outro varejo.
