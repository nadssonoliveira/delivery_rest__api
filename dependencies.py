from fastapi import Depends,HTTPException
from sqlalchemy.orm import sessionmaker,Session
from jose import jwt,JWTError
from models import  db,User
from main import SECRET_KEY,ALGORITHM,oauth2_schema

def pick_up_session():
    try:
        Session = sessionmaker(bind=db)
        session = Session()
        yield session
    finally:
        session.close()

def verify_token(token:str=Depends(oauth2_schema),session:Session=Depends(pick_up_session)):
    try:
        user_dict = jwt.decode(token,str(SECRET_KEY),ALGORITHM)
        user_id = int(user_dict.get('sub'))#type:ignore

    except JWTError as err:
        raise HTTPException(status_code=400, detail=f'Acesso Negado. ') 
    user = session.query(User).filter(User.id==user_id).first()

    if not user:
        raise HTTPException(400, 'Acesso Inválido.')
    return user
    