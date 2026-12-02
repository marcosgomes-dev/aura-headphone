from datetime import datetime, timezone
from uuid import uuid4
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Produto(db.Model):

    __tablename__ = 'produtos'

    id = db.Column(db.Integer, primary_key=True)

    nome = db.Column(db.String(100), nullable=False)

    slug = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    descricao = db.Column(db.Text, nullable=False)

    preco = db.Column(db.Numeric(10, 2), nullable=False)

    estoque = db.Column(db.Integer, nullable=False, default=0)

    imagem = db.Column(db.String(200), nullable=False)

    cores_disponiveis = db.Column(
        db.String(100),
        nullable=False
    )

    pedidos = db.relationship(
        'Pedido',
        back_populates='produto'
    )

    __table_args__ = (
        db.CheckConstraint('preco >= 0', name='ck_produto_preco'),
        db.CheckConstraint('estoque >= 0', name='ck_produto_estoque'),
    )

    def listar_cores(self):
        return self.cores_disponiveis.split(',')

    def __repr__(self):
        return f'<Produto {self.nome}>'


class Pedido(db.Model):

    __tablename__ = 'pedidos'

    id = db.Column(db.Integer, primary_key=True)

    codigo = db.Column(
        db.String(36),
        unique=True,
        nullable=False,
        default=lambda: str(uuid4())
    )

    nome_cliente = db.Column(db.String(150), nullable=False)

    email = db.Column(db.String(150), nullable=False)

    produto_id = db.Column(
        db.Integer,
        db.ForeignKey('produtos.id'),
        nullable=False
    )

    cor = db.Column(db.String(50), nullable=False)

    entrega = db.Column(db.String(20), nullable=False)

    valor_total = db.Column(db.Numeric(10, 2), nullable=False)

    status = db.Column(
        db.String(30),
        nullable=False,
        default='Recebido'
    )

    data_pedido = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    produto = db.relationship(
        'Produto',
        back_populates='pedidos'
    )

    __table_args__ = (
        db.CheckConstraint(
            "entrega IN ('sedex', 'pac')",
            name='ck_pedido_entrega'
        ),
        db.CheckConstraint(
            'valor_total >= 0',
            name='ck_pedido_valor'
        ),
    )

    def __repr__(self):
        return f'<Pedido {self.codigo}>'


class Mensagem(db.Model):

    __tablename__ = 'mensagens'

    id = db.Column(db.Integer, primary_key=True)

    nome = db.Column(db.String(150), nullable=False)

    email = db.Column(db.String(150), nullable=False)

    assunto = db.Column(db.String(50), nullable=False)

    mensagem = db.Column(db.String(500), nullable=False)

    novidades = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    data_envio = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self):
        return f'<Mensagem {self.id}>'