document.addEventListener('DOMContentLoaded', function () {
    const form = document.querySelector('.reels-top form');
    if (!form) return;

    const input = form.querySelector('input[name="q"]');
    if (!input) return;

    const caja = document.createElement('div');
    caja.style.cssText = 'width:100%;max-width:500px;margin:8px auto;color:white;';

    const limpiar = document.createElement('button');
    limpiar.type = 'button';
    limpiar.textContent = 'Limpiar';
    limpiar.style.cssText = 'margin-left:6px;padding:8px;cursor:pointer;';

    const buscar = document.createElement('button');
    buscar.type = 'submit';
    buscar.textContent = 'Buscar';
    buscar.style.cssText = 'margin-left:6px;padding:8px;cursor:pointer;';

    const lista = document.createElement('div');
    lista.style.cssText = 'margin-top:8px;';

    form.appendChild(buscar);
    form.appendChild(limpiar);
    form.insertAdjacentElement('afterend', caja);
    caja.appendChild(lista);

    const clave = 'nexogram_busquedas_reels';

    function leerHistorial() {
        try {
            const datos = JSON.parse(localStorage.getItem(clave) || '[]');
            return Array.isArray(datos) ? datos : [];
        } catch (error) {
            return [];
        }
    }

    function guardarHistorial(texto) {
        try {
            let historial = leerHistorial().filter(
                item => item.toLowerCase() !== texto.toLowerCase()
            );
            historial.unshift(texto);
            localStorage.setItem(clave, JSON.stringify(historial.slice(0, 8)));
        } catch (error) {
            console.log('No se pudo guardar el historial.');
        }
    }

    function agregarOpcion(texto) {
        const boton = document.createElement('button');
        boton.type = 'button';
        boton.textContent = texto;
        boton.style.cssText = 'display:block;margin:5px 0;padding:6px;cursor:pointer;';
        boton.addEventListener('click', function () {
            input.value = texto;
            form.requestSubmit();
        });
        lista.appendChild(boton);
    }

    function mostrarOpciones() {
        lista.replaceChildren();
        const texto = input.value.trim().toLowerCase();

        if (texto) {
            const vistos = new Set();

            document.querySelectorAll('.reel .info').forEach(function (info) {
                const contenido = info.innerText.trim();
                if (contenido.toLowerCase().includes(texto) && !vistos.has(contenido)) {
                    vistos.add(contenido);
                    agregarOpcion(contenido.split('\n')[0]);
                }
            });

            return;
        }

        const historial = leerHistorial();
        if (!historial.length) return;

        const titulo = document.createElement('strong');
        titulo.textContent = 'Búsquedas recientes';
        lista.appendChild(titulo);

        historial.forEach(agregarOpcion);

        const borrar = document.createElement('button');
        borrar.type = 'button';
        borrar.textContent = 'Borrar historial';
        borrar.style.cssText = 'margin-top:8px;padding:6px;cursor:pointer;';
        borrar.addEventListener('click', function () {
            localStorage.removeItem(clave);
            mostrarOpciones();
        });
        lista.appendChild(borrar);
    }

    form.addEventListener('submit', function (event) {
        const texto = input.value.trim();
        if (!texto) {
            event.preventDefault();
            input.focus();
            return;
        }
        guardarHistorial(texto);
    });

    limpiar.addEventListener('click', function () {
        input.value = '';
        mostrarOpciones();
        input.focus();
    });

    input.addEventListener('input', mostrarOpciones);
    mostrarOpciones();
});
