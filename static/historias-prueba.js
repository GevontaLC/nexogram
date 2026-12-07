document.addEventListener('DOMContentLoaded', function () {
    const historias = Array.from(document.querySelectorAll('.story'));
    if (!historias.length) return;

    let actual = 0;

    const fondo = document.createElement('div');
    fondo.style.cssText = `
        display:none;
        position:fixed;
        inset:0;
        z-index:5000;
        background:rgba(0,0,0,.92);
        align-items:center;
        justify-content:center;
        padding:15px;
    `;

    const caja = document.createElement('div');
    caja.style.cssText = `
        width:100%;
        max-width:380px;
        max-height:90vh;
        background:#171717;
        border-radius:12px;
        padding:15px;
        text-align:center;
        color:white;
    `;

    const encabezado = document.createElement('div');
    encabezado.style.cssText = `
        display:flex;
        align-items:center;
        justify-content:space-between;
        gap:10px;
        margin-bottom:12px;
    `;

    const nombre = document.createElement('strong');

    function boton(texto) {
        const b = document.createElement('button');
        b.type = 'button';
        b.textContent = texto;
        b.style.cssText = `
            border:0;
            border-radius:8px;
            background:#333;
            color:white;
            padding:9px 14px;
            cursor:pointer;
        `;
        return b;
    }

    const cerrar = boton('✕');
    cerrar.setAttribute('aria-label', 'Cerrar historia');


    const crearPublicacionHistoria = document.createElement('a');
    crearPublicacionHistoria.href = '/crear';
    crearPublicacionHistoria.textContent = '+ Crear publicación';
    crearPublicacionHistoria.style.cssText = `
        margin-left:auto;
        background:#0095f6;
        color:white;
        text-decoration:none;
        border-radius:8px;
        padding:9px;
        font-size:12px;
        font-weight:bold;
    `;
    encabezado.appendChild(nombre);
    encabezado.appendChild(crearPublicacionHistoria);
    encabezado.appendChild(cerrar);

    const imagen = document.createElement('img');
    imagen.alt = 'Vista de prueba de la historia';
    imagen.style.cssText = `
        display:block;
        width:100%;
        height:min(60vh, 500px);
        object-fit:contain;
        background:#000;
        border-radius:8px;
    `;

    const reproductor = document.createElement('audio');
    reproductor.controls = true;
    reproductor.preload = 'none';
    reproductor.style.cssText = 'display:none; width:100%; margin-top:10px;';

    const aviso = document.createElement('p');
    aviso.textContent = 'Historia. Las cuentas de ejemplo son de prueba.';
    aviso.style.cssText = 'font-size:12px; color:#aaa !important; margin:10px 0;';

    const navegacion = document.createElement('div');
    navegacion.style.cssText = 'display:flex; justify-content:space-between; gap:10px;';

    const anterior = boton('← Anterior');
    const siguiente = boton('Siguiente →');

    navegacion.appendChild(anterior);
    navegacion.appendChild(siguiente);

    caja.appendChild(encabezado);
    caja.appendChild(imagen);
    caja.appendChild(reproductor);
    caja.appendChild(aviso);
    caja.appendChild(navegacion);
    fondo.appendChild(caja);
    document.body.appendChild(fondo);

    function mostrar(indice) {
        actual = indice;

        const historia = historias[actual];
        const foto = historia.querySelector('img');
        const texto = historia.querySelector('p');

        if (!foto) return;

        reproductor.pause();
        reproductor.removeAttribute('src');
        reproductor.style.display = 'none';

        if (historia.dataset.musica) {
            reproductor.src = historia.dataset.musica;
            reproductor.style.display = 'block';
        }

        imagen.src = foto.src;
        nombre.textContent = texto ? texto.textContent.trim() : 'Historia';

        crearPublicacionHistoria.style.display = actual === 0 ? 'inline-block' : 'none';

        anterior.disabled = actual === 0;
        siguiente.disabled = actual === historias.length - 1;
        anterior.style.opacity = anterior.disabled ? '0.4' : '1';
        siguiente.style.opacity = siguiente.disabled ? '0.4' : '1';

        fondo.style.display = 'flex';
        cerrar.focus();
    }

    function cerrarHistoria() {
        reproductor.pause();
        fondo.style.display = 'none';
    }

    historias.forEach(function (historia, indice) {
        historia.style.cursor = 'pointer';
        historia.setAttribute('tabindex', '0');
        historia.setAttribute('role', 'button');

        historia.addEventListener('click', function () {
            mostrar(indice);
        });

        historia.addEventListener('keydown', function (evento) {
            if (evento.key === 'Enter' || evento.key === ' ') {
                evento.preventDefault();
                mostrar(indice);
            }
        });
    });

    anterior.addEventListener('click', function () {
        if (actual > 0) mostrar(actual - 1);
    });

    siguiente.addEventListener('click', function () {
        if (actual < historias.length - 1) mostrar(actual + 1);
    });

    cerrar.addEventListener('click', cerrarHistoria);

    fondo.addEventListener('click', function (evento) {
        if (evento.target === fondo) cerrarHistoria();
    });

    document.addEventListener('keydown', function (evento) {
        if (evento.key === 'Escape') cerrarHistoria();
    });
});
