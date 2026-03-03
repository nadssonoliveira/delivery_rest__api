from pydantic import BaseModel
from typing import Optional, List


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

# Como um pedido vai ser entregue como resposta ao usuário.
class ResponseOrderSchema(BaseModel):
    id: int
    status: str
    preco: float
    itens: List[OrderItemSchema]

    class Config:
        from_attributes = True
class ResponseUserSchema(BaseModel):
    nome: str
    email: str
    admin: bool
    class Config:
        from_attributes = True
