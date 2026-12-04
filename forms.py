from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    EmailField,
    SelectField,
    RadioField,
    TextAreaField,
    BooleanField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    Email,
    Length,
    ValidationError
)

from uuid import UUID


# ---------- Formulário de compra ----------

class CompraForm(FlaskForm):

    nome = StringField(
        'Nome Completo',
        validators=[
            DataRequired(message='Informe seu nome completo.'),
            Length(
                min=3,
                max=150,
                message='O nome deve possuir entre 3 e 150 caracteres.'
            )
        ]
    )

    email = EmailField(
        'E-mail',
        validators=[
            DataRequired(message='Informe seu e-mail.'),
            Email(message='Informe um e-mail válido.'),
            Length(max=150)
        ]
    )

    modelo = SelectField(
        'Qual modelo você deseja?',
        choices=[],
        validators=[
            DataRequired(message='Escolha um dos modelos.')
        ]
    )

    cor = SelectField(
        'Cor do Fone',
        choices=[
            ('preto', 'Preto Absoluto'),
            ('prata', 'Prata Lunar'),
            ('madeira', 'Madeira de Nogueira')
        ],
        validators=[
            DataRequired(message='Escolha uma cor.')
        ]
    )

    entrega = RadioField(
        'Opção de Entrega',
        choices=[
            ('sedex', 'Sedex'),
            ('pac', 'PAC')
        ],
        default='sedex',
        validators=[
            DataRequired(message='Escolha uma opção de entrega.')
        ]
    )

    submit = SubmitField('Finalizar Pedido')


# ---------- Formulário de contato ----------

class ContatoForm(FlaskForm):

    nome = StringField(
        'Nome',
        validators=[
            DataRequired(message='Informe seu nome.'),
            Length(
                min=3,
                max=150,
                message='O nome deve possuir entre 3 e 150 caracteres.'
            )
        ]
    )

    email = EmailField(
        'E-mail',
        validators=[
            DataRequired(message='Informe seu e-mail.'),
            Email(message='Informe um e-mail válido.'),
            Length(max=150)
        ]
    )

    assunto = SelectField(
        'Assunto',
        choices=[
            ('', 'Escolha um assunto...'),
            ('duvida', 'Dúvida sobre um produto'),
            ('pedido', 'Acompanhar um pedido'),
            ('garantia', 'Garantia e assistência'),
            ('outro', 'Outro assunto')
        ],
        validators=[
            DataRequired(message='Escolha o assunto da mensagem.')
        ]
    )

    mensagem = TextAreaField(
        'Mensagem',
        validators=[
            DataRequired(message='Escreva sua mensagem.'),
            Length(
                min=10,
                max=500,
                message='A mensagem deve possuir entre 10 e 500 caracteres.'
            )
        ]
    )

    novidades = BooleanField(
        'Quero receber novidades e lançamentos por e-mail'
    )

    submit = SubmitField('Enviar mensagem')


# ---------- Formulário de consulta ----------

class ConsultaForm(FlaskForm):

    codigo = StringField(
        'Código do pedido',
        # Remove espaços copiados junto com o código
        filters=[lambda valor: valor.strip() if valor else valor],
        validators=[
            DataRequired(message='Informe o código do pedido.'),
            Length(
                min=36,
                max=36,
                message='Informe um código de pedido válido.'
            )
        ]
    )

    submit = SubmitField('Consultar Pedido')

    def validate_codigo(self, campo):

        try:
            codigo = UUID(campo.data)

            campo.data = str(codigo)

        except (ValueError, TypeError):

            raise ValidationError(
                'O código informado não é válido.'
            )

# ---------- Formulário de cancelamento de pedido ----------

class CancelarPedidoForm(FlaskForm):

    submit = SubmitField('Cancelar Pedido')