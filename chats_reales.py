import secrets
import sqlite3

from flask import (
    abort, redirect, render_template, request, session, url_for
)


def conectar():
    con = sqlite3.connect('instagram.db')
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys = ON')
    return con


def instalar_chats_reales(app):
    with conectar() as con:
        con.executescript("""
            CREATE TABLE IF NOT EXISTS chats_reales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_1 INTEGER NOT NULL,
                usuario_2 INTEGER NOT NULL,
                UNIQUE(usuario_1, usuario_2),
                FOREIGN KEY(usuario_1) REFERENCES usuarios(id),
                FOREIGN KEY(usuario_2) REFERENCES usuarios(id)
            );

            CREATE TABLE IF NOT EXISTS mensajes_directos_reales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                autor_id INTEGER NOT NULL,
                texto TEXT NOT NULL,
                creado TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(chat_id) REFERENCES chats_reales(id),
                FOREIGN KEY(autor_id) REFERENCES usuarios(id)
            );
        """)

    def cuenta_actual(con):
        correo = session.get('usuario')
        if not correo:
            return None

        return con.execute(
            'SELECT id FROM usuarios WHERE email=?',
            (correo,)
        ).fetchone()

    def token():
        if 'token_chats' not in session:
            session['token_chats'] = secrets.token_urlsafe(32)
        return session['token_chats']

    def comprobar_token():
        recibido = request.form.get('token', '')
        esperado = session.get('token_chats', '')
        if not esperado or not secrets.compare_digest(recibido, esperado):
            abort(403)

    def bandeja():
        with conectar() as con:
            cuenta = cuenta_actual(con)
            if not cuenta:
                return redirect(url_for('login'))

            mi_id = cuenta['id']

            contactos = con.execute("""
                SELECT u.id,
                       COALESCE(NULLIF(p.nombre, ''), 'Cuenta ' || u.id)
                           AS nombre
                FROM usuarios u
                LEFT JOIN perfiles_reales p ON p.cuenta = u.email
                WHERE u.id != ?
                ORDER BY nombre, u.id
            """, (mi_id,)).fetchall()

            chats = con.execute("""
                SELECT c.id,
                       COALESCE(NULLIF(p.nombre, ''), 'Cuenta ' || otro.id)
                           AS nombre,
                       (SELECT texto FROM mensajes_directos_reales m
                        WHERE m.chat_id = c.id
                        ORDER BY m.id DESC LIMIT 1) AS ultimo
                FROM chats_reales c
                JOIN usuarios otro ON otro.id =
                    CASE WHEN c.usuario_1 = ? THEN c.usuario_2
                         ELSE c.usuario_1 END
                LEFT JOIN perfiles_reales p ON p.cuenta = otro.email
                WHERE c.usuario_1 = ? OR c.usuario_2 = ?
                ORDER BY c.id DESC
            """, (mi_id, mi_id, mi_id)).fetchall()

        return render_template(
            'bandeja_real.html',
            contactos=contactos,
            chats=chats,
            token=token()
        )

    def nuevo_chat():
        comprobar_token()

        with conectar() as con:
            cuenta = cuenta_actual(con)
            if not cuenta:
                return redirect(url_for('login'))

            otro_id = request.form.get('contacto_id', type=int)
            if not otro_id or otro_id == cuenta['id']:
                abort(400)

            otro = con.execute(
                'SELECT id FROM usuarios WHERE id=?',
                (otro_id,)
            ).fetchone()
            if not otro:
                abort(404)

            primero, segundo = sorted((cuenta['id'], otro_id))

            con.execute("""
                INSERT OR IGNORE INTO chats_reales (usuario_1, usuario_2)
                VALUES (?, ?)
            """, (primero, segundo))

            chat = con.execute("""
                SELECT id FROM chats_reales
                WHERE usuario_1=? AND usuario_2=?
            """, (primero, segundo)).fetchone()

        return redirect(url_for('chat', chat_id=chat['id']))

    def obtener_chat(con, chat_id, mi_id):
        return con.execute("""
            SELECT c.id,
                   COALESCE(NULLIF(p.nombre, ''), 'Cuenta ' || otro.id)
                       AS nombre
            FROM chats_reales c
            JOIN usuarios otro ON otro.id =
                CASE WHEN c.usuario_1 = ? THEN c.usuario_2
                     ELSE c.usuario_1 END
            LEFT JOIN perfiles_reales p ON p.cuenta = otro.email
            WHERE c.id = ? AND (c.usuario_1 = ? OR c.usuario_2 = ?)
        """, (mi_id, chat_id, mi_id, mi_id)).fetchone()

    def ver_chat(chat_id):
        with conectar() as con:
            cuenta = cuenta_actual(con)
            if not cuenta:
                return redirect(url_for('login'))

            chat = obtener_chat(con, chat_id, cuenta['id'])
            if not chat:
                abort(404)

            mensajes = con.execute("""
                SELECT autor_id, texto, creado
                FROM mensajes_directos_reales
                WHERE chat_id=?
                ORDER BY id
            """, (chat_id,)).fetchall()

        return render_template(
            'conversacion_real.html',
            chat=chat,
            mensajes=mensajes,
            mi_id=cuenta['id'],
            token=token()
        )

    def enviar(chat_id):
        comprobar_token()

        with conectar() as con:
            cuenta = cuenta_actual(con)
            if not cuenta:
                return redirect(url_for('login'))

            if not obtener_chat(con, chat_id, cuenta['id']):
                abort(404)

            texto = request.form.get('texto', '').strip()
            if texto:
                con.execute("""
                    INSERT INTO mensajes_directos_reales
                        (chat_id, autor_id, texto)
                    VALUES (?, ?, ?)
                """, (chat_id, cuenta['id'], texto[:4000]))

        if texto:
            return redirect(url_for('chat', chat_id=chat_id, enviado=1))
        return redirect(url_for('chat', chat_id=chat_id))

    app.add_url_rule(
        '/mensajes/nuevo_real',
        endpoint='nuevo_chat_real',
        view_func=nuevo_chat,
        methods=['POST']
    )

    app.view_functions['mensajes'] = bandeja
    app.view_functions['chat'] = ver_chat
    app.view_functions['enviar_mensaje'] = enviar
