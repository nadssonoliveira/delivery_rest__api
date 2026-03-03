from pydantic import BaseModel
from typing import Optional

class UserSchema(BaseModel):
    nome:str
    email:str
    senha:str
    ativo:Optional[bool]
    admin:Optional[bool]

    class Config:
        from_attributes = True


class OrderSchema(BaseModel):
    usuario: int

    class Config:
        from_attributes = True


class LoginSchema(BaseModel):
    email:str
    senha:str

    class Config:
        from_attributes = True

class OrderItemSchema(BaseModel):
    quantidade:int
    sabor:str
    tamanho:str
    preco_unitario:float
    
    class Config:
        from_attributes = True