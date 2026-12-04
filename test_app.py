import os
import re
import subprocess
import sys
import unittest

from decimal import Decimal
from uuid import uuid4

# Ativa o ambiente de testes antes de importar a aplicação
os.environ['AURA_TESTING'] = '1'

from app import app
from models import db, Produto, Pedido, Mensagem


class TestAuraAudio(unittest.TestCase):

    def setUp(self):

        self.app = app
        self.client = self.app.test_client()

        self.contexto = self.app.app_context()
        self.contexto.push()

        db.create_all()

        produtos = [
            Produto(
                nome='Aura Pro Wireless',
                slug='pro',
                descricao='Fone premium sem fio.',
                preco=Decimal('899.90'),
                estoque=30,
                imagem='img/hero.jpg',
                cores_disponiveis='preto,prata'
            ),
            Produto(
                nome='Aura Sport',
                slug='sport',
                descricao='Fone para atividades físicas.',
                preco=Decimal('499.90'),
                estoque=40,
                imagem='img/sport.jpg',
                cores_disponiveis='preto,prata'
            ),
            Produto(
                nome='Aura Studio',
                slug='studio',
                descricao='Fone profissional.',
                preco=Decimal('1299.90'),
                estoque=20,
                imagem='img/studio.jpg',
                cores_disponiveis='madeira'
            )
        ]

        db.session.add_all(produtos)
        db.session.commit()

    def tearDown(self):

        db.session.remove()
        db.drop_all()

        self.contexto.pop()

    def dados_compra(self, **alteracoes):

        dados = {
            'nome': 'Cliente Teste',
            'email': 'cliente@example.com',
            'modelo': 'pro',
            'cor': 'preto',
            'entrega': 'sedex'
        }

        dados.update(alteracoes)

        return dados

    # TESTES DE ROTAS

    def test_01_pagina_inicial(self):

        resposta = self.client.get('/')

        self.assertEqual(resposta.status_code, 200)
        self.assertIn(b'Aura Pro Wireless', resposta.data)

    def test_02_pagina_sobre(self):

        resposta = self.client.get('/sobre')

        self.assertEqual(resposta.status_code, 200)

    def test_03_pagina_aura_pro(self):

        resposta = self.client.get('/aura-pro')

        self.assertEqual(resposta.status_code, 200)
        self.assertIn(b'899,90', resposta.data)

    def test_04_pagina_aura_sport(self):

        resposta = self.client.get('/aura-sport')

        self.assertEqual(resposta.status_code, 200)
        self.assertIn(b'499,90', resposta.data)

    def test_05_pagina_aura_studio(self):

        resposta = self.client.get('/aura-studio')

        self.assertEqual(resposta.status_code, 200)
        self.assertIn(b'1.299,90', resposta.data)

    def test_06_pagina_compra(self):

        resposta = self.client.get('/comprar')

        self.assertEqual(resposta.status_code, 200)

    def test_07_pagina_contato(self):

        resposta = self.client.get('/contato')

        self.assertEqual(resposta.status_code, 200)

    def test_08_pagina_consulta(self):

        resposta = self.client.get('/pedido')

        self.assertEqual(resposta.status_code, 200)

    # TESTES DE COMPRA

    def test_09_compra_valida(self):

        resposta = self.client.post(
            '/comprar',
            data=self.dados_compra(),
            follow_redirects=True
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(Pedido.query.count(), 1)

        pedido = Pedido.query.first()

        self.assertEqual(pedido.produto.slug, 'pro')
        self.assertEqual(pedido.cor, 'preto')
        self.assertEqual(pedido.status, 'Recebido')
        self.assertEqual(pedido.valor_total, Decimal('899.90'))

    def test_10_reducao_estoque(self):

        self.client.post(
            '/comprar',
            data=self.dados_compra()
        )

        produto = Produto.query.filter_by(slug='pro').first()

        self.assertEqual(produto.estoque, 29)

        sport = Produto.query.filter_by(slug='sport').first()
        studio = Produto.query.filter_by(slug='studio').first()

        self.assertEqual(sport.estoque, 40)
        self.assertEqual(studio.estoque, 20)

    def test_11_compra_email_invalido(self):

        self.client.post(
            '/comprar',
            data=self.dados_compra(email='email-invalido')
        )

        self.assertEqual(Pedido.query.count(), 0)

    def test_12_compra_cor_incompativel(self):

        self.client.post(
            '/comprar',
            data=self.dados_compra(
                modelo='studio',
                cor='preto'
            )
        )

        self.assertEqual(Pedido.query.count(), 0)

        produto = Produto.query.filter_by(slug='studio').first()

        self.assertEqual(produto.estoque, 20)

    def test_13_compra_sem_estoque(self):

        produto = Produto.query.filter_by(slug='pro').first()

        produto.estoque = 0

        db.session.commit()

        self.client.post(
            '/comprar',
            data=self.dados_compra()
        )

        self.assertEqual(Pedido.query.count(), 0)

        produto = Produto.query.filter_by(slug='pro').first()

        self.assertEqual(produto.estoque, 0)

    def test_14_compra_modelo_inexistente(self):

        self.client.post(
            '/comprar',
            data=self.dados_compra(modelo='inexistente')
        )

        self.assertEqual(Pedido.query.count(), 0)

    def test_15_compra_entrega_invalida(self):

        self.client.post(
            '/comprar',
            data=self.dados_compra(entrega='invalida')
        )

        self.assertEqual(Pedido.query.count(), 0)

    # TESTES DE CONTATO

    def test_16_contato_valido(self):

        resposta = self.client.post(
            '/contato',
            data={
                'nome': 'Cliente Teste',
                'email': 'cliente@example.com',
                'assunto': 'duvida',
                'mensagem': 'Gostaria de saber mais sobre o produto.',
                'novidades': 'y'
            },
            follow_redirects=True
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(Mensagem.query.count(), 1)

        mensagem = Mensagem.query.first()

        self.assertEqual(mensagem.assunto, 'duvida')
        self.assertTrue(mensagem.novidades)

    def test_17_contato_invalido(self):

        self.client.post(
            '/contato',
            data={
                'nome': 'A',
                'email': 'invalido',
                'assunto': '',
                'mensagem': 'Oi'
            }
        )

        self.assertEqual(Mensagem.query.count(), 0)

    # TESTES DE CONFIRMACAO E CONSULTA

    def test_18_confirmacao_pedido(self):

        resposta = self.client.post(
            '/comprar',
            data=self.dados_compra()
        )

        self.assertEqual(resposta.status_code, 302)

        pedido = Pedido.query.first()

        resposta = self.client.get(
            f'/confirmacao/{pedido.codigo}'
        )

        self.assertEqual(resposta.status_code, 200)

        self.assertIn(
            pedido.codigo.encode(),
            resposta.data
        )

    def test_19_consulta_pedido_existente(self):

        self.client.post(
            '/comprar',
            data=self.dados_compra()
        )

        pedido = Pedido.query.first()

        resposta = self.client.post(
            '/pedido',
            data={'codigo': pedido.codigo}
        )

        self.assertEqual(resposta.status_code, 200)

        self.assertIn(
            b'Detalhes do pedido',
            resposta.data
        )

        self.assertIn(
            pedido.codigo.encode(),
            resposta.data
        )

    def test_20_consulta_pedido_inexistente(self):

        resposta = self.client.post(
            '/pedido',
            data={'codigo': str(uuid4())}
        )

        self.assertEqual(resposta.status_code, 200)

        self.assertIn(
            b'Nenhum pedido encontrado',
            resposta.data
        )

    def test_21_consulta_codigo_invalido(self):

        resposta = self.client.post(
            '/pedido',
            data={'codigo': '123456'}
        )

        self.assertEqual(resposta.status_code, 200)

        self.assertIn(
            'Informe um código de pedido válido.'.encode(),
            resposta.data
        )

    def test_22_confirmacao_inexistente(self):

        resposta = self.client.get(
            f'/confirmacao/{uuid4()}'
        )

        self.assertEqual(resposta.status_code, 404)

    def test_23_rota_inexistente(self):

        resposta = self.client.get('/pagina-inexistente')

        self.assertEqual(resposta.status_code, 404)

    def test_24_privacidade_pedido(self):

        self.client.post(
            '/comprar',
            data=self.dados_compra()
        )

        pedido = Pedido.query.first()

        resposta = self.client.get(
            f'/confirmacao/{pedido.codigo}'
        )

        self.assertNotIn(
            b'cliente@example.com',
            resposta.data
        )

        self.assertNotIn(
            b'Cliente Teste',
            resposta.data
        )

        resposta = self.client.post(
            '/pedido',
            data={'codigo': pedido.codigo}
        )

        self.assertNotIn(
            b'cliente@example.com',
            resposta.data
        )

        self.assertNotIn(
            b'Cliente Teste',
            resposta.data
        )

    def test_25_preselecao_modelo_sem_estoque(self):

        produto = Produto.query.filter_by(slug='pro').first()

        produto.estoque = 0

        db.session.commit()

        resposta = self.client.get('/comprar?modelo=pro')

        self.assertEqual(resposta.status_code, 200)

        # O modelo sem estoque não deve vir selecionado
        opcao_pro = re.search(rb'<option value="pro"[^>]*>', resposta.data).group()

        self.assertNotIn(b'selected', opcao_pro)

        # Um modelo com estoque continua sendo pré-selecionado
        resposta = self.client.get('/comprar?modelo=sport')

        opcao_sport = re.search(rb'<option value="sport"[^>]*>', resposta.data).group()

        self.assertIn(b'selected', opcao_sport)

    def test_26_consulta_codigo_com_espacos(self):

        self.client.post(
            '/comprar',
            data=self.dados_compra()
        )

        pedido = Pedido.query.first()

        resposta = self.client.post(
            '/pedido',
            data={'codigo': f'  {pedido.codigo} \n'}
        )

        self.assertEqual(resposta.status_code, 200)

        self.assertIn(
            b'Detalhes do pedido',
            resposta.data
        )

    # TESTES DA COMPARAÇÃO E DA PÁGINA 404

    def test_27_pagina_comparar(self):

        resposta = self.client.get('/comparar')

        self.assertEqual(resposta.status_code, 200)

        html = resposta.get_data(as_text=True)

        # Os 3 produtos cadastrados aparecem lado a lado, com preço formatado
        for nome, preco in [
            ('Aura Pro Wireless', '899,90'),
            ('Aura Sport', '499,90'),
            ('Aura Studio', '1.299,90')
        ]:
            self.assertIn(nome, html)
            self.assertIn(preco, html)

        # Cada produto com estoque tem seu botão "Comprar" já apontando para o modelo
        for slug in ['pro', 'sport', 'studio']:
            self.assertIn(f'/comprar?modelo={slug}', html)

    def test_28_comparar_produto_sem_estoque(self):

        produto = Produto.query.filter_by(slug='studio').first()

        produto.estoque = 0

        db.session.commit()

        resposta = self.client.get('/comparar')

        html = resposta.get_data(as_text=True)

        self.assertEqual(resposta.status_code, 200)

        # Sem estoque: botão desabilitado e sem link de compra para o modelo
        self.assertIn('Indisponível', html)
        self.assertNotIn('/comprar?modelo=studio', html)

    def test_29_pagina_404_personalizada(self):

        resposta = self.client.get('/rota-que-nao-existe')

        self.assertEqual(resposta.status_code, 404)

        html = resposta.get_data(as_text=True)

        self.assertIn('Página não encontrada', html)
        self.assertIn('Voltar para a Home', html)
    # TESTES DE CANCELAMENTO DE PEDIDO

    def test_30_cancelamento_valido(self):

        # Realiza uma compra
        self.client.post(
            '/comprar',
            data=self.dados_compra()
        )

        pedido = Pedido.query.first()

        produto = Produto.query.filter_by(slug='pro').first()

        # Confirma o estoque após a compra
        self.assertEqual(produto.estoque, 29)

        # Cancela o pedido
        resposta = self.client.post(
            f'/pedido/{pedido.codigo}/cancelar',
            follow_redirects=True
        )

        self.assertEqual(resposta.status_code, 200)

        # Atualiza os dados do pedido e do produto
        db.session.refresh(pedido)
        db.session.refresh(produto)

        # Verifica o novo status
        self.assertEqual(pedido.status, 'Cancelado')

        # Verifica a devolução ao estoque
        self.assertEqual(produto.estoque, 30)

    def test_31_cancelamento_repetido(self):

        # Realiza uma compra
        self.client.post(
            '/comprar',
            data=self.dados_compra()
        )

        pedido = Pedido.query.first()

        produto = Produto.query.filter_by(slug='pro').first()

        # Primeiro cancelamento
        self.client.post(
            f'/pedido/{pedido.codigo}/cancelar'
        )

        db.session.refresh(pedido)
        db.session.refresh(produto)

        estoque_apos_cancelamento = produto.estoque

        # Segundo cancelamento
        resposta = self.client.post(
            f'/pedido/{pedido.codigo}/cancelar',
            follow_redirects=True
        )

        self.assertEqual(resposta.status_code, 200)

        db.session.refresh(pedido)
        db.session.refresh(produto)

        # O pedido continua cancelado
        self.assertEqual(pedido.status, 'Cancelado')

        # O estoque não pode aumentar novamente
        self.assertEqual(
            produto.estoque,
            estoque_apos_cancelamento
        )

    def test_32_cancelamento_pedido_inexistente(self):

        codigo_inexistente = str(uuid4())

        resposta = self.client.post(
            f'/pedido/{codigo_inexistente}/cancelar'
        )

        self.assertEqual(resposta.status_code, 404)

        self.assertEqual(Pedido.query.count(), 0)

    # TESTES DO FILTRO DE CORES E BADGE DE STATUS

    def test_33_filtro_nome_cor(self):

        filtro = self.app.jinja_env.filters['nome_cor']

        self.assertEqual(filtro('preto'), 'Preto Absoluto')
        self.assertEqual(filtro('prata'), 'Prata Lunar')
        self.assertEqual(filtro('madeira'), 'Madeira de Nogueira')
        self.assertEqual(filtro('azul'), 'Azul')
        self.assertEqual(filtro(''), '')

        # Verifica renderização nas páginas de produto e comparação
        resposta_pro = self.client.get('/aura-pro')
        html_pro = resposta_pro.get_data(as_text=True)
        self.assertIn('Preto Absoluto', html_pro)
        self.assertIn('Prata Lunar', html_pro)

        resposta_studio = self.client.get('/aura-studio')
        self.assertIn('Madeira de Nogueira', resposta_studio.get_data(as_text=True))

        resposta_comparar = self.client.get('/comparar')
        html_comparar = resposta_comparar.get_data(as_text=True)
        self.assertIn('Preto Absoluto', html_comparar)
        self.assertIn('Prata Lunar', html_comparar)
        self.assertIn('Madeira de Nogueira', html_comparar)

    def test_34_badge_status_confirmacao_cancelado(self):

        self.client.post(
            '/comprar',
            data=self.dados_compra()
        )

        pedido = Pedido.query.first()

        self.client.post(f'/pedido/{pedido.codigo}/cancelar')

        resposta = self.client.get(f'/confirmacao/{pedido.codigo}')
        html = resposta.get_data(as_text=True)

        self.assertEqual(resposta.status_code, 200)
        self.assertIn('Preto Absoluto', html)
        self.assertIn('badge bg-danger', html)
        self.assertNotIn('badge bg-success', html)

    # TESTES DE CONFIGURAÇÃO DE PRODUÇÃO

    def test_35_secret_key_ausente_gera_runtime_error(self):

        env = os.environ.copy()
        env['SECRET_KEY'] = ''
        env['AURA_TESTING'] = '1'

        resultado = subprocess.run(
            [sys.executable, '-c', 'import app'],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            env=env,
            capture_output=True,
            text=True
        )

        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn('RuntimeError', resultado.stderr)
        self.assertIn('SECRET_KEY', resultado.stderr)

    def test_36_database_url_padrao_absoluto(self):

        env = os.environ.copy()
        env['SECRET_KEY'] = 'chave-teste-producao'
        env['DATABASE_URL'] = ''
        env.pop('AURA_TESTING', None)

        resultado = subprocess.run(
            [
                sys.executable,
                '-c',
                "import app; print(app.app.config['SQLALCHEMY_DATABASE_URI'])"
            ],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            env=env,
            capture_output=True,
            text=True
        )

        self.assertEqual(resultado.returncode, 0, resultado.stderr)

        uri = resultado.stdout.strip()

        self.assertTrue(uri.startswith('sqlite:///'))
        self.assertTrue(uri.endswith('/instance/aura.db'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
