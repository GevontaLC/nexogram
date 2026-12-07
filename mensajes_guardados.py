import sqlite3
from flask import abort, redirect, render_template, request, session, url_for


def instalar_mensajes(app, conversaciones_ejemplo):
    def conectar():
        conexion = sqlite3.connect('instagram.db')
        conexion.row_factory = sqlite3.Row
        return conexion

    with conectar() as conexion:
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS mensajes_locales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                propietario TEXT NOT NULL,
                chat_id INTEGER NOT NULL,
                texto TEXT NOT NULL,
                creado TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

    def lista_para_usuario(usuario):
        # Las conversaciones iniciales son ejemplos separados
        # de los mensajes guardados en la base de datos.
        resultado = []

        with conectar() as conexion:
            for original in conversaciones_ejemplo:
                copia = dict(original)
                copia['mensajes'] = [
                    dict(mensaje) for mensaje in original['mensajes']
                ]

                filas = conexion.execute(
                    """SELECT texto, creado
                       FROM mensajes_locales
                       WHERE propietario = ? AND chat_id = ?
                       ORDER BY id""",
                    (usuario, original['id'])
                ).fetchall()

                for fila in filas:
                    copia['mensajes'].append({
                        'de': 'yo',
                        'texto': fila['texto'],
                        'hora': fila['creado']
                    })

                if filas:
                    copia['ultimo_mensaje'] = filas[-1]['texto']
                    copia['hora'] = filas[-1]['creado']

                resultado.append(copia)

        return resultado

    def bandeja():
        usuario = session.get('usuario')
        if not usuario:
            return redirect(url_for('login'))

        return render_template(
            'mensajes.html',
            conversaciones=lista_para_usuario(usuario),
            usuario=usuario
        )

    def ver_chat(chat_id):
        usuario = session.get('usuario')
        if not usuario:
            return redirect(url_for('login'))

        chat_actual = next(
            (c for c in lista_para_usuario(usuario) if c['id'] == chat_id),
            None
        )

        if chat_actual is None:
            abort(404)

        return render_template(
            'chat.html',
            chat=chat_actual,
            usuario=usuario
        )

    def enviar(chat_id):
        usuario = session.get('usuario')
        if not usuario:
            return redirect(url_for('login'))

        if not any(c['id'] == chat_id for c in conversaciones_ejemplo):
            abort(404)

        texto = request.form.get('texto', '').strip()

        if texto:
            with conectar() as conexion:
                conexion.execute(
                    """INSERT INTO mensajes_locales
                       (propietario, chat_id, texto)
                       VALUES (?, ?, ?)""",
                    (usuario, chat_id, texto[:4000])
                )

        return redirect(url_for('chat', chat_id=chat_id))

    app.view_functions['mensajes'] = bandeja
    app.view_functions['chat'] = ver_chat
    app.view_functions['enviar_mensaje'] = enviar
