import secrets

from flask import abort, request, session


def instalar_seguridad_formularios(app):
    formularios_protegidos = {
        'entrar',
        'registro',
        'cambiar_password',
        'editar_perfil',
        'crear',
    }

    def token_formulario():
        if 'token_formulario' not in session:
            session['token_formulario'] = secrets.token_urlsafe(32)
        return session['token_formulario']

    @app.context_processor
    def agregar_token():
        return {'token_seguridad_formulario': token_formulario}

    @app.before_request
    def comprobar_formulario():
        if request.method != 'POST':
            return None

        if request.endpoint not in formularios_protegidos:
            return None

        esperado = session.get('token_formulario', '')
        recibido = request.form.get('token_seguridad', '')

        if not esperado or not secrets.compare_digest(esperado, recibido):
            abort(403)

        return None
