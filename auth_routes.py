#type:ignore
# Libs
from fastapi import APIRouter,HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from datetime import datetime,timedelta, timezone
from typing import List
# Models & Schemas
from models import User
from schemas import UserSchema,LoginSchema,ResponseUserSchema
# Methods & Const
from dependencies import pick_up_session,verify_token
from main import bcrypt_context, ALGORITHM,ACCESS_TOKEN_EXPIRE_MINUTES,SECRET_KEY


# Auth
auth_router = APIRouter(prefix='/auth', tags=['auth'])

FAKE_HASH = bcrypt_context.hash('senha fake')

def create_token(user_id:int, token_timeout=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)):
    expiration_time = datetime.now(timezone.utc) +  token_timeout #type:ignore
    info_dict = {
        'sub':str(user_id),
        'exp':expiration_time
        }
    encoded_jwt = jwt.encode(info_dict,SECRET_KEY,ALGORITHM)#type:ignore
    return encoded_jwt


def auth_user(email,senha,session):
    user = session.query(User).filter(User.email==email).first() 
    pass_hash = user.senha if user else FAKE_HASH
    is_valid_pass = bcrypt_context.verify(senha,pass_hash)

    if user and is_valid_pass:
        return user
    return False




@auth_router.get('/')
async def home():
    return {
        'Mensagem':'Você acessou a rota de autenticação.',
        'auth': False
        }

@auth_router.post('/create')
async def create_account(user_schema:UserSchema,session:Session=Depends(pick_up_session)):
    user = session.query(User).filter(User.email==user_schema.email).first() 
   
    if not user:
        # Criptografando senha
        encrypted_pass = bcrypt_context.hash(user_schema.senha)

        new_user = User(user_schema.nome,user_schema.email,encrypted_pass,admin=user_schema.admin)
        session.add(new_user)
        session.commit()
        return {'mensagem':f'Usuário cadastrado com sucesso. {user_schema.nome}-{user_schema.email}'}
    # Levantando status-code 400 para erro de requisição
    raise HTTPException(status_code=400, detail='E-mail do usuário já cadastrado.')


# login -> email & senha -> token JWT 
@auth_router.post('/login')
async def login(login_schema:LoginSchema,session:Session=Depends(pick_up_session)):
    user = auth_user(login_schema.email,login_schema.senha,session)

    if not user:
        raise HTTPException(status_code=400, detail='Credenciais inválidas.')
    
    access_token = create_token(user.id)
    refersh_token = create_token(user.id,timedelta(days=7))
    return {
        'access_token':access_token,
        'refresh_token':refersh_token, 
        'token_type':'Bearer'
        }


@auth_router.post('/login-form')
async def login_form(form_data:OAuth2PasswordRequestForm = Depends(),session:Session=Depends(pick_up_session)):
    user = auth_user(form_data.username,form_data.password,session)

    if not user:
        raise HTTPException(status_code=400, detail='Credenciais inválidas.')
    
    access_token = create_token(user.id)
    return {
        'access_token':access_token,
        'token_type':'Bearer'
        }


@auth_router.get('/refresh')
async def use_refresh_token(user:User=Depends(verify_token)):
    access_token=create_token(user.id)
    return {
        'access_token':access_token,
        'token_type':'Bearer'
        }

@auth_router.get('/list', response_model=List[ResponseUserSchema])
async def list_users(user:User=Depends(verify_token),session:Session=Depends(pick_up_session)):
    if not user.admin:
        raise HTTPException(status_code=403, detail='Você não possui permissão para realizar esta operação.')
    
    users = session.query(User).all()
    return users
