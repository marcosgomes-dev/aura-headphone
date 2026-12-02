# Aura Audio

Site de uma loja fictícia de fones de ouvido, desenvolvido como trabalho em grupo da disciplina de Desenvolvimento Web (UFF).

A aplicação é feita em **Flask** e permite conhecer os produtos, simular uma compra, consultar um pedido pelo código de acompanhamento e enviar mensagens pelo formulário de contato. As compras são apenas simuladas: nenhum pagamento é feito e nenhum produto é enviado.

## Tecnologias

- Python 3.10 ou mais recente
- Flask 3, com templates Jinja2
- Flask-SQLAlchemy e banco SQLite
- Flask-WTF e WTForms, para formulários com validação e proteção CSRF
- Bootstrap 5, servido localmente pela pasta `static`
- JavaScript puro, para a galeria de imagens e a validação dos formulários
- `unittest`, para os testes automatizados

## Funcionalidades

| Rota | Página |
|------|--------|
| `/` | Página inicial, com o produto em destaque e o catálogo |
| `/sobre` | História, missão e tecnologias da marca |
| `/aura-pro`, `/aura-sport`, `/aura-studio` | Página de cada produto, com galeria, especificações, preço e estoque |
| `/comprar` | Formulário de compra. Aceita `?modelo=pro`, por exemplo, para já vir com o modelo escolhido |
| `/confirmacao/<codigo>` | Resumo do pedido e código de acompanhamento |
| `/pedido` | Consulta de pedido pelo código |
| `/contato` | Formulário de contato e perguntas frequentes |

Regras de negócio:

- Cada compra reduz o estoque do produto em 1. A atualização só ocorre se ainda houver estoque, o que impede que ele fique negativo.
- O servidor só aceita cores disponíveis para o modelo escolhido.
- O pedido recebe um código UUID. As telas de confirmação e de consulta não mostram o nome nem o e-mail do cliente.

## Como rodar o projeto

### 1. Clonar o repositório

```bash
git clone <url-do-repositorio>
cd aura-headphone
```

### 2. Criar e ativar o ambiente virtual

Linux / macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

Windows (PowerShell):

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar as variáveis de ambiente

Copie o arquivo de exemplo:

```bash
cp .env.example .env        # Linux / macOS
copy .env.example .env      # Windows
```

Depois edite o `.env`:

| Variável | Descrição | Padrão |
|----------|-----------|--------|
| `SECRET_KEY` | Chave usada para assinar sessões e tokens CSRF. **Obrigatória.** | — |
| `DATABASE_URL` | Endereço do banco de dados | `sqlite:///aura.db` |
| `FLASK_DEBUG` | Use `1` para ligar o modo de depuração | `0` |

Para gerar uma chave aleatória:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

> O arquivo `.env` não vai para o Git (está no `.gitignore`). Cada integrante cria o seu.

### 5. Criar e popular o banco de dados

```bash
python seed.py
```

O comando cria as tabelas e cadastra os três produtos (Aura Pro Wireless, Aura Sport e Aura Studio). Se rodar de novo, ele não duplica produtos.

### 6. Iniciar a aplicação

```bash
python app.py
```

Acesse <http://127.0.0.1:5000>.

## Testes automatizados

Com o `.env` configurado (passo 4), rode:

```bash
python test_app.py
```

Os testes usam um banco SQLite em memória e não alteram o `aura.db`. Eles cobrem:

- o acesso a todas as páginas;
- a compra válida e a redução do estoque;
- compras inválidas: e-mail inválido, cor incompatível com o modelo, produto sem estoque, modelo inexistente e entrega inválida;
- o envio válido e inválido do formulário de contato;
- a confirmação e a consulta de pedidos, incluindo código inexistente e código inválido;
- a privacidade dos dados do cliente nas telas de pedido.

## Estrutura do projeto

```
aura-headphone/
├── app.py              # Configuração do Flask, rotas e logging
├── models.py           # Modelos do banco: Produto, Pedido e Mensagem
├── forms.py            # Formulários WTForms: compra, contato e consulta
├── seed.py             # Cria as tabelas e cadastra os produtos
├── test_app.py         # Testes automatizados
├── requirements.txt    # Dependências do projeto
├── .env.example        # Modelo das variáveis de ambiente
├── templates/
│   ├── base.html       # Layout com menu, mensagens e rodapé
│   ├── macros.html     # Macros para campos e erros de formulário
│   ├── index.html
│   ├── sobre.html
│   ├── aura_pro.html
│   ├── aura_sport.html
│   ├── aura_studio.html
│   ├── comprar.html
│   ├── confirmacao.html
│   ├── pedido.html
│   └── contato.html
└── static/
    ├── css/            # Bootstrap e estilos próprios (style.css)
    ├── js/             # Bootstrap e scripts próprios (main.js)
    └── img/            # Imagens dos produtos
```

## Logs

A aplicação grava logs em `logs/aura.log`: acessos, pedidos registrados, formulários inválidos e erros de banco. O arquivo é rotacionado ao chegar a 1 MB e mantém até 3 cópias antigas. A pasta `logs/` não vai para o Git.

## Observação

Este é um projeto acadêmico. A marca, os produtos, os preços e os contatos são fictícios.
