#type:ignore
# # Order
from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from schemas import OrderItemSchema,ResponseOrderSchema
from models import Order,User,OrderItem
from dependencies import pick_up_session,verify_token
from typing import List

order_router = APIRouter(prefix='/orders', tags=['orders'], dependencies=[Depends(verify_token)])


MSG_UNAUTHORIZED = 'Você não tem autorização para realizar essa operação.'

@order_router.get('/')
async def pedidos():
    '''
    Essa é a rota padrão para os produtos do sistema.
    '''
    return {'mensagem':'Você acessou a rota de pedidos.'}


# Usando schema para padronização de entrada de dados 
@order_router.post('/pedido/criar')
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
    
    if not user.admin and user.id != order.usuario:
        raise HTTPException(status_code=401, detail='Você não tem autorização para modificar este pedido.')

    order.status = 'CANCELADO'
    session.commit()
    return {
        # Evitando lazy loading 
        'Mensagem':f'Pedido n°:{order.id}.Cancelado com sucesso.',
        'Pedido':order
    }


@order_router.get('/listar')
async def list_orders(session:Session=Depends(pick_up_session), user:User=Depends(verify_token)):
    if not user.admin: 
        raise HTTPException(status_code=401, detail=MSG_UNAUTHORIZED)
    
    orders = session.query(Order).all()

    return {
        'Pedidos': orders
    }


@order_router.post('/pedido/add-item-pedido/{order_id}')
async def add_order_item(
        order_id:int,order_item_schema:OrderItemSchema, 
        session:Session=Depends(pick_up_session), 
        user:User=Depends(verify_token)
    ):
    order = session.query(Order).filter(Order.id==order_id).first()

    if not order:
        raise HTTPException(status_code=400,detail='Pedido não encontrado.')
    if not user.admin and user.id != order.usuario: 
        raise HTTPException(status_code=401,detail=MSG_UNAUTHORIZED)
    if order.status.lower() == 'cancelado':
        raise HTTPException(status_code=400, detail='Este pedido não está mais disponível.')
    
    order_item= OrderItem(
        order_item_schema.quantidade,
        order_item_schema.sabor,
        order_item_schema.preco_unitario,
        order_item_schema.tamanho,
        order_id,
        )
    session.add(order_item)
    order.calc_preco()
    session.commit()
    return {
        'Mensagem':'Item criado com sucesso.',
        'Item_id': order_item.id,
        'Preco_pedido':order.preco
    }


@order_router.post('/pedido/remove-item-pedido/{order_item_id}')
async def remove_order_item(
        order_item_id:int,
        session:Session=Depends(pick_up_session), 
        user:User=Depends(verify_token)
    ):
    order_item = session.query(OrderItem).filter(OrderItem.id==order_item_id).first()
    order = session.query(Order).filter(Order.id==order_item.pedido).first()

    if not order_item:
        raise HTTPException(status_code=400,detail='Item do pedido não encontrado.')
    if not user.admin and user.id != order_item.order.usuario: 
        raise HTTPException(status_code=401,detail=MSG_UNAUTHORIZED)
    session.delete(order_item)
    order.calc_preco()
    session.commit()
    return {
        'mensagem':'Item removido com sucesso.',
        'qtd_itens_pedido':len(order.itens),
        'pedido': order
    }


@order_router.post('/pedido/finaliza/{order_id}')
async def complete_order(order_id:int,session:Session=Depends(pick_up_session),user:User=Depends(verify_token)):
    
    order = session.query(Order).filter(Order.id==order_id).first()

    if not order:
        raise HTTPException(status_code=400, detail='Pedido não encontrado.')
    
    if not user.admin and user.id != order.usuario:
        raise HTTPException(status_code=401, detail='Você não tem autorização para modificar este pedido.')

    order.status = 'FINALIZADO'
    session.commit()
    return {
        # Evitando lazy loading 
        'mensagem':f'Pedido n°:{order.id} finalizado com sucesso.',
        'quantidade_itens_pedido':len(order.itens),
        'pedido':order
    }

@order_router.get('/pedido/{order_id}',response_model=ResponseOrderSchema)
async def find_order(
    order_id:int,
    session:Session=Depends(pick_up_session), 
    user:User=Depends(verify_token)
    ):
    order = session.query(Order).filter(Order.id==order_id).first()
    if not order:
        raise HTTPException(status_code=400, detail='Pedido não encontrado ou não existe.')
    if not user.admin and user.id != order.usuario: 
        raise HTTPException(status_code=401, detail=MSG_UNAUTHORIZED)
    
    return order

@order_router.get('/listar/pedidos-usuario',response_model=List[ResponseOrderSchema])
async def list_orders(session:Session=Depends(pick_up_session), user:User=Depends(verify_token)):
    
    orders = session.query(Order).filter(Order.usuario==user.id).all()
 
    return orders