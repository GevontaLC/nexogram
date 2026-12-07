import sqlite3

from flask import jsonify, request, session


def instalar_avisos_mensajes(app):
    def consultar_avisos():
        correo = session.get('usuario')
        if not correo:
            return jsonify(error='Inicia sesión'), 401

        con = sqlite3.connect('instagram.db')
        con.row_factory = sqlite3.Row

        try:
            cuenta = con.execute(
                'SELECT id FROM usuarios WHERE email=?',
                (correo,)
            ).fetchone()

            if not cuenta:
                return jsonify(error='Cuenta no encontrada'), 401

            mi_id = cuenta['id']

            ultimo = con.execute("""
                SELECT COALESCE(MAX(m.id), 0) AS id
                FROM mensajes_directos_reales m
                JOIN chats_reales c ON c.id = m.chat_id
                WHERE (c.usuario_1 = ? OR c.usuario_2 = ?)
                  AND m.autor_id != ?
            """, (mi_id, mi_id, mi_id)).fetchone()['id']

            despues = request.args.get('despues', type=int)
            nuevo = None

            if despues is not None:
                nuevo = con.execute("""
                    SELECT m.id, m.chat_id
                    FROM mensajes_directos_reales m
                    JOIN chats_reales c ON c.id = m.chat_id
                    WHERE (c.usuario_1 = ? OR c.usuario_2 = ?)
                      AND m.autor_id != ?
                      AND m.id > ?
                    ORDER BY m.id DESC
                    LIMIT 1
                """, (mi_id, mi_id, mi_id, max(0, despues))).fetchone()

            respuesta = jsonify(
                cuenta_id=mi_id,
                ultimo=ultimo,
                nuevo={
                    'id': nuevo['id'],
                    'chat_id': nuevo['chat_id']
                } if nuevo else None
            )
            respuesta.headers['Cache-Control'] = 'no-store'
            return respuesta

        finally:
            con.close()

    app.add_url_rule(
        '/avisos/mensajes',
        endpoint='consultar_avisos_mensajes',
        view_func=consultar_avisos,
        methods=['GET']
    )
