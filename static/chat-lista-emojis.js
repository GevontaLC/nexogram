document.addEventListener('DOMContentLoaded', function () {
    const form = document.querySelector('.formulario-chat');
    const input = form && form.querySelector('input[name="texto"]');
    const anterior = form && form.querySelector(
        'button[aria-label="Elegir emoji"]'
    );

    if (!form || !input || !anterior) return;

    // Sustituye el botón anterior para quitar la ventana de texto.
    const boton = anterior.cloneNode(true);
    anterior.replaceWith(boton);

    const lista = document.createElement('div');
    lista.style.cssText = `
        display: none;
        position: absolute;
        bottom: 65px;
        left: 15px;
        width: 240px;
        padding: 10px;
        background: white;
        border: 1px solid #ddd;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,.2);
        z-index: 20;
        grid-template-columns: repeat(6, 1fr);
        gap: 4px;
    `;

    const emojis = [
        '😀', '😂', '🥰', '😍', '😘', '😎',
        '😭', '😮', '😅', '🤔', '😴', '😡',
        '👍', '👎', '👏', '🙌', '👋', '🤝',
        '❤️', '💙', '💔', '🔥', '✨', '🎉',
        '☕', '🌹', '🐶', '🐱', '🍕', '⚽'
    ];

    emojis.forEach(function (emoji) {
        const opcion = document.createElement('button');
        opcion.type = 'button';
        opcion.textContent = emoji;
        opcion.style.cssText = `
            border: 0;
            background: none;
            font-size: 22px;
            padding: 5px;
            cursor: pointer;
        `;

        opcion.addEventListener('click', function () {
            input.value += emoji;
            lista.style.display = 'none';
            input.focus();
        });

        lista.appendChild(opcion);
    });

    form.style.position = 'relative';
    form.appendChild(lista);

    boton.addEventListener('click', function () {
        lista.style.display =
            lista.style.display === 'none' ? 'grid' : 'none';
    });
});
