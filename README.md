# API simples para análise de sentimentos

API simples para POC que utiliza um modelo pré-treinado do paper [FinBERT-PT-BR: Sentiment Analysis of Texts in Portuguese from the Financial Market](https://sol.sbc.org.br/index.php/bwaif/article/view/24960) com o [dataset](https://huggingface.co/datasets/lucas-leme/Sentiments-FinBERT-PT-BR)

## Rotas

Nesse POC foi criado apenas uma rota POST "/predict"

Ela aceita como argumento:

```bash
{
  "text": "O resultado financeiro foi como esperado, mas era necessário valores maiores para alcançar um dos objetivos principais do board."
}
```
e tem como saída:


```bash
{
  "sentiment": "Neutro / Não se aplica"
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

## Instalação

Use o gerenciador de pacotes [pip](https://pip.pypa.io/en/stable/) para instalar as dependências.

```bash
pip install fastapi uvicorn torch transformers safetensors

```

Na raiz do projeto, crie uma pasta "Model" e nela coloque os arquivos extraidos desse [.zip](https://drive.google.com/file/d/1ENax8xtDghLCBPFAXLsBnXrW0pcRgA8d/view?usp=sharing) 


## Uso

Após instalar todas as dependências, rode o seguinte comando: 

```bash
python -m uvicorn src.server:app --reload

```
e entre na seguinte URL para ter acesso ao Swagger da aplicação: 

```bash
http://127.0.0.1:8000/docs

```
É possível testar por meio de aplicações que fazem requisições como o Postman ou Insomnia.

## Referência

SANTOS, Lucas L.; BIANCHI, Reinaldo A. C.; COSTA, Anna H. R.
FinBERT-PT-BR: Análise de Sentimentos de Textos em Português do Mercado Financeiro.
Anais do II Brazilian Workshop on Artificial Intelligence in Finance, 2023, p. 144–155.

