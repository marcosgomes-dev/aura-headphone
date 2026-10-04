
document.addEventListener('DOMContentLoaded', () => {
    configurarGaleria();
    configurarCompra();
    configurarContato();
});

/* ---------- Galeria de imagens (páginas de produto) ---------- */

function configurarGaleria() {
    const miniaturas = document.querySelectorAll('.miniatura');

    miniaturas.forEach((miniatura) => {
        
        miniatura.addEventListener('click', () => trocarImagem(miniatura));
        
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
    imagemPrincipal.style.opacity = 0.6;

    setTimeout(() => {
        imagemPrincipal.src = elemento.src;
        imagemPrincipal.alt = elemento.alt;
        imagemPrincipal.style.opacity = 1;
    }, 150);
    
    document.querySelectorAll('.miniatura').forEach((m) => m.classList.remove('active'));
    elemento.classList.add('active');
}

/* ---------- Formulário de compra ---------- */

function configurarCompra() {
    const formulario = document.getElementById('formCompra');
    if (!formulario) return;

    const selecaoModelo = document.getElementById('modeloFone');
    const selecaoCor = document.getElementById('cor');
    const mensagem = document.getElementById('mensagemSucesso');
    
    const modeloParametro = new URLSearchParams(window.location.search).get('modelo');
    const modeloValido = [...selecaoModelo.options].some((op) => op.value === modeloParametro);
    if (modeloParametro && modeloValido) {
        selecaoModelo.value = modeloParametro;
    }
    
    function atualizarCores() {
        const modelo = selecaoModelo.value;
        let primeiraDisponivel = null;

        [...selecaoCor.options].forEach((opcao) => {
            const disponivel = !modelo || opcao.dataset.modelos.split(' ').includes(modelo);
            opcao.disabled = !disponivel;
            opcao.hidden = !disponivel;
            if (disponivel && !primeiraDisponivel) primeiraDisponivel = opcao;
        });
        
        if (selecaoCor.selectedOptions[0].disabled && primeiraDisponivel) {
            selecaoCor.value = primeiraDisponivel.value;
        }
    }

    selecaoModelo.addEventListener('change', atualizarCores);
    atualizarCores();

    formulario.addEventListener('submit', (e) => {
        e.preventDefault(); 
        
        if (!formulario.checkValidity()) {
            formulario.classList.add('was-validated');
            return;
        }

        const nomeModelo = selecaoModelo.selectedOptions[0].text;
        const nomeCor = selecaoCor.selectedOptions[0].text;
        mensagem.textContent = `Pedido do ${nomeModelo} (${nomeCor}) realizado! Enviamos a confirmação para ${document.getElementById('email').value}.`;
        mensagem.classList.remove('d-none');
        
        formulario.reset();
        formulario.classList.remove('was-validated');
        if (modeloParametro && modeloValido) selecaoModelo.value = modeloParametro;
        atualizarCores();
        
        setTimeout(() => mensagem.classList.add('d-none'), 6000);
    });
}

/* ---------- Formulário de contato ---------- */

function configurarContato() {
    const formulario = document.getElementById('formContato');
    if (!formulario) return;

    const campoMensagem = document.getElementById('mensagemContato');
    const contador = document.getElementById('contadorCaracteres');
    const limite = Number(campoMensagem.getAttribute('maxlength'));
    const aviso = document.getElementById('avisoContato');
    
    function atualizarContador() {
        const restantes = limite - campoMensagem.value.length;
        contador.textContent = `${restantes} caracteres restantes`;
        contador.classList.toggle('text-danger', restantes < 50);
    }
    campoMensagem.addEventListener('input', atualizarContador);
    atualizarContador();

    formulario.addEventListener('submit', (e) => {
        e.preventDefault();

        if (!formulario.checkValidity()) {
            formulario.classList.add('was-validated');
            
            formulario.querySelector(':invalid').focus();
            return;
        }

        const nome = document.getElementById('nomeContato').value.trim().split(' ')[0];
        aviso.textContent = `Obrigado, ${nome}! Recebemos sua mensagem e respondemos em até 2 dias úteis.`;
        aviso.classList.remove('d-none');

        formulario.reset();
        formulario.classList.remove('was-validated');
        atualizarContador();
    });
}
