# Order
from fastapi import APIRouter,Depends,HTTPException
from schemas import OrderSchema
from sqlalchemy.orm import Session
from models import Order,User
from dependencies import pick_up_session,verify_token

order_router = APIRouter(prefix='/orders', tags=['orders'], dependencies=[Depends(verify_token)])

@order_router.get('/list')
async def pedidos():
    '''
    Essa é a rota padrão para os produtos do sistema.
    '''
    return {'mensagem':'Você acessou a rota de pedidos.'}


# Usando schema para padronização de entrada de dados 
@order_router.post('/order')
async def create_order(user:User=Depends(verify_token),session:Session=Depends(pick_up_session)):
    novo_pedido = Order(usuario=user.id)
    session.add(novo_pedido)
    session.commit()
    return {'mensagem':f'Pedido criado com sucesso. ID do pedido: {novo_pedido.id}'}

@order_router.post('/pedido/cancelar/{order_id}')
async def cancel_order(order_id:int,session:Session=Depends(pick_up_session),user:User=Depends(verify_token)):
    
    order = session.query(Order).filter(Order.id==order_id).first()

    if not order:
        raise HTTPException(status_code=400, detail='Pedido não encontrado.')
    
    if not user.admin and user.id != order.usuario:#type:ignore
        raise HTTPException(status_code=401, detail='Você não tem autorização para modificar este pedido.')

    order.status = 'CANCELADO'
    session.commit()
    return {
        # Evitando lazy loading 
        'Mensagem':f'Pedido n°:{order.id}.Cancelado com sucesso.',
        'Pedido':order
    }