# API simples para análise de sentimentos

API simples para POC que utiliza um modelo pré-treinado do paper [FinBERT-PT-BR: Sentiment Analysis of Texts in Portuguese from the Financial Market](https://sol.sbc.org.br/index.php/bwaif/article/view/24960) com o [dataset](https://huggingface.co/datasets/lucas-leme/Sentiments-FinBERT-PT-BR) e uma implementação do yfinance em que retorna os dados num certo formato.

## Rotas

- Rota POST "/predict" (Análise de Sentimento de frases)

Ela aceita como argumento:

```bash
{
  "text": "O resultado financeiro foi como esperado, mas era necessário valores maiores para alcançar um dos objetivos principais do board."
}
```


Pode-se esperar a seguinte saída para determinado texto:

```bash
{
  "percentages": {
    "Positivo": 0.07,
    "Negativo": 0.01,
    "Neutro / Não se aplica": 99.91
  }
}
```

- Rota GET "/api/external-stock-data"

Ela precisa receber os 2 parâmetros na URL da requisição, conforme o exemplo:

```bash
http://127.0.0.1:8001/api/external-stock-data?symbol=VIVT3.SA&days=365
```
Sendo: 
```bash
symbol = VIVT3.SA //Sigla do Stock
days = 365 //Período a ser obtido os dados
```

Ela retorna os dados na seguinte forma:

```bash
{

{
  "symbol": "VIVT3.SA",
  "candlestick_points": [
    {
      "x": 1774569600000,
      "y": [
        40.16,
        40.46,
        39.78,
        40.01
      ]
    },
    {
      "x": 1774828800000,
      "y": [
        40.3,
        40.38,
        39.82,
        39.98
      ]
    },
    {
      "x": 1774915200000,
      "y": [
        40.64,
        41.29,
        40.2,
        41.23
      ]
    },
    {
      "x": 1775001600000,
      "y": [
        41.13,
        41.82,
        40.78,
        41.65
      ]
    },
    {
      "x": 1775088000000,
      "y": [
        40.99,
        41.74,
        40.82,
        41.31
      ]
    }
  ],
  "table_data": [
    {
      "date": "2026-03-27",
      "open": 40.16,
      "high": 40.46,
      "low": 39.78,
      "close": 40.01,
      "volume": 5654300
    },
    {
      "date": "2026-03-30",
      "open": 40.3,
      "high": 40.38,
      "low": 39.82,
      "close": 39.98,
      "volume": 2252500
    },
    {
      "date": "2026-03-31",
      "open": 40.64,
      "high": 41.29,
      "low": 40.2,
      "close": 41.23,
      "volume": 5197600
    },
    {
      "date": "2026-04-01",
      "open": 41.13,
      "high": 41.82,
      "low": 40.78,
      "close": 41.65,
      "volume": 4795200
    },
    {
      "date": "2026-04-02",
      "open": 40.99,
      "high": 41.74,
      "low": 40.82,
      "close": 41.31,
      "volume": 1908200
    }
  ],
  "record_count": 5
}
}
```

Foi escolhido essa forma de retorno por conta de uma aplicação que estará consumindo esses dados.

## Instalação

Crie o ambiente virtual Python

```bash
python -m venv venv
```

Inicialize o ambiente virtual Python

```bash
venv\Scripts\activate
```


Volte para a raiz do projeto e use o gerenciador de pacotes [pip](https://pip.pypa.io/en/stable/) para instalar as dependências.

```bash
pip install --upgrade -r requirements.txt
```

Na raiz do projeto, crie uma pasta "Model" e nela coloque os arquivos extraidos desse [.zip](https://drive.google.com/file/d/1ENax8xtDghLCBPFAXLsBnXrW0pcRgA8d/view?usp=sharing) 


## Uso

Após instalar todas as dependências, rode o seguinte comando: 

```bash
python -m uvicorn src.server:app --reload --host 0.0.0.0 --port 8001
```
e entre na seguinte URL para ter acesso ao Swagger da aplicação: 

```bash
http://127.0.0.1:8001/docs

```
É possível testar por meio de aplicações que fazem requisições como o Postman ou Insomnia.

## Referência

SANTOS, Lucas L.; BIANCHI, Reinaldo A. C.; COSTA, Anna H. R.
FinBERT-PT-BR: Análise de Sentimentos de Textos em Português do Mercado Financeiro.
Anais do II Brazilian Workshop on Artificial Intelligence in Finance, 2023, p. 144–155.

