document.addEventListener('DOMContentLoaded', function () {
    const form = document.querySelector('.formulario-chat');
    const area = document.getElementById('contenido-chat');
    const input = form && form.querySelector('input[name="texto"]');

    if (!form || !area || !input) return;

    const panel = document.createElement('div');
    panel.style.cssText = `
        padding: 8px 18px;
        border-top: 1px solid #eee;
        background: white;
        color: #262626;
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        align-items: center;
    `;

    function boton(texto) {
        const b = document.createElement('button');
        b.type = 'button';
        b.textContent = texto;
        b.style.cssText = `
            border: 1px solid #ddd;
            border-radius: 8px;
            background: #f4f4f4;
            padding: 8px;
            cursor: pointer;
            color: #262626;
        `;
        panel.appendChild(b);
        return b;
    }

    const aviso = document.createElement('small');
    aviso.textContent = 'Pruebas locales: no se envían a otra persona.';
    aviso.style.color = '#666';
    panel.appendChild(aviso);

    const emoji = boton('😊 Emoji');
    const archivoBoton = boton('📷 Foto / video');
    const voz = boton('🎙️ Grabar voz');
    const llamada = boton('📞 Probar micrófono');
    const videoLlamada = boton('🎥 Probar cámara');
    const detener = boton('■ Detener prueba');

    const selector = document.createElement('input');
    selector.type = 'file';
    selector.accept = 'image/*,video/*';
    selector.style.display = 'none';
    panel.appendChild(selector);

    form.parentNode.insertBefore(panel, form);

    let stream = null;
    let grabadora = null;
    let partes = [];

    function agregarVista(elemento, texto) {
        const caja = document.createElement('div');
        caja.style.cssText = `
            align-self: flex-end;
            background: #efefef;
            border-radius: 12px;
            padding: 10px;
            max-width: 80%;
        `;

        const etiqueta = document.createElement('div');
        etiqueta.textContent = texto;
        etiqueta.style.cssText = 'color:#555; font-size:12px; margin-bottom:6px;';

        caja.appendChild(etiqueta);
        caja.appendChild(elemento);
        area.appendChild(caja);
        area.scrollTop = area.scrollHeight;
    }

    function pararDispositivos() {
        if (stream) {
            stream.getTracks().forEach(function (pista) {
                pista.stop();
            });
            stream = null;
        }
    }

    emoji.addEventListener('click', function () {
        const elegido = prompt('Copia o escribe un emoji:', '😊');
        if (elegido) {
            input.value += elegido;
            input.focus();
        }
    });

    archivoBoton.addEventListener('click', function () {
        selector.click();
    });

    selector.addEventListener('change', function () {
        const archivo = selector.files[0];
        if (!archivo) return;

        const esImagen = archivo.type.startsWith('image/');
        const esVideo = archivo.type.startsWith('video/');

        if (!esImagen && !esVideo) {
            alert('Elige una imagen o un video.');
            return;
        }

        const elemento = document.createElement(esImagen ? 'img' : 'video');
        elemento.src = URL.createObjectURL(archivo);
        elemento.style.cssText = 'display:block; max-width:100%; max-height:250px; border-radius:8px;';

        if (esVideo) elemento.controls = true;

        agregarVista(elemento, 'Vista previa local; no enviado');
        selector.value = '';
    });

    voz.addEventListener('click', async function () {
        if (grabadora && grabadora.state === 'recording') {
            grabadora.stop();
            voz.textContent = '🎙️ Grabar voz';
            return;
        }

        if (!navigator.mediaDevices || !window.MediaRecorder) {
            alert('Tu navegador no permite grabar audio.');
            return;
        }

        try {
            pararDispositivos();
            stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            partes = [];
            grabadora = new MediaRecorder(stream);

            grabadora.ondataavailable = function (evento) {
                if (evento.data.size) partes.push(evento.data);
            };

            grabadora.onstop = function () {
                const audio = document.createElement('audio');
                audio.controls = true;
                audio.src = URL.createObjectURL(
                    new Blob(partes, { type: grabadora.mimeType })
                );
                agregarVista(audio, 'Nota de voz local; no enviada');
                pararDispositivos();
            };

            grabadora.start();
            voz.textContent = '⏹️ Terminar grabación';
        } catch (error) {
            alert('No se pudo usar el micrófono. Revisa los permisos del navegador.');
        }
    });

    async function probarDispositivos(conVideo) {
        if (!navigator.mediaDevices) {
            alert('Tu navegador no permite acceder a la cámara o al micrófono.');
            return;
        }

        if (grabadora && grabadora.state === 'recording') {
            alert('Primero termina la grabación de voz.');
            return;
        }

        try {
            pararDispositivos();
            stream = await navigator.mediaDevices.getUserMedia({
                audio: true,
                video: conVideo
            });

            if (conVideo) {
                const vista = document.createElement('video');
                vista.autoplay = true;
                vista.muted = true;
                vista.playsInline = true;
                vista.srcObject = stream;
                vista.style.cssText = 'width:220px; max-width:100%; border-radius:8px;';
                agregarVista(vista, 'Cámara local; no hay llamada conectada');
            } else {
                alert('Micrófono activado para prueba. No hay llamada conectada.');
            }
        } catch (error) {
            alert('No se pudo acceder al dispositivo. Revisa los permisos del navegador.');
        }
    }

    llamada.addEventListener('click', function () {
        probarDispositivos(false);
    });

    videoLlamada.addEventListener('click', function () {
        probarDispositivos(true);
    });

    detener.addEventListener('click', function () {
        if (grabadora && grabadora.state === 'recording') {
            grabadora.stop();
            voz.textContent = '🎙️ Grabar voz';
        } else {
            pararDispositivos();
        }
    });

    window.addEventListener('beforeunload', pararDispositivos);
});
