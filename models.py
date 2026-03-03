from sqlalchemy import (
    create_engine, Column, String, 
    Integer, Boolean,Float, ForeignKey
    )
from sqlalchemy.orm import declarative_base,relationship
from sqlalchemy_utils.types import ChoiceType


# Criar Engine do db
db = create_engine('sqlite:///banco.db')
# Criar a base do db
Base = declarative_base()

# Criar as classes/Tabelas do db

class User(Base):
    __tablename__ = 'usuarios'

    # Fields
    id = Column('id',Integer,primary_key=True, autoincrement=True)
    nome = Column('nome',String,nullable=False)
    email = Column('email', String, unique=True,nullable=False)
    senha = Column('senha', String,nullable=False)
    ativo = Column('ativo', Boolean,default=True)
    admin = Column('admin', Boolean, default=False)

    # Init
    def __init__(self,nome:str, email:str,senha:str,ativo:bool=True,admin:bool=False):
        self.nome = nome
        self.email = email
        self.senha = senha
        self.ativo = ativo
        self.admin = admin

class Order(Base):

    __tablename__ = 'pedidos'
    
    # Fields
    id = Column('id',Integer,primary_key=True, autoincrement=True)
    status = Column('status', String)
    usuario = Column('usuario', ForeignKey('usuarios.id'),nullable=False)
    preco = Column('preco',Float(2))
    itens = relationship('OrderItem',cascade='all, delete',)

    # Init
    def __init__(self,usuario, status:str='PENDENTE',preco:float=0):
        self.usuario = usuario
        self.status = status
        self.preco = preco

    def calc_preco(self):
        self.preco = sum(item.preco_unitario * item.quantidade for item in self.itens)

class OrderItem(Base): 
    __tablename__ = 'pedido_itens'

    # TAMANHO_PEDIDO = (
    #     ('P','PEQUENA'),
    #     ('M','MEDIA'),
    #     ('G','GRANDE'),
    #     ('GG','GIGANTE'),
    # )

    # Fields
    id = Column('id',Integer,primary_key=True,autoincrement=True)
    quantidade = Column('quantidade',Integer)
    sabor = Column('sabor',String)
    tamanho = Column('tamanho', String)
    preco_unitario = Column('preco unitario',Float(2))
    pedido = Column('pedido', ForeignKey('pedidos.id'),nullable=False)

    def __init__(self,quantidade:int,sabor:str, preco_unitario:float, tamanho:str, pedido):
        self.quantidade =quantidade
        self.sabor = sabor
        self.tamanho = tamanho
        self.preco_unitario = preco_unitario
        self.pedido =pedido



# Executa a criação dos metadados do seu db (cria efetivamente o db)