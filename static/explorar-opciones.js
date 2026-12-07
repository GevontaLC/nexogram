document.addEventListener('DOMContentLoaded', function () {
    const clave = 'nexogram_explorar_prueba_v1';

    function leer() {
        try {
            return JSON.parse(localStorage.getItem(clave)) || {};
        } catch (error) {
            return {};
        }
    }

    function guardar(datos) {
        try {
            localStorage.setItem(clave, JSON.stringify(datos));
            return true;
        } catch (error) {
            alert('No se pudo guardar la prueba en este navegador.');
            return false;
        }
    }

    function crearBoton(texto) {
        const b = document.createElement('button');
        b.type = 'button';
        b.textContent = texto;
        b.style.cssText = `
            background:#252525;
            color:white;
            border:1px solid #444;
            border-radius:8px;
            padding:9px 12px;
            margin:4px;
            cursor:pointer;
        `;
        return b;
    }

    // Categorías: abren la búsqueda existente.
    document.querySelectorAll('.categoria-card').forEach(function (tarjeta) {
        tarjeta.style.cursor = 'pointer';
        tarjeta.addEventListener('click', function () {
            const nombre = tarjeta.querySelector('span');
            if (nombre) {
                window.location.href = '/buscar?q=' +
                    encodeURIComponent(nombre.textContent.trim());
            }
        });
    });

    // Los Reels recomendados abren la sección de Reels.
    document.querySelectorAll('.reel-card').forEach(function (tarjeta) {
        tarjeta.style.cursor = 'pointer';
        tarjeta.addEventListener('click', function (evento) {
            evento.preventDefault();
            window.location.href = '/reels/';
        });
    });

    // Cuentas: ver perfil y seguir de prueba.
    document.querySelectorAll('.card-usuario').forEach(function (tarjeta) {
        const nombre = tarjeta.querySelector('strong');
        const seguirOriginal = tarjeta.querySelector('.btn-seguir');
        if (!nombre || !seguirOriginal) return;

        const usuario = nombre.textContent.trim();
        const perfil = document.createElement('a');
        perfil.href = '/perfil_usuario/' + encodeURIComponent(usuario);
        perfil.textContent = 'Ver perfil';
        perfil.style.cssText = `
            color:#0095f6 !important;
            text-decoration:none;
            margin-left:auto;
            font-size:13px;
        `;

        const seguir = crearBoton('');
        tarjeta.insertBefore(perfil, seguirOriginal);
        seguirOriginal.replaceWith(seguir);

        function actualizarSeguir() {
            const datos = leer();
            seguir.textContent = datos['seguir_' + usuario]
                ? 'Siguiendo'
                : 'Seguir';
        }

        seguir.addEventListener('click', function () {
            const datos = leer();
            datos['seguir_' + usuario] = !datos['seguir_' + usuario];
            if (guardar(datos)) actualizarSeguir();
        });

        actualizarSeguir();
    });

    // Ventana para publicaciones.
    const fondo = document.createElement('div');
    fondo.style.cssText = `
        display:none;
        position:fixed;
        inset:0;
        z-index:3000;
        background:rgba(0,0,0,.8);
        align-items:center;
        justify-content:center;
        padding:15px;
    `;

    const caja = document.createElement('div');
    caja.style.cssText = `
        background:#111;
        color:white;
        border:1px solid #333;
        border-radius:12px;
        width:100%;
        max-width:500px;
        max-height:90vh;
        overflow:auto;
        padding:15px;
    `;

    fondo.appendChild(caja);
    document.body.appendChild(fondo);

    function cerrar() {
        fondo.style.display = 'none';
        caja.replaceChildren();
    }

    fondo.addEventListener('click', function (evento) {
        if (evento.target === fondo) cerrar();
    });

    document.addEventListener('keydown', function (evento) {
        if (evento.key === 'Escape') cerrar();
    });

    function abrirPublicacion(id, imagen) {
        caja.replaceChildren();
        fondo.style.display = 'flex';

        const cerrarBoton = crearBoton('✕ Cerrar');
        cerrarBoton.addEventListener('click', cerrar);
        caja.appendChild(cerrarBoton);

        const foto = document.createElement('img');
        foto.src = imagen;
        foto.alt = 'Publicación recomendada';
        foto.style.cssText = `
            display:block;
            width:100%;
            max-height:45vh;
            object-fit:contain;
            background:#000;
            margin:10px 0;
        `;
        caja.appendChild(foto);

        const acciones = document.createElement('div');
        caja.appendChild(acciones);

        const like = crearBoton('');
        const guardado = crearBoton('');
        const copiar = crearBoton('🔗 Copiar enlace');

        acciones.appendChild(like);
        acciones.appendChild(guardado);
        acciones.appendChild(copiar);

        function actualizarBotones() {
            const datos = leer();
            like.textContent = datos['like_' + id]
                ? '❤️ Te gusta'
                : '🤍 Me gusta';
            guardado.textContent = datos['guardar_' + id]
                ? '🔖 Guardado'
                : '🔖 Guardar';
        }

        like.addEventListener('click', function () {
            const datos = leer();
            datos['like_' + id] = !datos['like_' + id];
            if (guardar(datos)) actualizarBotones();
        });

        guardado.addEventListener('click', function () {
            const datos = leer();
            datos['guardar_' + id] = !datos['guardar_' + id];
            if (guardar(datos)) actualizarBotones();
        });

        copiar.addEventListener('click', async function () {
            const enlace = location.origin + '/explorar#publicacion-' + id;
            try {
                await navigator.clipboard.writeText(enlace);
                alert('Enlace copiado.');
            } catch (error) {
                prompt('Copia este enlace:', enlace);
            }
        });

        const titulo = document.createElement('strong');
        titulo.textContent = 'Comentarios de prueba';
        titulo.style.cssText = 'display:block; margin:14px 0 8px;';
        caja.appendChild(titulo);

        const lista = document.createElement('div');
        caja.appendChild(lista);

        const form = document.createElement('form');
        form.style.cssText = 'display:flex; gap:8px; margin-top:10px;';

        const campo = document.createElement('input');
        campo.type = 'text';
        campo.placeholder = 'Escribe un comentario...';
        campo.maxLength = 500;
        campo.style.cssText = `
            flex:1;
            min-width:0;
            padding:10px;
            border-radius:8px;
        `;

        const publicar = crearBoton('Publicar');
        publicar.type = 'submit';
        form.appendChild(campo);
        form.appendChild(publicar);
        caja.appendChild(form);

        function mostrarComentarios() {
            lista.replaceChildren();
            const datos = leer();
            const comentarios = datos['comentarios_' + id] || [];

            if (!comentarios.length) {
                const vacio = document.createElement('p');
                vacio.textContent = 'Todavía no hay comentarios de prueba.';
                lista.appendChild(vacio);
            }

            comentarios.forEach(function (texto) {
                const p = document.createElement('p');
                p.textContent = texto;
                p.style.cssText = 'padding:6px 0; overflow-wrap:anywhere;';
                lista.appendChild(p);
            });
        }

        form.addEventListener('submit', function (evento) {
            evento.preventDefault();
            const texto = campo.value.trim();
            if (!texto) return;

            const datos = leer();
            const claveComentarios = 'comentarios_' + id;
            datos[claveComentarios] = datos[claveComentarios] || [];
            datos[claveComentarios].push(texto);

            if (guardar(datos)) {
                campo.value = '';
                mostrarComentarios();
            }
        });

        actualizarBotones();
        mostrarComentarios();
    }

    document.querySelectorAll('.grid-explorar .grid-item').forEach(
        function (tarjeta, indice) {
            const imagen = tarjeta.querySelector('img');
            if (!imagen) return;

            const botonOpciones = tarjeta.querySelector('button[onclick]');
            const coincidencia = botonOpciones &&
                botonOpciones.getAttribute('onclick').match(/\d+/);
            const id = coincidencia ? coincidencia[0] : String(indice + 1);

            tarjeta.style.cursor = 'pointer';

            tarjeta.addEventListener('click', function (evento) {
                evento.preventDefault();
                evento.stopPropagation();
                abrirPublicacion(id, imagen.src);
            }, true);

            if (location.hash === '#publicacion-' + id) {
                abrirPublicacion(id, imagen.src);
            }
        }
    );
});
