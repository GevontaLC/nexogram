document.addEventListener('DOMContentLoaded', function () {
    const cabecera = document.querySelector('.chat-cabecera');
    const formulario = document.querySelector('.formulario-chat');
    const input = formulario && formulario.querySelector('input[name="texto"]');

    if (!cabecera || !formulario || !input) return;

    // Busca los botones de prueba instalados anteriormente.
    const botones = Array.from(document.querySelectorAll('button'));

    function buscarBoton(texto) {
        return botones.find(b => b.textContent.includes(texto));
    }

    const emoji = buscarBoton('Emoji');
    const archivo = buscarBoton('Foto / video');
    const voz = buscarBoton('Grabar voz');
    const llamada = buscarBoton('Probar micrófono');
    const camara = buscarBoton('Probar cámara');
    const detener = buscarBoton('Detener prueba');

    const acciones = document.createElement('div');
    acciones.style.cssText = `
        margin-left:auto;
        display:flex;
        align-items:center;
        gap:8px;
    `;

    function estiloBoton(boton, titulo) {
        if (!boton) return;
        boton.title = titulo;
        boton.setAttribute('aria-label', titulo);
        boton.style.cssText = `
            background:none;
            border:0;
            padding:8px;
            font-size:20px;
            cursor:pointer;
            color:#262626;
        `;
    }

    if (llamada) {
        llamada.textContent = '📞';
        estiloBoton(llamada, 'Probar micrófono');
        acciones.appendChild(llamada);
    }

    if (camara) {
        camara.textContent = '🎥';
        estiloBoton(camara, 'Probar cámara');
        acciones.appendChild(camara);
    }

    const info = document.createElement('a');
    info.textContent = 'ⓘ';
    info.href = cabecera.querySelector('a:not(.atras)').href;
    info.title = 'Ver perfil';
    info.setAttribute('aria-label', 'Ver perfil');
    info.style.cssText = `
        color:#262626;
        text-decoration:none;
        font-size:23px;
        padding:8px;
    `;
    acciones.appendChild(info);

    if (detener) {
        detener.textContent = '■';
        estiloBoton(detener, 'Detener cámara o micrófono');
        acciones.appendChild(detener);
    }

    cabecera.appendChild(acciones);

    if (emoji) {
        emoji.textContent = '😊';
        estiloBoton(emoji, 'Elegir emoji');
        formulario.insertBefore(emoji, input);
    }

    if (archivo) {
        archivo.textContent = '🖼️';
        estiloBoton(archivo, 'Elegir foto o video');
        formulario.insertBefore(archivo, input);
    }

    if (voz) {
        estiloBoton(voz, 'Grabar o terminar nota de voz');
        formulario.insertBefore(voz, input);
    }

    // Oculta el panel anterior, pero conserva el selector de archivos.
    if (archivo) {
        const panelAnterior = document.querySelector(
            'input[type="file"][accept="image/*,video/*"]'
        )?.parentElement;

        if (panelAnterior && panelAnterior !== formulario) {
            panelAnterior.style.display = 'none';
        }
    }
});
