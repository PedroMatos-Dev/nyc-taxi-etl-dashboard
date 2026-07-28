# Projeto de Pipeline ETL NYC Yellow Taxi - Tutorial

Projeto de estudo de Engenharia de Dados com um fluxo ETL em lote usando dados publicos do NYC Yellow Taxi.

O objetivo e praticar as etapas de extracao, limpeza, transformacao, carga em Parquet e visualizacao dos dados com Streamlit.

## Tecnologias

- Python 3.11
- uv
- pandas
- numpy
- pyarrow
- Streamlit
- Jupyter Notebook

## Estrutura do Projeto

```text
tutorial_etl_nyc/
├── assets/                 # Imagens do dashboard
├── data/                   # Dados brutos
│   └── output/             # Dados tratados em Parquet
├── notebooks/
│   └── main.ipynb          # Notebook principal do ETL
├── dashboard.py            # Dashboard em Streamlit
├── pyproject.toml          # Dependencias do projeto
├── uv.lock                 # Lockfile do uv
└── README.md
```

## Arquitetura do Projeto

![Imagem Retirada do Git](assets/arquitetura.png)

## Sobre o Projeto

A ideia com esse projeto foi compreender conceitos basicos do ETL, de forma que eu crie uma base inicial para os proximos ETLs. 

Nesse projeto de pipeline cobre as seguintes etapas: 

    1. Extração dos dados CSV
    2. Validação e tratamento de qualidade de dados
    3. Transformação e criação de métricas
    4. Agregações para análise
    5. Persistência em formato Parquet
    6. Visualização no Streamlit

Kaggle (link) - Yellow_tripdata_2016-03.csv
https://www.kaggle.com/datasets/elemento/nyc-yellow-taxi-trip-data

## Fluxo ETL

### 1. Extract

Leitura do arquivo CSV original:

```text
data/yellow_tripdata_2016-03.csv
```

### 2. Transform

Durante a transformacao sao realizadas etapas como:

- conversao de colunas de data;
- verificacao de valores nulos;
- remocao de registros invalidos;
- calculo da duracao da viagem;
- calculo da velocidade media;
- calculo da receita por milha;
- extracao da hora do dia;
- extracao do dia da semana;
- calculo do percentual de gorjeta.

### 3. Load

O resultado final e salvo em formato Parquet:

```text
data/output/cleaned_data_yellow_taxi_2016-03.parquet
```

## Como Rodar o Projeto

Instale as dependencias:

```powershell
uv sync
```

Caso precise adicionar alguma dependencia manualmente:

```powershell
uv add pandas numpy pyarrow streamlit ipykernel
```

Execute o notebook:

```powershell
uv run jupyter notebook
```

Ou selecione o kernel do projeto no VS Code/Jupyter.

## Rodando o Dashboard

Depois de gerar o arquivo Parquet, rode:

```powershell
uv run streamlit run dashboard.py
```

O Streamlit abrira o dashboard no navegador, geralmente em:

```text
http://localhost:8501
```

## Dashboard

O dashboard permite analisar as viagens por:

- hora do dia;
- fornecedor;
- tipo de pagamento;
- dia da semana.

Tambem apresenta metricas gerais como:

- total de viagens;
- receita total;
- tarifa media;
- distancia media;
- percentual medio de gorjeta.

![Visão Geral](assets/v1.png)
![Análise por Fornecedor](assets/v2.png)
![Análise por Pagamento](assets/v3.png)
![Análise por dia da semana](assets/v4.png)

## Observacoes

O arquivo CSV original e o Parquet gerado são muitos grandes. Por isso, esses arquivos nao forma versionados no Git.

Este projeto foi desenvolvido com fins de aprendizado, seguindo um tutorial pratico de ETL.
