# Order
from fastapi import APIRouter,Depends
from schemas import OrderSchema
from sqlalchemy.orm import Session
from models import Order
from dependencies import pick_up_session

order_router = APIRouter(prefix='/orders', tags=['orders'])

@order_router.get('/list')
async def pedidos():
    '''
    Essa é a rota padrão para os produtos do sistema.
    '''
    return {'mensagem':'Você acessou a rota de pedidos.'}


# Usando schema para padronização de entrada de dados 
@order_router.post('/order')
async def create_order(order_schema:OrderSchema,session:Session=Depends(pick_up_session)):
    novo_pedido = Order(usuario=order_schema.usuario)
    session.add(novo_pedido)
    session.commit()
    return {'mensagem':f'Pedido criado com sucesso. ID do pedido: {novo_pedido.id}'}