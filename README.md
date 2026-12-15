# Abastece Limeira

[![Testes](https://github.com/saulo445/abastece-limeira/actions/workflows/testes.yml/badge.svg)](https://github.com/saulo445/abastece-limeira/actions/workflows/testes.yml)

Projeto de portfólio em Python sobre a evolução do preço da gasolina comum e do etanol em Limeira, SP.

O projeto lê os dados de coletas de preços da ANP, seleciona as coletas de Limeira e gera uma tabela semanal com o preço mediano por litro e a quantidade de coletas de cada combustível. Também gera um painel interativo em HTML. As estatísticas descrevem os preços da amostra da ANP no período selecionado.

## Como rodar

Os comandos são executados na pasta raiz do projeto (`abastece-limeira`).

1. Clone o repositório e entre na pasta `abastece-limeira`.
2. Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

3. Baixe os dados da ANP para um semestre:

```bash
python src/baixar_dados.py --ano 2025 --semestre 1
```

O script baixa os seis meses do semestre e junta tudo em `dados/ca-2025-01.csv`. A ANP publica um arquivo por mês e este é o arquivo **nacional**, com cerca de 50 MB por semestre, então o download demora. Algumas regras:

- Funciona para 2023 em diante e apenas para meses que a ANP já publicou.
- Se o download falhar (por exemplo, erro 403 ou mês ainda não publicado), o script mostra uma mensagem com o link manual.
- Alternativa: baixe os arquivos na [Série Histórica de Preços da ANP](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis). Duas opções: seção **Combustíveis automotivos** (semestral: `.csv` até 2021 e `.zip` a partir de 2022, extraia o CSV) ou seção **Etanol Hidratado + Gasolina C** (mensal: um `.csv` por mês, de 2023 em diante). Os scripts de análise e de painel aceitam qualquer um desses CSVs sem renomear.

4. Gere a tabela semanal de Limeira:

```bash
python src/analisar_precos.py dados/ca-2025-01.csv
```

O resultado fica em `outputs/precos_semanais.csv`, com as colunas `inicio_semana` (segunda-feira da semana da coleta), `combustivel`, `preco_mediano` e `quantidade_coletas`. Use `--saida` para salvar em outro caminho.

5. Gere o painel interativo:

```bash
python src/gerar_painel.py dados/ca-2025-01.csv
```

O arquivo `outputs/painel.html` tem três gráficos (preço mediano, diferença por litro e razão etanol/gasolina) e uma tabela com os mesmos dados. Abra o arquivo em qualquer navegador. Use `--saida` para salvar em outro caminho, que deve terminar em `.html`.

## Gráfico e simulador

```bash
python src/comparar_combustiveis.py dados/ca-2025-01.csv --gasolina-km-l 12,5 --etanol-km-l 8,7
```

O PNG `outputs/comparacao_semanal.png` tem dois painéis: evolução dos preços medianos e diferença por litro entre gasolina comum e etanol. Semanas sem coletas aparecem como lacunas. Use `--grafico` para salvar em outro caminho, que deve terminar em `.png`.

Os consumos do exemplo estão em km/l e devem ser substituídos pelo consumo do seu veículo. Os dois consumos devem ser informados juntos ou omitidos. O simulador usa a semana mais recente do arquivo com os dois preços disponíveis, divide o preço mediano por litro pelo consumo em km/l e imprime o custo por km e a economia estimada para 100 km. Se quiser gerar só o gráfico, dispense os dois parâmetros de consumo.

## Testes

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest
```

Os testes usam uma amostra fictícia em `tests/dados/amostra_anp.csv` e não acessam a internet. A integração contínua (GitHub Actions, arquivo `.github/workflows/testes.yml`) roda os mesmos testes em Python 3.12 e 3.13 a cada push e pull request.

## Próxima etapa

Entregue até aqui: download automatizado dos dados da ANP, painel interativo e testes com integração contínua. Próximos passos:

1. Testar o download com os meses novos de 2026 e atualizar os nomes de arquivo quando a ANP publicar fora do padrão.
2. Comparar os preços de Limeira entre semestres (por exemplo, 2024 e 2025) no mesmo gráfico.
3. Agendar a atualização mensal dos dados, para não depender de rodar o download à mão.
