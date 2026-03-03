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
    """
        Cria um novo pedido relacionado ao usuário autenticado.
       
        O pedido será automaticamente associado ao usuário do token JWT.
        retorna:
        - **200**: Pedido criado com sucesso
        - **401**: Usuário não autenticado
    """

    novo_pedido = Order(usuario=user.id)
    session.add(novo_pedido)
    session.commit()
    return {'mensagem':f'Pedido criado com sucesso. ID do pedido: {novo_pedido.id}'}

@order_router.post('/pedido/cancelar/{order_id}')
async def cancel_order(order_id:int,session:Session=Depends(pick_up_session),user:User=Depends(verify_token)):
    ''' 
        Cancela um pedido específico pelo ID.

        O pedido deve pertencer ao usuário autenticado ou o usuário deve possuir permissão de administrador.

        Parâmetros:
        - **order_id**: ID do pedido a ser cancelado.

        retorna:
        - **200**: Pedido cancelado com sucesso.
        - **401**: Não é o dono pedido e não possui permissão de administrador.
        - **404**: Pedido não encontrado.
    '''
    
    order = session.query(Order).filter(Order.id==order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail='Pedido não encontrado.')
    
    if not user.admin and user.id != order.usuario:
        raise HTTPException(status_code=401, detail='Você não tem autorização para modificar este pedido.')

    order.status = 'CANCELADO'
    session.commit()
    return {
        # Evitando lazy loading 
        'Mensagem':f'Pedido n°:{order.id}.Cancelado com sucesso.',
        'Pedido':order
    }


@order_router.get('/listar',response_model=List[ResponseOrderSchema])
async def list_orders(session:Session=Depends(pick_up_session), user:User=Depends(verify_token)):
    '''
        Lista todos os pedidos cadastrados no sistema.

        Apenas usuários com permissão de administrador podem acessar esta rota.

        retorna:
        - **200**: Lista de pedidos em formato JSON .
        - **401**: Usuário não autenticado.
        - **403**: Usuário autenticado,mas sem permissão de administrador.
    '''


    if not user.admin: 
        raise HTTPException(status_code=403, detail=MSG_UNAUTHORIZED)
    
    orders = session.query(Order).all()

    return orders


@order_router.post('/pedido/add-item-pedido/{order_id}')
async def add_order_item(
        order_id:int,order_item_schema:OrderItemSchema, 
        session:Session=Depends(pick_up_session), 
        user:User=Depends(verify_token)
    ):
    '''
        Adiciona item a um pedido específico pelo ID.

        O pedido deve pertencer ao usuário autenticado ou o usuário deve possuir permissão de administrador.

        Parâmetros:
        - **order_id**: ID do pedido ao qual o item será adicionado.

        Retorna:
        - **200**: Item adicionado com sucesso.
        - **401**: Usuário não autenticado.
        - **403**: Usuário autenticado, mas não é dono do pedido e não possui permissão de administrador.
        - **404**: Pedido não encontrado.
    '''

    order = session.query(Order).filter(Order.id==order_id).first()

    if not order:
        raise HTTPException(status_code=404,detail='Pedido não encontrado.')
    if not user.admin and user.id != order.usuario: 
        raise HTTPException(status_code=403,detail=MSG_UNAUTHORIZED)
    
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

    '''
        Remove  um item específico do pedido pelo ID do item.

        O usuário deve ser o dono do pedido ou possui permissão de administrador.

        Parâmetros:
        - **order_item_id**: ID do item que será removido do pedido.

        Retorna:
        - **200**: Item removido com sucesso.
        - **401**: Usuário não autênticado.
        - **403**: Usuário não é dono do pedido e não possui permissão de administrador.
        - **404**: Pedido ou Item não encontrado.
    
    '''


    order_item = session.query(OrderItem).filter(OrderItem.id==order_item_id).first()
    order = session.query(Order).filter(Order.id==order_item.pedido).first()
    if not order:
        raise HTTPException(status_code=404,detail='Pedido ou Item não encontrado.')
    if not user.admin and user.id != order_item.order.usuario: 
        raise HTTPException(status_code=403,detail=MSG_UNAUTHORIZED)
    session.delete(order_item)
    order.calc_preco()
    session.commit()
    return {
        'mensagem':'Item removido com sucesso.',
        'pedido': order
    }


@order_router.post('/pedido/finaliza/{order_id}')
async def complete_order(order_id:int,session:Session=Depends(pick_up_session),user:User=Depends(verify_token)):
    """
        Finaliza um pedido específico pelo ID.

        O pedido deve pertencer ao usuário autenticado ou o usuário deve possuir permissão de administrador.

        Parâmetros:
        - **order_id**: ID do pedido a ser finzalizado.

        retorna:
        - **200**: Pedido finzalizado com sucesso.
        - **401**: Não é o dono pedido e não possui permissão de administrador.
        - **404**: Pedido não encontrado.
    """
    
    order = session.query(Order).filter(Order.id==order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail='Pedido não encontrado.')
    
    if not user.admin and user.id != order.usuario:
        raise HTTPException(status_code=403, detail='Você não tem autorização para modificar este pedido.')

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
    '''
        Busca um pedido específico pelo ID.

        O usuário deve ser dono do pedido ou ter permissão de administrador.

        Parâmetros:
        - **order_id**: ID do pedido a ser retornado.

        Retorna:
        - **200**: Pedido em formato JSON.
        - **401**: Usuário não autenticado.
        - **403**: Usuário autenticado, mas não é dono do pedido e não tem permissão de administrador.
        - **404**: Pedido não encontrado.
    '''


    order = session.query(Order).filter(Order.id==order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail='Pedido não encontrado ou não existe.')
    if not user.admin and user.id != order.usuario: 
        raise HTTPException(status_code=403, detail=MSG_UNAUTHORIZED)
    
    return order

@order_router.get('/listar/pedidos-usuario',response_model=List[ResponseOrderSchema])
async def list_orders(session:Session=Depends(pick_up_session), user:User=Depends(verify_token)):
    '''
        Lista todos os pedidos cadastrados do usuário autenticado.

        Apenas pedidos pertencentes ao usuário do token JWT serão retornados.

        Retorna:
        - **200**: Lista de pedidos em formato JSON .
        - **401**: Usuário não autenticado.
    '''
    
    orders = session.query(Order).filter(Order.usuario==user.id).all()
 
    return orders