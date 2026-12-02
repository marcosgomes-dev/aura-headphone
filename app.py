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
from forms import CompraForm, ContatoForm, ConsultaForm


# ---------- Configuração da aplicação ----------

load_dotenv()

app = Flask(__name__)

app.config['SECRET_KEY'] = os.environ['SECRET_KEY']

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL',
    'sqlite:///aura.db'
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Configuração exclusiva para testes automatizados
if os.getenv('AURA_TESTING') == '1':
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI='sqlite:///:memory:',
        WTF_CSRF_ENABLED=False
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

    return render_template('sobre.html')


# ---------- Páginas dos produtos ----------

@app.route('/aura-pro')
def aura_pro():

    produto = Produto.query.filter_by(
        slug='pro'
    ).first_or_404()

    return render_template(
        'aura_pro.html',
        produto=produto
    )


@app.route('/aura-sport')
def aura_sport():

    produto = Produto.query.filter_by(
        slug='sport'
    ).first_or_404()

    return render_template(
        'aura_sport.html',
        produto=produto
    )


@app.route('/aura-studio')
def aura_studio():

    produto = Produto.query.filter_by(
        slug='studio'
    ).first_or_404()

    return render_template(
        'aura_studio.html',
        produto=produto
    )


# ---------- Realização de pedidos ----------

@app.route('/comprar', methods=['GET', 'POST'])
def comprar():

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

    # Validação do formulário enviado
    if form.validate_on_submit():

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

    return render_template(
        'comprar.html',
        form=form,
        produtos=produtos
    )


# ---------- Formulário de contato ----------

@app.route('/contato', methods=['GET', 'POST'])
def contato():

    form = ContatoForm()

    if form.validate_on_submit():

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

    return render_template(
        'contato.html',
        form=form
    )


# ---------- Confirmação de pedido ----------

@app.route('/confirmacao/<codigo>')
def confirmacao(codigo):

    pedido = Pedido.query.filter_by(
        codigo=codigo
    ).first_or_404()

    return render_template(
        'confirmacao.html',
        pedido=pedido
    )


# ---------- Consulta de pedido ----------

@app.route('/pedido', methods=['GET', 'POST'])
def consultar_pedido():

    form = ConsultaForm()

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

    return render_template(
        'pedido.html',
        form=form,
        pedido=pedido
    )


# ---------- Execução da aplicação ----------

if __name__ == '__main__':
    app.run(debug=os.getenv('FLASK_DEBUG', '0') == '1')