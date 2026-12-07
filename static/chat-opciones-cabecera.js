document.addEventListener('DOMContentLoaded', function () {
    const cabecera = document.querySelector('.chat-cabecera');
    if (!cabecera) return;

    const llamadaOriginal = cabecera.querySelector(
        'button[aria-label="Probar micrófono"]'
    );
    const camaraOriginal = cabecera.querySelector(
        'button[aria-label="Probar cámara"]'
    );
    const detenerOriginal = cabecera.querySelector(
        'button[aria-label="Detener cámara o micrófono"]'
    );
    const infoOriginal = cabecera.querySelector(
        'a[aria-label="Ver perfil"]'
    );

    if (!llamadaOriginal || !camaraOriginal || !infoOriginal) return;

    // Copiar los botones elimina las acciones anteriores.
    const llamada = llamadaOriginal.cloneNode(true);
    const camara = camaraOriginal.cloneNode(true);
    llamadaOriginal.replaceWith(llamada);
    camaraOriginal.replaceWith(camara);

    let detener = null;
    if (detenerOriginal) {
        detener = detenerOriginal.cloneNode(true);
        detenerOriginal.replaceWith(detener);
    }

    const info = document.createElement('button');
    info.type = 'button';
    info.textContent = 'ⓘ';
    info.title = 'Información de la conversación';
    info.style.cssText = `
        background:none;
        border:0;
        padding:8px;
        font-size:23px;
        cursor:pointer;
        color:#262626;
    `;
    infoOriginal.replaceWith(info);

    const fondo = document.createElement('div');
    fondo.style.cssText = `
        display:none;
        position:fixed;
        inset:0;
        background:rgba(0,0,0,.65);
        z-index:1000;
        align-items:center;
        justify-content:center;
        padding:20px;
    `;

    const caja = document.createElement('div');
    caja.style.cssText = `
        background:white;
        color:#262626;
        border-radius:14px;
        padding:22px;
        width:100%;
        max-width:400px;
        text-align:center;
    `;

    fondo.appendChild(caja);
    document.body.appendChild(fondo);

    let stream = null;

    function apagar() {
        if (stream) {
            stream.getTracks().forEach(pista => pista.stop());
            stream = null;
        }
    }

    function cerrar() {
        apagar();
        fondo.style.display = 'none';
        caja.replaceChildren();
    }

    function crearBoton(texto, accion) {
        const boton = document.createElement('button');
        boton.type = 'button';
        boton.textContent = texto;
        boton.style.cssText = `
            border:1px solid #ddd;
            border-radius:8px;
            background:#f4f4f4;
            color:#262626;
            padding:10px;
            margin:5px;
            cursor:pointer;
        `;
        boton.addEventListener('click', accion);
        caja.appendChild(boton);
        return boton;
    }

    function titulo(texto) {
        const h = document.createElement('h3');
        h.textContent = texto;
        h.style.cssText = 'color:#262626 !important; margin-bottom:12px;';
        caja.appendChild(h);
    }

    async function abrirPrueba(conCamara) {
        cerrar();
        fondo.style.display = 'flex';

        titulo(conCamara ? 'Prueba de videollamada' : 'Prueba de llamada');

        const aviso = document.createElement('p');
        aviso.textContent = 'Solo es una prueba local. No hay otra persona conectada.';
        aviso.style.cssText = 'color:#666 !important; margin-bottom:12px;';
        caja.appendChild(aviso);

        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            const error = document.createElement('p');
            error.textContent = 'Este navegador no permite acceder a los dispositivos.';
            error.style.color = '#b00020';
            caja.appendChild(error);
            crearBoton('Cerrar', cerrar);
            return;
        }

        try {
            stream = await navigator.mediaDevices.getUserMedia({
                audio: true,
                video: conCamara
            });

            if (conCamara) {
                const vista = document.createElement('video');
                vista.srcObject = stream;
                vista.autoplay = true;
                vista.muted = true;
                vista.playsInline = true;
                vista.style.cssText = `
                    width:100%;
                    max-height:240px;
                    background:#111;
                    border-radius:8px;
                `;
                caja.appendChild(vista);
            }

            const pistaAudio = stream.getAudioTracks()[0];
            const botonAudio = crearBoton('🎙️ Micrófono activado', function () {
                pistaAudio.enabled = !pistaAudio.enabled;
                botonAudio.textContent = pistaAudio.enabled
                    ? '🎙️ Micrófono activado'
                    : '🔇 Micrófono apagado';
            });

            if (conCamara) {
                const pistaVideo = stream.getVideoTracks()[0];
                const botonVideo = crearBoton('🎥 Cámara activada', function () {
                    pistaVideo.enabled = !pistaVideo.enabled;
                    botonVideo.textContent = pistaVideo.enabled
                        ? '🎥 Cámara activada'
                        : '📷 Cámara apagada';
                });
            }

            crearBoton('Finalizar prueba', cerrar);
        } catch (error) {
            const mensaje = document.createElement('p');
            mensaje.textContent = 'No se pudo acceder al dispositivo. Revisa los permisos del navegador.';
            mensaje.style.color = '#b00020';
            caja.appendChild(mensaje);
            crearBoton('Cerrar', cerrar);
        }
    }

    llamada.addEventListener('click', function () {
        abrirPrueba(false);
    });

    camara.addEventListener('click', function () {
        abrirPrueba(true);
    });

    info.addEventListener('click', function () {
        cerrar();
        fondo.style.display = 'flex';
        titulo('Información de la conversación');

        const mensaje = document.createElement('p');
        mensaje.textContent = 'Esta conversación es una prueba local.';
        mensaje.style.cssText = 'color:#666 !important; margin-bottom:12px;';
        caja.appendChild(mensaje);

        crearBoton('Ver perfil', function () {
            window.location.href = infoOriginal.href;
        });

        crearBoton('Cerrar', cerrar);
    });

    if (detener) detener.addEventListener('click', cerrar);

    fondo.addEventListener('click', function (evento) {
        if (evento.target === fondo) cerrar();
    });

    window.addEventListener('beforeunload', apagar);
});
