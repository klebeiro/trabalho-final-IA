# Relatório técnico: Projeto 10 - Segmentação de perfis de consumo

Disciplina: Inteligência Artificial  
Professor: Wellington Franco  

**Equipe:** Antonio Romario Carlos de Melo (582864), Klênisson Mateus Oliveira Ribeiro (512323), João Marcelo Gomes Vieira (509506) e Kauan Santana de Sousa (514488).


## 1. Problema

A segmentação de clientes a partir do histórico de compras é uma forma de identificar perfis de consumo quando não existem classes definidas de antemão. Este trabalho consiste na realização de um estudo comparativo entre o k-means, depois da padronização dos atributos, e uma segmentação simples por regras, de forma a apresentar os grupos em um painel exploratório. O usuário previsto é um analista ou um membro de equipe de marketing que precisa inspecionar os perfis, trocar o número de grupos, localizar um identificador e exportar a associação entre clientes e segmentos, sem editar código.

A unidade de análise é o cliente, identificado de forma anonimizada. Cada linha da base é um item de nota, e uma mesma compra pode ocupar várias linhas. O problema, portanto, é resumir o comportamento de cada cliente e descobrir grupos sem rótulo prévio. Sem classes verdadeiras de segmento, a qualidade é avaliada pela compactação, pela estabilidade e pela facilidade de interpretação, e não por acurácia.

## 2. Fonte e qualidade dos dados

A base utilizada é a *Online Retail* do repositório UCI Machine Learning Repository (Chen, 2015), doada por Daqing Chen (London South Bank University). O arquivo usado é `Online Retail.xlsx` (23.715.344 bytes e 541.909 linhas), com transações de 1º de dezembro de 2010 a 9 de dezembro de 2011, sob licença CC BY 4.0. A planilha foi obtida em 2 de dezembro de 2026. A URL, o DOI e o SHA-256 conferido estão em `DADOS.md` e em `results/limpeza.json`. A planilha completa não entra no repositório. O script `python -m src.dados` a baixa, e uma amostra permitida está em `data/samples/transacoes_demonstracao.csv`.

O modelo usa `CustomerID`, `InvoiceNo`, `InvoiceDate`, `Quantity` e `UnitPrice`. Os campos `StockCode`, `Description` e `Country` existem na planilha e ficam de fora. O recorte analisa compras válidas, e não a receita líquida de devoluções. Os filtros foram aplicados na ordem da Tabela 1, com as remoções registradas em `results/limpeza.json`.

**Tabela 1.** Linhas removidas em cada etapa da limpeza. Fonte: Elaborada pelo autor.

| Etapa | Linhas removidas |
|---|---:|
| Sem `CustomerID` | 135.080 |
| Nota com prefixo C (cancelamento) | 8.905 |
| Quantidade ≤ 0 | 0 |
| Preço unitário ≤ 0 | 40 |
| Linhas finais | 397.884 |

A quantidade não positiva removeu zero linhas porque as quantidades negativas já estavam nas notas de cancelamento. Restaram 4.338 clientes. A data de referência do RFM é 10 de dezembro de 2011, o dia seguinte à maior data válida.

A qualidade da base impõe restrições. Cerca de 25% das linhas não têm cliente e são descartadas, como a nota 536414. Trinta e três identificadores aparecem apenas em cancelamentos e não entram no RFM. Um exemplo é o cliente 12503, que só tem a nota C540271. A distribuição de valor é assimétrica: a mediana é 674 e a média é 2.054, e o cliente 14911 chega a frequência 201 e valor 143.825. A loja é do Reino Unido, o período é 2010-2011 e há muitos atacadistas, o que limita a generalização.

## 3. Representação

Cada cliente é representado por três atributos de recência, frequência e valor (RFM), em uma linha. A recência é o número de dias entre a última compra e a data de referência. A frequência é o número de notas distintas, e não o número de linhas de produto. O valor é a soma de quantidade vezes preço unitário.

A conferência manual para três clientes da base, com referência em 10/12/2011, resultou em: 12347 (recência 3, frequência 7, valor 4.310,00); 12583 (3, 15, 7.281,38); e 14911 (2, 201, 143.825,06). A frequência do cliente 12347, por exemplo, conta sete notas, não as dezenas de itens dessas notas.

Antes do k-means, frequência e valor recebem a transformação log1p(x) = ln(1 + x), que comprime a cauda longa e aceita zero. Os três atributos são então padronizados com média 0 e desvio 1 (StandardScaler). O k-means agrupa por distância euclidiana. Sem essa padronização, o valor em milhares dominaria a frequência, em geral de poucas notas, e a recência em dias. Os perfis mostrados ao usuário permanecem nas unidades originais: dias, número de notas e libras. A segmentação por regras usa frequência e valor originais, cortados pela mediana. A comparação entre os métodos, contudo, é feita no mesmo espaço padronizado.

## 4. Algoritmos

Foram comparadas duas abordagens sobre os mesmos clientes. A primeira é o k-means da biblioteca scikit-learn 1.9.1 (Pedregosa et al., 2011; guia de agrupamento do scikit-learn). O algoritmo posiciona k centróides, atribui cada ponto ao mais próximo e move cada centróide para a média do seu grupo, até convergir. Foram testados k ∈ {2, 3, 4, 5, 6}, intervalo compatível com 4.338 entidades e com o enunciado, e as sementes 0 a 4. Cada ajuste usa n_init = 10 e max_iter = 300: dez partidas, e permanece a de menor inércia. A semente fixa a inicialização e torna a partição reproduzível.

A segunda abordagem, usada como referência simples, combina frequência abaixo ou acima da mediana com valor abaixo ou acima da mediana, o que forma quatro grupos. A igualdade é atribuída ao grupo "acima". Na base, a mediana da frequência é 2, de modo que um cliente com exatamente duas notas já entra em frequência alta. Nenhum dos quatro grupos ficou vazio (1.347, 146, 822 e 2.023 clientes).

Os grupos obtidos não são classes verdadeiras. Sem rótulos de referência, não se calcula acurácia, e uma partição não é usada como gabarito da outra. O critério do k-means é a proximidade ao centróide no espaço padronizado. O das regras é o corte pelas medianas.

## 5. Arquitetura

O sistema separa interface, preparação, núcleo de IA e persistência, e pode ser percorrido sem editar código. O módulo `src/dados.py` obtém a planilha, aplica a limpeza e gera o RFM. O módulo `src/modelo.py` padroniza os atributos, ajusta o k-means e aplica as regras. O script `src/experimentos.py` calcula métricas, perfis e gráficos. O painel `app.py`, feito em Streamlit, oferece escolha de k e semente, filtros, distribuição dos grupos, perfil nas unidades originais, busca por `CustomerID`, projeção por análise de componentes principais (PCA) identificada como visualização, comparação com as regras e exportação em CSV. A persistência em `src/historico.py` grava parâmetros e métricas em SQLite (`data/historico.db`) e permite consultar o histórico.

A aba Verificações do painel reproduz o RFM dos três clientes conferidos e mostra a exclusão do cancelamento (cliente 12503) e da nota sem cliente (536414). As mensagens de erro tratam identificador que não é número, cliente inexistente, arquivo de RFM ausente e filtro que não deixa nenhum registro.

## 6. Protocolo experimental

As duas abordagens foram avaliadas em condições equivalentes, no espaço padronizado, depois do log1p e do StandardScaler. A silhueta usou uma amostra fixa de 2.000 clientes, com semente 42, a mesma em todos os k e nas regras, de forma a tornar a comparação justa. A silhueta só é calculada quando há pelo menos dois grupos não vazios.

Para cada k e cada semente foram registrados silhueta e inércia. A estabilidade foi medida pelo índice de Rand ajustado (ARI) entre as partições das cinco sementes, com dez pares por k. Os perfis, com tamanho, média e mediana de recência, frequência e valor, foram calculados nas unidades originais. Para o k-means, os perfis apresentados neste relatório correspondem à semente 0. Não houve orçamento externo de tempo. O limite operacional é o max_iter. A execução dos experimentos neste ambiente (Python 3.13.5, scikit-learn 1.9.1, Linux x86_64) durou 3,93 s e não produziu grupos vazios no k-means. O registro completo está em `results/ambiente.json`. Os scripts `python -m src.dados` e `python -m src.experimentos` reproduzem as tabelas e os gráficos.

## 7. Métricas e resultados

A silhueta de um ponto compara a distância média ao próprio grupo (a) com a distância média ao grupo vizinho mais próximo (b): (b − a) / max(a, b). O índice vai de −1 a 1. Valores mais altos indicam grupos mais compactos e separados. A inércia é a soma das distâncias ao quadrado até o centróide e sempre cai quando k aumenta, por isso é lida junto com o gráfico do cotovelo e com a silhueta. O ARI mede o acordo entre partições, já descontado o acaso: 1 é identidade e 0 é acordo equivalente ao acaso.

A Tabela 2 apresenta a média e a dispersão das cinco sementes. A Figura 1 mostra a silhueta, com a linha das regras. A Figura 2 mostra a inércia e a Figura 3 mostra o ARI.

**Tabela 2.** Silhueta, inércia e estabilidade do k-means (média das sementes 0 a 4) e silhueta das regras. Silhueta calculada na amostra fixa de 2.000 clientes (semente 42). Fonte: Elaborada pelo autor.

| k | Silhueta | Inércia | ARI médio | ARI mínimo |
|---:|---:|---:|---:|---:|
| 2 | 0,412 | 6.872 | 1,000 | 1,000 |
| 3 | 0,415 | 4.299 | 0,999 | 0,997 |
| 4 | 0,385 | 3.242 | 0,988 | 0,980 |
| 5 | 0,337 | 2.761 | 0,999 | 0,998 |
| 6 | 0,325 | 2.397 | 0,978 | 0,960 |
| regras (4 grupos) | 0,162 | — | — | — |

![Figura 1. Silhueta média do k-means por k e silhueta das regras (linha tracejada). Fonte: Elaborado pelo autor.](results/silhueta.png)

![Figura 2. Inércia média do k-means por k (gráfico do cotovelo). Fonte: Elaborado pelo autor.](results/inercia.png)

![Figura 3. Estabilidade: ARI médio e mínimo entre as sementes, para cada k. Fonte: Elaborado pelo autor.](results/estabilidade_ari.png)

O melhor valor de silhueta ocorreu em k = 3 (0,415), muito próximo de k = 2 (0,412). A inércia cai de forma acentuada de 2 para 3, de 6.872 para 4.299, e depois suaviza, o que é compatível com um cotovelo em torno de três grupos. A estabilidade é alta em todos os k, com ARI médio entre 0,978 e 1,000. O k = 6 é o menos estável, ainda assim com ARI mínimo 0,960. Nenhum grupo do k-means ficou vazio.

A Tabela 3 apresenta os perfis de k = 3 e semente 0, nas unidades originais. O grupo 0 reúne clientes recentes, frequentes e de maior valor (30,5%). O grupo 1, o maior (46,9%), tem recência moderada, cerca de duas notas e valor próximo da mediana da base. O grupo 2 (22,6%) está há cerca de 256 dias sem comprar, em geral com uma única nota e valor baixo.

**Tabela 3.** Perfis do k-means com k = 3 e semente 0 (unidades originais). Fonte: Elaborada pelo autor.

| Grupo | Clientes | Recência média | Freq. média | Valor médio |
|---|---:|---:|---:|---:|
| 0 (recentes e ativos) | 1.323 (30,5%) | 31 dias | 9,8 | 5.494 |
| 1 (intermediários) | 2.036 (46,9%) | 55 dias | 2,1 | 615 |
| 2 (há muito sem comprar) | 979 (22,6%) | 256 dias | 1,4 | 398 |

As regras são fáceis de explicar, mas separam menos: a silhueta fica em 0,162, contra 0,385 do k-means com k = 4 e 0,415 com k = 3. O grupo de frequência baixa e valor alto tem só 146 clientes (3,4%), e o grupo de frequência alta e valor alto concentra 46,6%. Isso acontece porque o empate vai para cima e a mediana da frequência é 2. A maior parte de quem compra mais de uma vez acaba no quadrante alto. O k-means, ao usar também a recência e a posição dos centróides, forma grupos mais compactos no espaço padronizado. Essa diferença justifica o modelo diante da referência simples, sem transformar os grupos em classes verdadeiras.

Entre os valores de k testados, k = 3 é o recorte que melhor equilibra silhueta, cotovelo, estabilidade e interpretação. Um k maior só se justificaria se fosse preciso um recorte mais fino e ainda interpretável. Pelos números, a partir de k = 4 a silhueta já cai.

## 8. Limitações

Os grupos descrevem esta loja, neste período, e não um varejo genérico. A exclusão de 135.080 linhas sem identificador e de 33 clientes só com cancelamento reduz a cobertura: o painel não encontra, por exemplo, o identificador 12503. O log1p reduz o efeito da cauda longa, mas clientes extremos como o 14911 continuam atípicos e influenciam os centróides.

A silhueta e a inércia medem compactação no espaço transformado, e não utilidade de negócio nem acerto de classe. A amostra de 2.000 torna a silhueta tratável, porém é uma estimativa. A semente dessa amostra está registrada para a repetição do cálculo. A PCA do painel serve só para visualização: as duas componentes explicam 72,1% e 21,5% da variância, 93,6% no total, e 6,4% se perdem na projeção. O agrupamento ocorre no espaço de três atributos, e não nesse plano.

Filtros estreitos na interface podem esvaziar a tabela. O sistema avisa e pede para ampliar os intervalos. O enunciado prevê equipes de cinco integrantes. Esta equipe tem quatro, o que deve ser confirmado com o professor.

## 9. Conclusão

Este trabalho consistiu na realização de um estudo comparativo entre o k-means e uma segmentação por regras, a partir de atributos RFM obtidos da base *Online Retail*, de forma a apresentar os grupos em um painel com filtros, busca, exportação e histórico. Com os números desta execução, k = 3 é a partição mais equilibrada entre silhueta, cotovelo, estabilidade e interpretação. As regras permanecem úteis como referência, mas são claramente menos compactas. Os grupos devem ser lidos como uma proposta exploratória, e não como uma classificação com gabarito.

## Referências

Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33. Acesso em 2 dez. 2026. Página da base: https://archive.ics.uci.edu/dataset/352/online+retail.

Chen, D., Sain, S. L. e Guo, K. (2012). Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining. *International Journal of Computer Applications in Technology*, 45(4), 241–249.

Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830. User Guide - Clustering, versão 1.9.1: https://scikit-learn.org/stable/modules/clustering.html. Acesso em 2 dez. 2026.

Russell, S. e Norvig, P. (2020). *Artificial Intelligence: A Modern Approach* (4ª ed.). Pearson. Capítulos sobre aprendizado de máquina e, no que couber, a distinção entre tarefas com e sem rótulo. Página dos autores: https://aima.cs.berkeley.edu/.

## Contribuições individuais

A equipe tem quatro integrantes. Cada um é responsável por explicar, no código e na apresentação, a parte indicada abaixo.

- **Antonio Romario Carlos de Melo (582864):** preparação dos dados (`src/dados.py`), limpeza com contagens por etapa, cálculo do RFM, `DADOS.md` e testes de aceitação ligados à conferência manual e às exclusões.
- **Klênisson Mateus Oliveira Ribeiro (512323):** núcleo de IA (`src/modelo.py`), incluindo log1p, padronização, k-means (valores de k e sementes) e a segmentação por regras.
- **João Marcelo Gomes Vieira (509506):** experimentos e resultados (`src/experimentos.py`), métricas (silhueta, inércia e ARI), gráficos, perfis dos grupos e a discussão de limitações.
- **Kauan Santana de Sousa (514488):** interface e persistência (`app.py`, `src/historico.py`), painel Streamlit, exportação, histórico em SQLite, README e integração do fluxo para o usuário.
