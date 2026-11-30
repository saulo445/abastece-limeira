# Abastece Limeira

Projeto de portfólio em Python sobre a evolução do preço da gasolina comum e do etanol em Limeira, SP.

A primeira versão lê um CSV oficial da ANP, seleciona as coletas de Limeira e gera uma tabela semanal com o preço mediano por litro e a quantidade de coletas de cada combustível. As estatísticas descrevem os preços da amostra da ANP no período selecionado.

## Como rodar

1. Clone o repositório e entre no diretório `abastece-limeira`.
2. Na [Série Histórica de Preços da ANP](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis), baixe um CSV da seção **Combustíveis automotivos** para o semestre que deseja analisar.
3. Instale as dependências e informe o caminho do CSV:

```bash
python -m pip install -r requirements.txt
python src/analisar_precos.py caminho/do/arquivo.csv
```

O resultado fica em `outputs/precos_semanais.csv`. A coluna `inicio_semana` corresponde à segunda-feira da semana da coleta.

## Próximas etapas

- Visualizar a evolução semanal dos preços.
- Comparar o custo por quilômetro com o consumo do veículo.
- Automatizar a atualização e disponibilizar um painel interativo.
