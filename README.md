# Aura Audio — Trabalho 2 (Desenvolvimento Web I — UFF)

Aplicação web dinâmica em **Flask** de uma loja fictícia de fones de ouvido (*Aura Audio*), evoluída a partir do site estático do Trabalho 1 com persistência em banco de dados SQLite, formulários validados com proteção CSRF, controle transacional de estoque, logging para depuração e testes automatizados.

> **Links da entrega**
> - **Aplicação no ar (PythonAnywhere):** *(em implantação — link será adicionado após a publicação)*
> - **Repositório no GitHub:** <https://github.com/marcosgomes-dev/aura-headphone>

---

## Preâmbulo — Grupo e Divisão de Tarefas

- **Disciplina:** Desenvolvimento Web I — Universidade Federal Fluminense (UFF)
- **Grupo:** **Kubah**
- **Integrantes:**
  - Ana Luiza Paiva (`@analuizapaiva`)
  - Elisa Batista (`@ELISABF`)
  - Helena Scandian (`@lenascandz`)
  - João Vitor Moutella (`@Moutella05`)
  - Marcos Vinicius Gomes (`@marcosgomes-dev`)

### Divisão de tarefas na implementação

| Integrante | Responsabilidades implementadas |
|---|---|
| **Ana Luiza Paiva** | Arquitetura base em Flask (`app.py`), definição dos 3 models SQLAlchemy (`Produto`, `Pedido`, `Mensagem` em `models.py`), formulários iniciais com CSRF (`CompraForm`, `ContatoForm`, `ConsultaForm` em `forms.py`), script de carga inicial (`seed.py`), templates Jinja2 com Bootstrap 5, configuração de logging rotativo (`logs/aura.log`) e suíte inicial de 24 testes automatizados (`test_app.py`). |
| **João Vitor Moutella** | Estrutura inicial do `README.md`, conversão de `requirements.txt` para UTF-8, correção da pré-seleção de modelos sem estoque em `/comprar` (`app.py`, `static/js/main.js`, `test_25`) e remoção automática de espaços no código consultado em `ConsultaForm` (`forms.py`, `test_26`). |
| **Elisa Batista** | Expansão dos logs de depuração (`app.logger.debug`) em todas as rotas sem expor dados sensíveis, páginas de erro personalizadas (`404.html`, `500.html`) com `@app.errorhandler(404)` e `@app.errorhandler(500)` (incluindo `db.session.rollback()`), página de comparação de modelos (`/comparar`, `comparar.html`, link na navbar) e testes automatizados (`test_27` a `test_29`). |
| **Helena Scandian** | Fluxo completo de cancelamento de pedidos (`CancelarPedidoForm` com CSRF, rota `POST /pedido/<codigo>/cancelar` com devolução de `+1` unidade ao estoque e validação de status), badge de status condicional em `pedido.html`, botão **"Copiar código"** com JavaScript (`confirmacao.html`, `pedido.html`, `static/js/main.js`) e testes automatizados (`test_30` a `test_32`). |
| **Marcos Vinicius Gomes** | Integração e auditoria das contribuições do grupo, filtro Jinja2 `nome_cor` substituindo blocos repetidos nos templates, ajustes de UX/logs e badge condicional em `confirmacao.html`, preparação para produção no PythonAnywhere (caminho absoluto para `.env` e `instance/aura.db`, validação de `SECRET_KEY` com `RuntimeError`, revisão de compatibilidade de `requirements.txt`), testes (`test_33` a `test_36`), documentação final (`README.md`) e deploy no PythonAnywhere. |

---

## Tecnologias

- **Python 3.10+**
- **Flask 3** e **Jinja2** (herança de templates, macros e filtros customizados)
- **Flask-SQLAlchemy** e **SQLAlchemy 2** com banco **SQLite**
- **Flask-WTF**, **WTForms** e **email-validator** (validação server-side e proteção CSRF)
- **python-dotenv** (carregamento de variáveis de ambiente a partir do `.env`)
- **Bootstrap 5** servido localmente pela pasta `static/`
- **JavaScript puro** (`static/js/main.js`) para galeria de imagens, filtro dinâmico de cores, validação client-side, contador de caracteres e cópia do código do pedido
- **`unittest`** para a suíte de 36 testes automatizados

---

## Organização da Aplicação

### Estrutura de diretórios e arquivos

```text
aura-headphone/
├── app.py                   # Aplicação Flask, configuração (.env/banco/logging), filtros Jinja2, rotas e errorhandlers
├── models.py                # Models SQLAlchemy: Produto, Pedido e Mensagem (com constraints de integridade)
├── forms.py                 # Formulários Flask-WTF: CompraForm, ContatoForm, ConsultaForm e CancelarPedidoForm
├── seed.py                  # Script idempotente que cria as tabelas e cadastra os 3 produtos iniciais
├── test_app.py              # Suíte com 36 testes automatizados usando SQLite em memória
├── requirements.txt         # Dependências Python compatíveis com Python 3.10–3.14 (UTF-8)
├── .env.example             # Modelo das variáveis de ambiente (copiar para .env)
├── .gitignore               # Ignora .env, .venv/, __pycache__/, instance/ e logs/
├── README.md                # Documentação do projeto e guia do usuário
├── instance/                # (Gerado em execução) Banco SQLite local aura.db (fora do Git)
├── logs/                    # (Gerado em execução) Arquivo rotativo aura.log (fora do Git)
├── templates/               # Templates Jinja2
│   ├── base.html            # Layout base com barra de navegação, mensagens flash e rodapé
│   ├── macros.html          # Macros reutilizáveis para campos, erros de validação e erros CSRF
│   ├── index.html           # Página inicial com destaque do produto e catálogo dinâmico
│   ├── sobre.html           # Página institucional (história, missão e tecnologias da marca)
│   ├── aura_pro.html        # Página de detalhes, galeria, especificações e estoque do Aura Pro Wireless
│   ├── aura_sport.html      # Página de detalhes, galeria, especificações e estoque do Aura Sport
│   ├── aura_studio.html     # Página de detalhes, galeria, especificações e estoque do Aura Studio
│   ├── comparar.html        # Tabela comparativa lado a lado dos modelos cadastrados no banco
│   ├── comprar.html         # Formulário de compra com seleção dinâmica de modelo e cores compatíveis
│   ├── confirmacao.html     # Confirmação do pedido, código UUID copiável e resumo sem dados pessoais
│   ├── pedido.html          # Consulta de pedido por código UUID, resumo, status e botão de cancelamento
│   ├── contato.html         # Formulário de contato e seção de perguntas frequentes (FAQ)
│   ├── 404.html             # Página personalizada de erro 404 (Página não encontrada)
│   └── 500.html             # Página personalizada de erro 500 (Erro interno)
└── static/                  # Arquivos estáticos servidos pelo Flask
    ├── css/
    │   ├── bootstrap.min.css    # Bootstrap 5 local
    │   └── style.css            # Estilos próprios da aplicação
    ├── js/
    │   ├── bootstrap.bundle.min.js  # Bundle JS do Bootstrap 5 (navbar, dropdown, alertas)
    │   └── main.js                  # Galeria de produto, filtro de cores, validação, contador e copiar código
    └── img/
        ├── logo.jpg                 # Logotipo da Aura Audio
        ├── hero.jpg, feature.jpg, lifestyle.jpg        # Imagens do Aura Pro Wireless
        ├── sport.jpg, sport_2.jpg, sport_3.jpg         # Imagens do Aura Sport
        └── studio.jpg, studio_2.jpg, studio_3.jpg      # Imagens do Aura Studio
```

### Rotas da aplicação (11 rotas + 2 tratadores de erro)

| Rota | Métodos | Função / Descrição |
|---|---|---|
| `/` | `GET` | Página inicial com destaque e catálogo dinâmico dos produtos do banco |
| `/sobre` | `GET` | História, missão e tecnologias da marca Aura Audio |
| `/aura-pro` | `GET` | Página de detalhes, galeria, cores, preço e estoque do **Aura Pro Wireless** |
| `/aura-sport` | `GET` | Página de detalhes, galeria, cores, preço e estoque do **Aura Sport** |
| `/aura-studio` | `GET` | Página de detalhes, galeria, cores, preço e estoque do **Aura Studio** |
| `/comparar` | `GET` | Comparação lado a lado de foto, descrição, preço, cores e disponibilidade dos modelos |
| `/comprar` | `GET`, `POST` | Formulário de compra simulada; aceita `?modelo=<slug>` para pré-seleção (somente se houver estoque) |
| `/confirmacao/<codigo>` | `GET` | Confirmação e resumo do pedido gerado, com código UUID copiável |
| `/pedido` | `GET`, `POST` | Consulta de pedido pelo código UUID de 36 caracteres |
| `/pedido/<codigo>/cancelar` | `POST` | Cancela um pedido com status `Recebido`, atualiza para `Cancelado` e devolve `+1` ao estoque |
| `/contato` | `GET`, `POST` | Formulário de contato persistido em banco e perguntas frequentes |
| `404` / `500` | Errorhandlers | Renderizam `404.html` e `500.html` (com `db.session.rollback()` no 500) e registram o ocorrido em log |

### Models de persistência (`models.py`)

1. **`Produto` (`produtos`):** armazena `id`, `nome`, `slug` (único), `descricao`, `preco` (`Numeric(10, 2)`, `>= 0`), `estoque` (`Integer`, `>= 0`), `imagem` e `cores_disponiveis` (CSV), além do relacionamento `pedidos` e do método auxiliar `listar_cores()`.
2. **`Pedido` (`pedidos`):** armazena `id`, `codigo` (UUID v4 único de 36 caracteres), `nome_cliente`, `email`, `produto_id` (FK para `produtos.id`), `cor`, `entrega` (`sedex` ou `pac`), `valor_total` (`>= 0`), `status` (`Recebido` ou `Cancelado`) e `data_pedido` (UTC).
3. **`Mensagem` (`mensagens`):** armazena `id`, `nome`, `email`, `assunto`, `mensagem` (até 500 caracteres), `novidades` (booleano) e `data_envio` (UTC).

### Formulários (`forms.py`) e Filtros Jinja2 (`app.py`)

- **Formulários (`FlaskForm` com proteção CSRF):**
  - `CompraForm`: nome, e-mail, modelo (carregado dinamicamente do banco), cor e entrega (`Sedex`/`PAC`).
  - `ContatoForm`: nome, e-mail, assunto, mensagem (10 a 500 caracteres) e opt-in de novidades.
  - `ConsultaForm`: código UUID do pedido, com filtro `.strip()` automático e validação de formato UUID.
  - `CancelarPedidoForm`: formulário dedicado com token CSRF para o cancelamento seguro via `POST`.
- **Filtros Jinja2 customizados:**
  - `moeda`: formata valores decimais no padrão brasileiro (`R$ 1.299,90`).
  - `nome_cor`: traduz slugs de cor (`preto`, `prata`, `madeira`) para rótulos amigáveis (`Preto Absoluto`, `Prata Lunar`, `Madeira de Nogueira`), com fallback `capitalize()`.

### Regras de negócio e segurança

- Cada compra realiza uma **atualização condicional no estoque** (`estoque > 0` → `estoque - 1`), impedindo estoque negativo mesmo em requisições simultâneas.
- O servidor valida se a cor escolhida pertence às cores cadastradas para aquele modelo.
- O pedido só pode ser cancelado quando `status == 'Recebido'`; cancelamentos repetidos são bloqueados para evitar reposição indevida de estoque.
- **Privacidade:** as telas `/confirmacao/<codigo>` e `/pedido` nunca exibem `nome_cliente` ou `email`, e os logs nunca registram dados pessoais nem o código UUID do pedido.

---

## Guia do Usuário

> **Aviso acadêmico:** A Aura Audio é uma loja fictícia. Todas as compras são simulações — nenhum pagamento é cobrado e nenhum produto físico é enviado.

### 1. Explorar o catálogo e conhecer a marca
- Acesse a **Home** (`/`) para ver o produto em destaque e os cartões dos três modelos da linha (**Aura Pro Wireless**, **Aura Sport** e **Aura Studio**) com preço e acesso rápido.
- Use o menu **Sobre** (`/sobre`) para conhecer a história, a missão e os diferenciais da marca.

### 2. Comparar modelos lado a lado
- Clique em **Comparar** (`/comparar`) na barra de navegação.
- A tabela exibe foto, descrição, preço formatado, cores disponíveis e quantidade exata em estoque para cada modelo.
- Modelos disponíveis exibem o botão **Comprar** (que já leva ao formulário com o modelo selecionado); modelos zerados exibem **Sem estoque** e o botão **Indisponível** desabilitado.

### 3. Ver detalhes, galeria e estoque de um produto
- No menu **Produtos**, escolha **Aura Pro**, **Aura Sport** ou **Aura Studio**.
- Clique nas miniaturas abaixo da foto principal (ou navegue por teclado com `Enter`/`Espaço`) para alternar a imagem na galeria.
- Confira as especificações técnicas, as cores disponíveis, o preço e a quantidade em estoque. Se houver unidades disponíveis, clique em **Comprar**.

### 4. Simular uma compra
- Acesse **Comprar** (`/comprar`) pelo menu ou pelo botão de um produto.
- Preencha **Nome Completo**, **E-mail**, escolha o **Modelo**, selecione uma **Cor** (a lista se adapta automaticamente às cores válidas para o modelo escolhido) e marque a **Opção de Entrega** (`Sedex` ou `PAC`).
- Clique em **Finalizar Pedido**. O estoque do produto é reduzido em `1` unidade e você é redirecionado para a página de confirmação.

### 5. Guardar e copiar o código do pedido
- Na tela **Pedido Confirmado** (`/confirmacao/<codigo>`), um código único (UUID de 36 caracteres) é exibido em destaque.
- Clique no botão **Copiar código** para copiá-lo para a área de transferência (o texto muda temporariamente para **"Copiado!"**). Guarde esse código para consultar ou cancelar seu pedido depois.

### 6. Consultar e cancelar um pedido
- Acesse **Meus Pedidos** (`/pedido`) na barra de navegação.
- Cole o código do pedido (espaços extras antes ou depois são removidos automaticamente) e clique em **Consultar Pedido**.
- Você verá a data (UTC), produto, cor, entrega, valor total e o badge de status (**Recebido** em verde ou **Cancelado** em vermelho).
- Enquanto o pedido estiver com status **Recebido**, o botão **Cancelar Pedido** estará disponível. Ao clicar nele, o status muda para **Cancelado** e `1` unidade volta automaticamente ao estoque do produto.

### 7. Enviar uma mensagem de contato
- Acesse **Contato** (`/contato`) para consultar as perguntas frequentes (FAQ) ou enviar uma mensagem preenchendo nome, e-mail, assunto, mensagem (com contador de caracteres restantes em tempo real) e opção de novidades.
- Após o envio, a mensagem é salva no banco de dados e uma confirmação aparece no topo da página.

---

## Como rodar o projeto localmente

### 1. Clonar o repositório

```bash
git clone https://github.com/marcosgomes-dev/aura-headphone.git
cd aura-headphone
```

### 2. Criar e ativar o ambiente virtual

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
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

Edite o `.env`:

| Variável | Descrição | Padrão |
|---|---|---|
| `SECRET_KEY` | Chave usada para assinar sessões e tokens CSRF. **Obrigatória** (gera `RuntimeError` se ausente). | — |
| `DATABASE_URL` | URI do banco de dados *(opcional)* | `sqlite:///<caminho-absoluto>/instance/aura.db` |
| `FLASK_DEBUG` | Use `1` para ativar o modo debug localmente | `0` |

Para gerar uma chave segura:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

> O arquivo `.env` está no `.gitignore` e não é versionado. Cada ambiente (local ou PythonAnywhere) cria o seu.

### 5. Criar e popular o banco de dados

```bash
python seed.py
```

O script cria as tabelas e cadastra os três produtos (*Aura Pro Wireless*, *Aura Sport* e *Aura Studio*). Executá-lo novamente não duplica registros.

### 6. Iniciar a aplicação

```bash
python app.py
```

Acesse <http://127.0.0.1:5000>.

---

## Testes automatizados

Com o `.env` configurado (passo 4), execute:

```bash
python test_app.py
```

A suíte conta com **36 testes automatizados** usando um banco SQLite em memória (`AURA_TESTING=1`), sem alterar `instance/aura.db`. Ela cobre:

- acesso a todas as páginas e rotas da aplicação;
- compra válida, redução atômica de estoque e pré-seleção de modelo via URL (ignorando modelos sem estoque);
- validações de compra inválida (e-mail inválido, cor incompatível, produto sem estoque, modelo inexistente e entrega inválida);
- envio válido e inválido do formulário de contato;
- confirmação e consulta de pedidos (incluindo código com espaços extras, código inexistente e código inválido);
- privacidade dos dados do cliente nas telas de confirmação e consulta;
- página de comparação (`/comparar`) com e sem estoque e página de erro 404 personalizada;
- cancelamento de pedido, devolução de `+1` ao estoque, bloqueio de cancelamento repetido e cancelamento de pedido inexistente;
- filtro Jinja2 `nome_cor`, badge condicional de status em `/confirmacao/<codigo>`, validação de `SECRET_KEY` ausente e URI absoluta padrão do banco de dados.

---

## Logs

A aplicação registra eventos em `logs/aura.log` usando `RotatingFileHandler` (nível `DEBUG`, rotação automática em 1 MB mantendo até 3 backups, codificação UTF-8). São registrados acessos às rotas, validações de formulários, criação/consulta/cancelamento de pedidos, erros `404`/`500` e exceções de banco — sempre sem gravar nome, e-mail ou código UUID de pedidos. A pasta `logs/` não é versionada no Git.

---

## Observação

Este é um projeto acadêmico desenvolvido para a disciplina de Desenvolvimento Web I (UFF). A marca, os produtos, os preços e os contatos exibidos são fictícios.
