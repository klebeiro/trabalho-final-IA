# Verificações de aceitação

Evidências dos casos principais, de uma entrada inválida e de um caso-limite. Os testes automatizados estão em `tests/test_aceitacao.py` (`pytest`). No painel, a aba Verificações e a busca por cliente reproduzem os mesmos casos.

## 1. Caso principal: RFM de três clientes
**Entrada:** linhas da base já limpas dos clientes 12347, 12583 e 14911; data de referência 2011-12-10.

**Saída esperada:**

| CustomerID | Recência | Frequência | Valor |
|---|---|---|---|
| 12347 | 3 | 7 | 4.310,00 |
| 12583 | 3 | 15 | 7.281,38 |
| 14911 | 2 | 201 | 143.825,06 |

A frequência conta notas distintas, não linhas de produto. Evidência: `test_rfm_base_real_tres_clientes` e a aba Verificações. Há também `test_rfm_tres_clientes_conferido_na_mao`, com oito linhas montadas à mão (cliente 1: recência 1, frequência 2, valor 15).

## 2. Entrada inválida (painel)
**Entrada:** na busca de CustomerID, o texto `abc`.

**Saída esperada:** mensagem "Digite apenas números, por exemplo 12347." Sem consulta à tabela.

**Entrada:** identificador `99999` (inexistente).

**Saída esperada:** aviso de que o cliente não foi encontrado e pode ter sido removido na limpeza.

## 3. Caso-limite: cancelamento e cliente ausente
**Entrada (cancelamento):** nota `C540271`, cliente 12503, quantidade -1, preço 1126 (2011-01-06). Esse cliente só tem essa nota.

**Saída esperada:** a linha é removida na etapa de prefixo C (8.905 notas nessa etapa na base completa); 12503 não entra em `rfm.csv`. No painel, buscar `12503` produz o aviso de não encontrado, e a aba Verificações confirma a exclusão. Evidência: `test_cancelamento_excluido` e `test_cliente_so_com_cancelamento_nao_entra`.

**Entrada (cliente ausente):** nota 536414, quantidade 56, preço 0, sem `CustomerID`.

**Saída esperada:** removida na primeira etapa (135.080 linhas sem cliente). Evidência: `test_cliente_ausente_excluido`.

Outro limite: se os filtros da barra lateral não deixarem nenhum cliente, o painel pede para ampliar os intervalos.

## 4. Reprodutibilidade das sementes
**Entrada:** a mesma matriz padronizada, `rodar_kmeans(..., k=3, semente=0)` duas vezes.

**Saída esperada:** os mesmos rótulos. Evidência: `test_mesma_semente_reproduz_rotulos`. A estabilidade entre as sementes 0 a 4 está em `results/kmeans_resumo_por_k.csv` (ARI médio ≥ 0,978).
