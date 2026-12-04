document.addEventListener('DOMContentLoaded', () => {
    configurarGaleria();
    configurarCompra();
    configurarContato();
    configurarCopiarCodigo();
});

/* ---------- Galeria de imagens ---------- */

function configurarGaleria() {
    const miniaturas = document.querySelectorAll('.miniatura');

    miniaturas.forEach((miniatura) => {

        miniatura.addEventListener('click', () => {
            trocarImagem(miniatura);
        });

        miniatura.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                trocarImagem(miniatura);
            }
        });

    });
}

function trocarImagem(elemento) {
    const imagemPrincipal = document.getElementById('imagemPrincipal');

    if (!imagemPrincipal) return;

    imagemPrincipal.style.opacity = 0.6;

    setTimeout(() => {
        imagemPrincipal.src = elemento.src;
        imagemPrincipal.alt = elemento.alt;
        imagemPrincipal.style.opacity = 1;
    }, 150);

    document.querySelectorAll('.miniatura').forEach((m) => {
        m.classList.remove('active');
    });

    elemento.classList.add('active');
}

/* ---------- Formulário de compra ---------- */

function configurarCompra() {
    const formulario = document.getElementById('formCompra');

    if (!formulario) return;

    const selecaoModelo = document.getElementById('modeloFone');
    const selecaoCor = document.getElementById('cor');

    // Identifica o modelo recebido pela URL
    const modeloParametro = new URLSearchParams(
        window.location.search
    ).get('modelo');

    const modeloValido = [...selecaoModelo.options].some(
        (opcao) => opcao.value === modeloParametro && !opcao.disabled
    );

    // Seleciona o modelo apenas quando não existe seleção anterior
    if (!selecaoModelo.value && modeloParametro && modeloValido) {
        selecaoModelo.value = modeloParametro;
    }

    // Atualiza as cores disponíveis para cada modelo
    function atualizarCores() {
        const modelo = selecaoModelo.value;
        let primeiraDisponivel = null;

        [...selecaoCor.options].forEach((opcao) => {

            const modelosPermitidos = (
                opcao.dataset.modelos || ''
            ).split(' ');

            const disponivel = !modelo ||
                modelosPermitidos.includes(modelo);

            opcao.disabled = !disponivel;
            opcao.hidden = !disponivel;

            if (disponivel && !primeiraDisponivel) {
                primeiraDisponivel = opcao;
            }

        });

        const corSelecionada = selecaoCor.selectedOptions[0];

        if ((!corSelecionada || corSelecionada.disabled)
            && primeiraDisponivel) {

            selecaoCor.value = primeiraDisponivel.value;
        }
    }

    selecaoModelo.addEventListener('change', atualizarCores);

    atualizarCores();

    // Validação inicial do formulário
    formulario.addEventListener('submit', (e) => {

        if (!formulario.checkValidity()) {

            e.preventDefault();

            formulario.classList.add('was-validated');

            const campoInvalido = formulario.querySelector(':invalid');

            if (campoInvalido) {
                campoInvalido.focus();
            }

            return;
        }

        // Se os dados forem válidos, permite o envio ao Flask
    });
}

/* ---------- Formulário de contato ---------- */

function configurarContato() {
    const formulario = document.getElementById('formContato');

    if (!formulario) return;

    const campoMensagem = document.getElementById('mensagemContato');
    const contador = document.getElementById('contadorCaracteres');

    const limite = Number(
        campoMensagem.getAttribute('maxlength')
    );

    // Atualiza o contador de caracteres
    function atualizarContador() {
        const restantes = limite - campoMensagem.value.length;

        contador.textContent = `${restantes} caracteres restantes`;

        contador.classList.toggle(
            'text-danger',
            restantes < 50
        );
    }

    campoMensagem.addEventListener('input', atualizarContador);

    atualizarContador();

    // Validação inicial do formulário
    formulario.addEventListener('submit', (e) => {

        if (!formulario.checkValidity()) {

            e.preventDefault();

            formulario.classList.add('was-validated');

            const campoInvalido = formulario.querySelector(':invalid');

            if (campoInvalido) {
                campoInvalido.focus();
            }

            return;
        }

        // Se os dados forem válidos, permite o envio ao Flask
    });
}

/* ---------- Copiar código do pedido ---------- */

function configurarCopiarCodigo() {
    const botoes = document.querySelectorAll('.btn-copiar-codigo');

    botoes.forEach((botao) => {
        const textoOriginal = botao.textContent.trim();
        let temporizador = null;

        botao.addEventListener('click', async () => {

            const codigo = botao.dataset.codigo;

            try {

                await navigator.clipboard.writeText(codigo);

                botao.textContent = 'Copiado!';

                if (temporizador) {
                    clearTimeout(temporizador);
                }

                temporizador = setTimeout(() => {
                    botao.textContent = textoOriginal;
                    temporizador = null;
                }, 2000);

            } catch (erro) {

                console.error('Erro ao copiar código:', erro);

            }

        });

    });
}