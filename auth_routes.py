from fastapi import APIRouter,HTTPException, Depends
from sqlalchemy.orm import Session
from schemas import UserSchema,LoginSchema
from models import User
from dependencies import pegar_sessao
from main import bcrypt_context

# Auth
auth_router = APIRouter(prefix='/auth', tags=['auth'])

def criar_token(user_id:int):
    token = f'z651x6c1z1c6xz61v6z5x1v{user_id}'
    return token


@auth_router.get('/')
async def home():
    return {
        'Mensagem':'Você acessou a rota de autenticação.',
        'auth': False
        }

@auth_router.post('/create')
async def create_account(user_schema:UserSchema,session:Session=Depends(pegar_sessao)):
    nome, email,senha = user_schema.nome,user_schema.email,user_schema.senha

    user = session.query(User).filter(email==User.email).first() #type:ignore
   
    if not user:
        # Criptografando senha
        senha_criptografada = bcrypt_context.hash(senha)

        novo_usuario = User(nome,email,senha_criptografada)
        session.add(novo_usuario)
        session.commit()
        return {'mensagem':f'Usuário cadastrado com sucesso. {nome}-{email}'}
    # Levantando status-code 400 para erro de requisição
    raise HTTPException(status_code=400, detail='E-mail do usuário já cadastrado.')


# login -> email & senha -> token JWT 
@auth_router.post('/login')
async def login(login_schema:LoginSchema,session:Session=Depends(pegar_sessao)):
    usuario = session.query(User).filter(User.email==login_schema.email).first() #type:ignore
    if not usuario:
        raise HTTPException(status_code=400, detail='Usuário não encontrado.')
    
    access_token = criar_token(usuario.id)# type:ignore
    return {
        'access_token':access_token,
        'token_type':'Bearer'
        }