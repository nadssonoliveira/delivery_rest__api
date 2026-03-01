# Auth
from fastapi import APIRouter, Depends
from models import User, db
from dependencies import pegar_sessao
from main import bcrypt_context


auth_router = APIRouter(prefix='/auth', tags=['auth'])

@auth_router.get('/')
async def home():
    return {
        'Mensagem':'Você acessou a rota de autenticação.',
        'auth': False
        }

@auth_router.post('/create')
async def create_account(nome:str, email:str,senha:str,session=Depends(pegar_sessao)):
    user = session.query(User).filter(email==User.email).first() 
   
    if not user:
        senha_criptografada = bcrypt_context.hash(senha)
        novo_usuario = User(nome,email,senha_criptografada)
        session.add(novo_usuario)
        session.commit()
        return {'mensagem':'Usuário cadastrado com sucesso.'}
    
    return {'mensagemm':'Este email já está em uso.'}