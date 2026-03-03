## Delivery REST API

API REST desenvolvida para funcionar como backend de um sistema de delivery.

---
## Tecnologias utilizadas:

- Python
- FastAPI
- SQLAlchemy
- JWT
- Uvicorn
- SQLite

---
## Documentação da API

Após executar o projeto,acesse:
- swagger UI: http://localhost:8000/docs

## Autenticação

A API utiliza autenticação via JWT

Para acessar rotas protegidas:
1. Cadastre um usuário
2. Faça Login

---
## Como executar o projeto

1. Clone o repositório:
```bash
    git clone https://github.com/nadssonoliveira/delivery_rest__api
```
2. Ative seu ambiente virtual:
```bash
    python -m venv venv
    venv\Scripts\activate (Windows)
```
3. Instale as dependências:
```bash
    pip install -r requirements.txt
```
4. Crie o arquivo .env na raiz do projeto:
```bash
    SECRET_KEY=CHANGEME
    ACCESS_TOKEN_EXPIRE_MINUTES=CHANGEME
    ALGORITHM=CHANGEME
```

5. Execute o projeto:
```bash
    uvicorn main:app --reload
```