import os
import logging

from logging.handlers import RotatingFileHandler

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from dotenv import load_dotenv
from sqlalchemy.exc import SQLAlchemyError

from models import db, Produto, Pedido, Mensagem
from forms import (
    CompraForm,
    ContatoForm,
    ConsultaForm,
    CancelarPedidoForm
)


# ---------- Configuração da aplicação ----------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BASE_DIR, '.env'))

app = Flask(__name__)

secret_key = os.getenv('SECRET_KEY')

if not secret_key or not secret_key.strip():
    raise RuntimeError(
        'A variável de ambiente SECRET_KEY não foi configurada. '
        'Defina SECRET_KEY no arquivo .env antes de iniciar a aplicação.'
    )

app.config['SECRET_KEY'] = secret_key

diretorio_instancia = os.path.join(BASE_DIR, 'instance')
caminho_banco_padrao = os.path.join(diretorio_instancia, 'aura.db')
uri_banco_padrao = f"sqlite:///{caminho_banco_padrao.replace(os.sep, '/')}"

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Configuração exclusiva para testes automatizados
if os.getenv('AURA_TESTING') == '1':
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI='sqlite:///:memory:',
        WTF_CSRF_ENABLED=False
    )
else:
    os.makedirs(diretorio_instancia, exist_ok=True)
    app.config['SQLALCHEMY_DATABASE_URI'] = (
        os.getenv('DATABASE_URL') or uri_banco_padrao
    )

db.init_app(app)


# ---------- Configuração de logging ----------

diretorio_logs = os.path.join(app.root_path, 'logs')

os.makedirs(diretorio_logs, exist_ok=True)

file_handler = RotatingFileHandler(
    os.path.join(diretorio_logs, 'aura.log'),
    maxBytes=1024 * 1024,
    backupCount=3,
    encoding='utf-8'
)

file_handler.setFormatter(
    logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
)

file_handler.setLevel(logging.DEBUG)

app.logger.addHandler(file_handler)
app.logger.setLevel(logging.DEBUG)


# ---------- Formatação monetária ----------

@app.template_filter('moeda')
def formatar_moeda(valor):

    valor_formatado = f'{valor:,.2f}'

    valor_formatado = (
        valor_formatado
        .replace(',', 'X')
        .replace('.', ',')
        .replace('X', '.')
    )

    return f'R$ {valor_formatado}'


# ---------- Formatação de nomes de cores ----------

@app.template_filter('nome_cor')
def formatar_nome_cor(cor):

    nomes = {
        'preto': 'Preto Absoluto',
        'prata': 'Prata Lunar',
        'madeira': 'Madeira de Nogueira'
    }

    if not cor:
        return ''

    return nomes.get(cor, cor.capitalize())


# ---------- Página inicial ----------

@app.route('/')
def index():

    produtos = Produto.query.order_by(Produto.id).all()

    app.logger.debug('Página inicial acessada.')

    return render_template(
        'index.html',
        produtos=produtos
    )


# ---------- Página institucional ----------

@app.route('/sobre')
def sobre():

    app.logger.debug('Página "Sobre" acessada.')

    return render_template('sobre.html')


# ---------- Páginas dos produtos ----------

@app.route('/aura-pro')
def aura_pro():

    app.logger.debug(
        'Página de produto acessada. Rota: %s | Slug: %s',
        request.path,
        'pro'
    )

    produto = Produto.query.filter_by(
        slug='pro'
    ).first_or_404()

    app.logger.debug(
        'Produto carregado. ID: %s | Estoque: %s',
        produto.id,
        produto.estoque
    )

    return render_template(
        'aura_pro.html',
        produto=produto
    )


@app.route('/aura-sport')
def aura_sport():

    app.logger.debug(
        'Página de produto acessada. Rota: %s | Slug: %s',
        request.path,
        'sport'
    )

    produto = Produto.query.filter_by(
        slug='sport'
    ).first_or_404()

    app.logger.debug(
        'Produto carregado. ID: %s | Estoque: %s',
        produto.id,
        produto.estoque
    )

    return render_template(
        'aura_sport.html',
        produto=produto
    )


@app.route('/aura-studio')
def aura_studio():

    app.logger.debug(
        'Página de produto acessada. Rota: %s | Slug: %s',
        request.path,
        'studio'
    )

    produto = Produto.query.filter_by(
        slug='studio'
    ).first_or_404()

    app.logger.debug(
        'Produto carregado. ID: %s | Estoque: %s',
        produto.id,
        produto.estoque
    )

    return render_template(
        'aura_studio.html',
        produto=produto
    )


# ---------- Comparação de modelos ----------

@app.route('/comparar')
def comparar():

    produtos = Produto.query.order_by(Produto.id).all()

    app.logger.debug(
        'Página de comparação acessada. Produtos carregados: %s',
        len(produtos)
    )

    return render_template(
        'comparar.html',
        produtos=produtos
    )


# ---------- Realização de pedidos ----------

@app.route('/comprar', methods=['GET', 'POST'])
def comprar():

    app.logger.debug(
        'Rota /comprar acessada. Método: %s',
        request.method
    )

    form = CompraForm()

    produtos = Produto.query.order_by(
        Produto.id
    ).all()

    form.modelo.choices = [
        ('', 'Selecione um modelo...')
    ] + [
        (produto.slug, produto.nome)
        for produto in produtos
    ]

    # Pré-seleciona o produto indicado na URL, se houver estoque
    if request.method == 'GET':

        modelo = request.args.get('modelo')

        if modelo in [p.slug for p in produtos if p.estoque > 0]:

            form.modelo.data = modelo

            app.logger.debug(
                'Modelo pré-selecionado pela URL: %s',
                modelo
            )

        elif modelo:

            # %r evita que quebras de linha na URL "poluam" o log
            app.logger.debug(
                'Modelo da URL ignorado (inexistente ou sem estoque): %r',
                modelo
            )

    # Validação do formulário enviado
    if form.validate_on_submit():

        # Registra só dados do produto, nunca nome/e-mail do cliente
        app.logger.debug(
            'Formulário de compra válido. Modelo: %s | Cor: %s | Entrega: %s',
            form.modelo.data,
            form.cor.data,
            form.entrega.data
        )

        produto = Produto.query.filter_by(
            slug=form.modelo.data
        ).first()

        if produto is None:

            flash('Produto não encontrado.', 'danger')

        elif form.cor.data not in produto.listar_cores():

            flash(
                'A cor selecionada não está disponível para esse modelo.',
                'danger'
            )

        elif produto.estoque <= 0:

            flash(
                'Este produto está sem estoque.',
                'warning'
            )

        else:

            try:

                # Atualização condicional para evitar estoque negativo
                quantidade_atualizada = (
                    Produto.query
                    .filter(
                        Produto.id == produto.id,
                        Produto.estoque > 0
                    )
                    .update({
                        Produto.estoque: Produto.estoque - 1
                    })
                )

                if quantidade_atualizada == 0:

                    db.session.rollback()

                    flash(
                        'Este produto está sem estoque.',
                        'warning'
                    )

                    return render_template(
                        'comprar.html',
                        form=form,
                        produtos=produtos
                    )

                pedido = Pedido(
                    nome_cliente=form.nome.data.strip(),
                    email=form.email.data.strip(),
                    produto_id=produto.id,
                    cor=form.cor.data,
                    entrega=form.entrega.data,
                    valor_total=produto.preco
                )

                db.session.add(pedido)

                db.session.commit()

                app.logger.info(
                    'Pedido registrado com sucesso. ID: %s',
                    pedido.id
                )

                return redirect(
                    url_for(
                        'confirmacao',
                        codigo=pedido.codigo
                    )
                )

            except SQLAlchemyError:

                db.session.rollback()

                app.logger.error(
                    'Erro ao registrar pedido.',
                    exc_info=True
                )

                flash(
                    'Não foi possível registrar o pedido. Tente novamente.',
                    'danger'
                )

    elif request.method == 'POST':

        app.logger.warning(
            'Formulário de compra inválido.'
        )

        app.logger.debug(
            'Campos com erro na compra: %s',
            list(form.errors.keys())
        )

    return render_template(
        'comprar.html',
        form=form,
        produtos=produtos
    )


# ---------- Formulário de contato ----------

@app.route('/contato', methods=['GET', 'POST'])
def contato():

    app.logger.debug(
        'Rota /contato acessada. Método: %s',
        request.method
    )

    form = ContatoForm()

    if form.validate_on_submit():

        app.logger.debug(
            'Formulário de contato válido. Assunto: %s | Novidades: %s',
            form.assunto.data,
            form.novidades.data
        )

        try:

            mensagem = Mensagem(
                nome=form.nome.data.strip(),
                email=form.email.data.strip(),
                assunto=form.assunto.data,
                mensagem=form.mensagem.data.strip(),
                novidades=form.novidades.data
            )

            db.session.add(mensagem)

            db.session.commit()

            app.logger.info(
                'Mensagem registrada com sucesso. ID: %s',
                mensagem.id
            )

            flash(
                'Sua mensagem foi enviada com sucesso!',
                'success'
            )

            return redirect(url_for('contato'))

        except SQLAlchemyError:

            db.session.rollback()

            app.logger.error(
                'Erro ao registrar mensagem.',
                exc_info=True
            )

            flash(
                'Não foi possível enviar a mensagem. Tente novamente.',
                'danger'
            )

    elif request.method == 'POST':

        app.logger.warning(
            'Formulário de contato inválido.'
        )

        app.logger.debug(
            'Campos com erro no contato: %s',
            list(form.errors.keys())
        )

    return render_template(
        'contato.html',
        form=form
    )


# ---------- Confirmação de pedido ----------

@app.route('/confirmacao/<codigo>')
def confirmacao(codigo):

    # O código do pedido funciona como "senha" de acesso, por isso não é logado
    app.logger.debug('Rota /confirmacao acessada.')

    pedido = Pedido.query.filter_by(
        codigo=codigo
    ).first_or_404()

    app.logger.debug(
        'Confirmação exibida. Pedido ID: %s | Status: %s',
        pedido.id,
        pedido.status
    )

    return render_template(
        'confirmacao.html',
        pedido=pedido
    )


# ---------- Consulta de pedido ----------

@app.route('/pedido', methods=['GET', 'POST'])
def consultar_pedido():

    app.logger.debug(
        'Rota /pedido acessada. Método: %s',
        request.method
    )

    form = ConsultaForm()
    cancelar_form = CancelarPedidoForm()

    pedido = None

    if form.validate_on_submit():

        pedido = Pedido.query.filter_by(
            codigo=form.codigo.data
        ).first()

        if pedido is None:

            flash(
                'Nenhum pedido encontrado com esse código.',
                'warning'
            )

            app.logger.info(
                'Consulta de pedido sem resultado.'
            )

        else:

            app.logger.info(
                'Pedido consultado. ID: %s',
                pedido.id
            )

    elif request.method == 'POST':

        app.logger.warning(
            'Formulário de consulta inválido.'
        )

        app.logger.debug(
            'Campos com erro na consulta: %s',
            list(form.errors.keys())
        )

    return render_template(
        'pedido.html',
        form=form,
        cancelar_form=cancelar_form,
        pedido=pedido
    )

# ---------- Cancelamento de pedido ----------

@app.route('/pedido/<codigo>/cancelar', methods=['POST'])
def cancelar_pedido(codigo):

    app.logger.debug('Rota /pedido/<codigo>/cancelar acessada.')

    form = CancelarPedidoForm()

    if form.validate_on_submit():

        pedido = Pedido.query.filter_by(
            codigo=codigo
        ).first_or_404()

        if pedido.status != 'Recebido':

            app.logger.warning(
                'Tentativa de cancelamento de pedido já processado. ID: %s | Status: %s',
                pedido.id,
                pedido.status
            )

            flash(
                'Este pedido não pode mais ser cancelado.',
                'warning'
            )

            return redirect(url_for('consultar_pedido'))

        try:

            pedido.status = 'Cancelado'
            pedido.produto.estoque += 1

            db.session.commit()

            app.logger.info(
                'Pedido cancelado. ID: %s',
                pedido.id
            )

            flash(
                'Pedido cancelado com sucesso.',
                'success'
            )

        except SQLAlchemyError:

            db.session.rollback()

            app.logger.error(
                'Erro ao cancelar pedido. ID: %s',
                pedido.id,
                exc_info=True
            )

            flash(
                'Não foi possível cancelar o pedido. Tente novamente.',
                'danger'
            )

    else:

        app.logger.warning(
            'Solicitação de cancelamento inválida.'
        )

        flash(
            'Não foi possível validar a solicitação de cancelamento.',
            'warning'
        )

    return redirect(url_for('consultar_pedido'))

# ---------- Páginas de erro personalizadas ----------

@app.errorhandler(404)
def pagina_nao_encontrada(erro):

    app.logger.warning(
        'Página não encontrada (404): %r',
        request.path
    )

    return render_template('404.html'), 404


@app.errorhandler(500)
def erro_interno(erro):

    # Desfaz qualquer transação pela metade para não travar o banco
    db.session.rollback()

    app.logger.error(
        'Erro interno (500) em %r',
        request.path,
        exc_info=True
    )

    return render_template('500.html'), 500


# ---------- Execução da aplicação ----------

if __name__ == '__main__':
    app.run(debug=os.getenv('FLASK_DEBUG', '0') == '1')
