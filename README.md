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

## Gráficos e simulador

```bash
python src/comparar_combustiveis.py caminho/do/arquivo.csv --gasolina-km-l 12,5 --etanol-km-l 8,7
```

O PNG `outputs/comparacao_semanal.png` tem dois painéis: evolução dos preços medianos e diferença por litro entre gasolina comum e etanol. Semanas sem coletas aparecem como lacunas. Use `--grafico` para salvar em outro caminho.

Os consumos do exemplo estão em km/l e devem ser substituídos pelo consumo do seu veículo. O simulador usa a semana mais recente do arquivo com os dois preços disponíveis e divide o preço mediano por litro pelo consumo em km/l. Ele imprime o custo por km e a economia estimada para 100 km. Se quiser gerar só o gráfico, dispense os dois parâmetros de consumo.

## Próxima etapa

Automatizar a atualização e disponibilizar um painel interativo.
