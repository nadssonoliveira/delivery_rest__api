# Order
from fastapi import APIRouter

order_router = APIRouter(prefix='/orders', tags=['orders'])

@order_router.get('/list')
async def pedidos():
    '''
    Essa é a rota padrão para os produtos do sistema.
    '''
    return {'mensagem':'Você acessou a rota de pedidos.'}