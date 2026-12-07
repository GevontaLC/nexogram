document.addEventListener('DOMContentLoaded', function () {
    const panel = document.querySelector('.bienvenida');
    const lista = document.querySelector('.lista');
    const formulario = document.querySelector('#selector form');

    if (!panel || !lista) return;

    const contenidoInicial = Array.from(panel.children);
    const estilosIniciales = contenidoInicial.map(
        elemento => elemento.style.display
    );

    let ventanaChat = null;

    function pantallaPequena() {
        return window.matchMedia('(max-width: 700px)').matches;
    }

    function volverABienvenida() {
        if (!ventanaChat) return;

        ventanaChat.style.display = 'none';
        ventanaChat.src = 'about:blank';

        contenidoInicial.forEach(function (elemento, indice) {
            elemento.style.display = estilosIniciales[indice];
        });

        panel.style.padding = '';
        panel.style.height = '';
    }

    function prepararPanel() {
        if (!ventanaChat) {
            ventanaChat = document.createElement('iframe');
            ventanaChat.name = 'panel_chat_nexogram';
            ventanaChat.title = 'Conversación de mensajes';

            ventanaChat.style.cssText = `
                width:100%;
                height:100vh;
                border:0;
                background:#000;
                display:block;
            `;

            ventanaChat.addEventListener('load', function () {
                try {
                    const documento = ventanaChat.contentDocument;
                    if (!documento || !documento.body) return;

                    // Colores oscuros solo para el chat dentro de la bandeja.
                    const estilo = documento.createElement('style');
                    estilo.textContent = `
                        body {
                            background:#000 !important;
                            color:#f5f5f5 !important;
                        }
                        main {
                            background:#000 !important;
                            color:#f5f5f5 !important;
                        }
                        header, form {
                            border-color:#333 !important;
                        }
                        .mensajes {
                            background:#000 !important;
                        }
                        .burbuja {
                            background:#262626 !important;
                            color:#fff !important;
                        }
                        .mio .burbuja {
                            background:#0095f6 !important;
                            color:#fff !important;
                        }
                        input:not([type="hidden"]) {
                            background:#1d1d1d !important;
                            color:#fff !important;
                            border-color:#444 !important;
                        }
                        small {
                            color:#aaa !important;
                        }
                    `;
                    documento.head.appendChild(estilo);

                    // La flecha vuelve a la bienvenida sin abrir otra bandeja.
                    const volver = documento.querySelector('header a[href="/mensajes"]');

                    if (volver) {
                        volver.addEventListener('click', function (evento) {
                            evento.preventDefault();
                            volverABienvenida();
                        });
                    }
                } catch (error) {
                    console.log('No se pudo ajustar el panel del chat.');
                }
            });

            panel.appendChild(ventanaChat);
        }

        contenidoInicial.forEach(function (elemento) {
            elemento.style.display = 'none';
        });

        panel.style.padding = '0';
        panel.style.height = '100vh';
        ventanaChat.style.display = 'block';
    }

    // Abrir una conversación existente en el panel derecho.
    lista.addEventListener('click', function (evento) {
        const enlace = evento.target.closest('a.chat');
        if (!enlace || pantallaPequena()) return;

        if (evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey) {
            return;
        }

        prepararPanel();
        enlace.target = 'panel_chat_nexogram';
    });

    // Abrir una conversación nueva en el mismo panel.
    if (formulario) {
        formulario.addEventListener('submit', function () {
            if (pantallaPequena()) {
                formulario.removeAttribute('target');
                return;
            }

            prepararPanel();
            formulario.target = 'panel_chat_nexogram';
        });
    }
});
