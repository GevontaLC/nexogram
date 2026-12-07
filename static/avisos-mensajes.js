(function () {
    if (window.nexogramAvisosInstalados) return;
    window.nexogramAvisosInstalados = true;

    let avisoActual = null;

    function mostrarAviso(texto, enlace) {
        if (avisoActual) avisoActual.remove();

        const aviso = document.createElement(enlace ? 'a' : 'div');
        aviso.textContent = texto;

        if (enlace) {
            aviso.href = enlace;
            aviso.setAttribute('aria-label', 'Abrir mensaje nuevo');
        }

        aviso.setAttribute('role', 'status');
        aviso.style.cssText = `
            position:fixed;
            top:20px;
            right:20px;
            z-index:9999;
            max-width:300px;
            padding:14px 18px;
            background:#262626;
            color:#fff;
            border:1px solid #555;
            border-radius:10px;
            box-shadow:0 4px 18px rgba(0,0,0,.35);
            font:14px Arial,sans-serif;
            text-decoration:none;
        `;

        document.body.appendChild(aviso);
        avisoActual = aviso;

        setTimeout(function () {
            aviso.remove();
            if (avisoActual === aviso) avisoActual = null;
        }, 8000);
    }

    // Confirmación después de que el servidor guarda el mensaje.
    const direccion = new URL(window.location.href);

    if (direccion.searchParams.get('enviado') === '1') {
        mostrarAviso('✅ Mensaje enviado');
        direccion.searchParams.delete('enviado');
        history.replaceState(null, '', direccion.pathname + direccion.search + direccion.hash);
    }

    let cuentaId = null;
    let ultimoVisto = null;

    async function consultar() {
        try {
            let url = '/avisos/mensajes';

            if (ultimoVisto !== null) {
                url += '?despues=' + encodeURIComponent(ultimoVisto);
            }

            const respuesta = await fetch(url, {
                credentials: 'same-origin',
                cache: 'no-store'
            });

            if (!respuesta.ok) return;

            const datos = await respuesta.json();

            if (cuentaId !== datos.cuenta_id) {
                cuentaId = datos.cuenta_id;
                ultimoVisto = datos.ultimo;
                return;
            }

            if (datos.nuevo && datos.nuevo.id > ultimoVisto) {
                mostrarAviso(
                    '💬 Nuevo mensaje. Pulsa aquí para verlo.',
                    '/mensajes/' + datos.nuevo.chat_id
                );
            }

            ultimoVisto = datos.ultimo;
        } catch (error) {
            // Se volverá a intentar en la próxima comprobación.
        }
    }

    consultar();
    setInterval(consultar, 8000);
})();
