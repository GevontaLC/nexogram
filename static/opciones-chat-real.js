document.addEventListener('DOMContentLoaded', function () {
    const cabecera = document.querySelector('header');
    const area = document.getElementById('mensajes');
    const formulario = document.querySelector('form');
    const texto = formulario && formulario.querySelector('input[name="texto"]');

    if (!cabecera || !area || !formulario || !texto) return;

    const estilo = document.createElement('style');
    estilo.textContent = `
        .opcion-chat {
            border:0;
            border-radius:8px;
            background:#262626;
            color:#fff;
            padding:8px;
            margin:0 3px;
            font-size:18px;
            cursor:pointer;
        }
        .opcion-chat:hover {
            background:#444;
        }
        .preview-local {
            align-self:flex-end;
            max-width:80%;
            padding:10px;
            border-radius:12px;
            background:#262626;
            color:#fff;
        }
        .preview-local small {
            display:block;
            margin-bottom:6px;
            color:#ddd !important;
        }
        .preview-local img,
        .preview-local audio {
            display:block;
            max-width:100%;
        }
        .preview-local img {
            max-height:220px;
            border-radius:8px;
        }
    `;
    document.head.appendChild(estilo);

    function crearBoton(simbolo, titulo) {
        const boton = document.createElement('button');
        boton.type = 'button';
        boton.className = 'opcion-chat';
        boton.textContent = simbolo;
        boton.title = titulo;
        boton.setAttribute('aria-label', titulo);
        return boton;
    }

    const llamada = crearBoton('📞', 'Probar llamada');
    const videollamada = crearBoton('🎥', 'Probar videollamada');

    const actualizar = cabecera.querySelector('a:last-child');
    if (actualizar) {
        cabecera.insertBefore(llamada, actualizar);
        cabecera.insertBefore(videollamada, actualizar);
    } else {
        cabecera.appendChild(llamada);
        cabecera.appendChild(videollamada);
    }

    const emoji = crearBoton('😊', 'Elegir emoji');
    const camara = crearBoton('📷', 'Elegir foto de prueba');
    const voz = crearBoton('🎙️', 'Grabar nota de voz de prueba');

    formulario.style.position = 'relative';
    formulario.insertBefore(emoji, texto);
    formulario.insertBefore(camara, texto);
    formulario.insertBefore(voz, texto);

    const objetosLocales = [];

    function agregarVista(elemento, aviso) {
        const caja = document.createElement('div');
        caja.className = 'preview-local';

        const etiqueta = document.createElement('small');
        etiqueta.textContent = aviso;

        caja.appendChild(etiqueta);
        caja.appendChild(elemento);
        area.appendChild(caja);
        area.scrollTop = area.scrollHeight;
    }

    // Selector de emojis.
    const listaEmojis = document.createElement('div');
    listaEmojis.style.cssText = `
        display:none;
        position:absolute;
        bottom:65px;
        left:10px;
        width:230px;
        padding:10px;
        background:#222;
        border:1px solid #555;
        border-radius:10px;
        grid-template-columns:repeat(6, 1fr);
        gap:4px;
        z-index:20;
    `;

    const emojis = [
        '😀', '😂', '🥰', '😍', '😎', '😭',
        '👍', '👏', '🙌', '❤️', '🔥', '✨',
        '🎉', '☕', '🐶', '🐱', '🍕', '⚽'
    ];

    emojis.forEach(function (valor) {
        const opcion = crearBoton(valor, 'Insertar ' + valor);
        opcion.addEventListener('click', function () {
            texto.value += valor;
            texto.focus();
            listaEmojis.style.display = 'none';
        });
        listaEmojis.appendChild(opcion);
    });

    formulario.appendChild(listaEmojis);

    emoji.addEventListener('click', function () {
        listaEmojis.style.display =
            listaEmojis.style.display === 'none' ? 'grid' : 'none';
    });

    // Foto: solo vista previa en este navegador.
    const selectorFoto = document.createElement('input');
    selectorFoto.type = 'file';
    selectorFoto.accept = 'image/jpeg,image/png,image/webp';
    selectorFoto.style.display = 'none';
    formulario.appendChild(selectorFoto);

    camara.addEventListener('click', function () {
        selectorFoto.click();
    });

    selectorFoto.addEventListener('change', function () {
        const archivo = selectorFoto.files[0];
        if (!archivo) return;

        if (!['image/jpeg', 'image/png', 'image/webp'].includes(archivo.type)) {
            alert('Selecciona una foto JPG, PNG o WEBP.');
            selectorFoto.value = '';
            return;
        }

        const url = URL.createObjectURL(archivo);
        objetosLocales.push(url);

        const imagen = document.createElement('img');
        imagen.src = url;
        imagen.alt = 'Foto de prueba';

        agregarVista(imagen, 'Vista local: esta foto no se ha enviado.');
        selectorFoto.value = '';
    });

    // Nota de voz: grabar y escuchar localmente.
    let grabadora = null;
    let microfonoVoz = null;
    let partes = [];

    voz.addEventListener('click', async function () {
        if (grabadora && grabadora.state === 'recording') {
            grabadora.stop();
            return;
        }

        if (!navigator.mediaDevices || !window.MediaRecorder) {
            alert('Tu navegador no permite grabar audio.');
            return;
        }

        voz.disabled = true;

        try {
            microfonoVoz = await navigator.mediaDevices.getUserMedia({
                audio: true
            });

            partes = [];
            grabadora = new MediaRecorder(microfonoVoz);

            grabadora.ondataavailable = function (evento) {
                if (evento.data.size) partes.push(evento.data);
            };

            grabadora.onstop = function () {
                const audio = document.createElement('audio');
                audio.controls = true;

                const archivo = new Blob(partes, {
                    type: grabadora.mimeType
                });

                const url = URL.createObjectURL(archivo);
                objetosLocales.push(url);
                audio.src = url;

                agregarVista(audio, 'Nota de voz local: no enviada.');

                if (microfonoVoz) {
                    microfonoVoz.getTracks().forEach(pista => pista.stop());
                    microfonoVoz = null;
                }

                voz.textContent = '🎙️';
                voz.disabled = false;
            };

            grabadora.start();
            voz.textContent = '⏹️';
            voz.title = 'Terminar grabación';
            voz.disabled = false;

            // Detiene automáticamente la prueba después de un minuto.
            setTimeout(function () {
                if (grabadora && grabadora.state === 'recording') {
                    grabadora.stop();
                }
            }, 60000);

        } catch (error) {
            if (microfonoVoz) {
                microfonoVoz.getTracks().forEach(pista => pista.stop());
                microfonoVoz = null;
            }

            voz.disabled = false;
            alert('No se pudo usar el micrófono. Revisa los permisos del navegador.');
        }
    });

    // Llamadas: prueba local de cámara y micrófono, sin conectar a otra persona.
    let streamLlamada = null;
    let numeroPrueba = 0;
    let ventanaPrueba = null;

    function cerrarPrueba() {
        numeroPrueba++;

        if (streamLlamada) {
            streamLlamada.getTracks().forEach(pista => pista.stop());
            streamLlamada = null;
        }

        if (ventanaPrueba) {
            ventanaPrueba.remove();
            ventanaPrueba = null;
        }
    }

    async function probarLlamada(conVideo) {
        cerrarPrueba();
        const pruebaActual = numeroPrueba;

        const fondo = document.createElement('div');
        fondo.style.cssText = `
            position:fixed;
            inset:0;
            z-index:3000;
            background:rgba(0,0,0,.75);
            display:flex;
            align-items:center;
            justify-content:center;
            padding:20px;
        `;

        const caja = document.createElement('div');
        caja.style.cssText = `
            width:100%;
            max-width:380px;
            padding:20px;
            background:#181818;
            color:#fff;
            border:1px solid #444;
            border-radius:12px;
            text-align:center;
        `;

        const titulo = document.createElement('h3');
        titulo.textContent = conVideo
            ? 'Prueba de videollamada'
            : 'Prueba de llamada';

        const aviso = document.createElement('p');
        aviso.textContent = 'Prueba local: no hay otra persona conectada.';

        const cerrar = crearBoton('Finalizar prueba', 'Finalizar prueba');
        cerrar.style.fontSize = '14px';
        cerrar.addEventListener('click', cerrarPrueba);

        caja.appendChild(titulo);
        caja.appendChild(aviso);
        caja.appendChild(cerrar);
        fondo.appendChild(caja);
        document.body.appendChild(fondo);
        ventanaPrueba = fondo;

        if (!navigator.mediaDevices) {
            aviso.textContent = 'El navegador no permite acceder a los dispositivos.';
            return;
        }

        try {
            const nuevoStream = await navigator.mediaDevices.getUserMedia({
                audio: true,
                video: conVideo
            });

            // Si se cerró la ventana mientras se pedía permiso, apagar todo.
            if (pruebaActual !== numeroPrueba) {
                nuevoStream.getTracks().forEach(pista => pista.stop());
                return;
            }

            streamLlamada = nuevoStream;

            if (conVideo) {
                const video = document.createElement('video');
                video.srcObject = streamLlamada;
                video.autoplay = true;
                video.muted = true;
                video.playsInline = true;
                video.style.cssText = `
                    display:block;
                    width:100%;
                    max-height:240px;
                    background:#000;
                    border-radius:8px;
                    margin:12px 0;
                `;
                caja.insertBefore(video, cerrar);
            }

            const pistaAudio = streamLlamada.getAudioTracks()[0];

            if (pistaAudio) {
                const audioBoton = crearBoton('🎙️ Micrófono', 'Activar o apagar micrófono');
                audioBoton.style.fontSize = '14px';

                audioBoton.addEventListener('click', function () {
                    pistaAudio.enabled = !pistaAudio.enabled;
                    audioBoton.textContent = pistaAudio.enabled
                        ? '🎙️ Micrófono'
                        : '🔇 Micrófono apagado';
                });

                caja.insertBefore(audioBoton, cerrar);
            }

            if (conVideo) {
                const pistaVideo = streamLlamada.getVideoTracks()[0];

                if (pistaVideo) {
                    const videoBoton = crearBoton('🎥 Cámara', 'Activar o apagar cámara');
                    videoBoton.style.fontSize = '14px';

                    videoBoton.addEventListener('click', function () {
                        pistaVideo.enabled = !pistaVideo.enabled;
                        videoBoton.textContent = pistaVideo.enabled
                            ? '🎥 Cámara'
                            : '📷 Cámara apagada';
                    });

                    caja.insertBefore(videoBoton, cerrar);
                }
            }

        } catch (error) {
            if (pruebaActual === numeroPrueba) {
                aviso.textContent = 'No se pudo acceder al dispositivo. Revisa los permisos.';
            }
        }
    }

    llamada.addEventListener('click', function () {
        probarLlamada(false);
    });

    videollamada.addEventListener('click', function () {
        probarLlamada(true);
    });

    window.addEventListener('pagehide', function () {
        cerrarPrueba();

        if (microfonoVoz) {
            microfonoVoz.getTracks().forEach(pista => pista.stop());
        }

        objetosLocales.forEach(url => URL.revokeObjectURL(url));
    });
});
