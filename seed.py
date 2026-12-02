from decimal import Decimal

from app import app
from models import db, Produto


def popular_banco():

    produtos = [
        {
            'nome': 'Aura Pro Wireless',
            'slug': 'pro',
            'descricao': 'Fone sem fio com cancelamento de ruído ativo, bateria de 40 horas e design premium.',
            'preco': Decimal('899.90'),
            'estoque': 30,
            'imagem': 'img/hero.jpg',
            'cores_disponiveis': 'preto,prata'
        },
        {
            'nome': 'Aura Sport',
            'slug': 'sport',
            'descricao': 'Fone sem fio resistente à água, desenvolvido para atividades físicas.',
            'preco': Decimal('499.90'),
            'estoque': 40,
            'imagem': 'img/sport.jpg',
            'cores_disponiveis': 'preto,prata'
        },
        {
            'nome': 'Aura Studio',
            'slug': 'studio',
            'descricao': 'Fone desenvolvido para profissionais de áudio, com drivers de 50 mm e acabamento em madeira.',
            'preco': Decimal('1299.90'),
            'estoque': 20,
            'imagem': 'img/studio.jpg',
            'cores_disponiveis': 'madeira'
        }
    ]

    with app.app_context():

        db.create_all()

        try:

            for dados in produtos:

                produto_existente = Produto.query.filter_by(
                    slug=dados['slug']
                ).first()

                if produto_existente is None:

                    produto = Produto(**dados)

                    db.session.add(produto)

                    print(f"Produto cadastrado: {dados['nome']}")

                else:

                    print(f"Produto já cadastrado: {dados['nome']}")

            db.session.commit()

            print('Banco de dados populado com sucesso!')

        except Exception:

            db.session.rollback()

            raise

if __name__ == '__main__':
    popular_banco()