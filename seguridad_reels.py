from flask import redirect, request, session, url_for


def instalar_seguridad_reels(app):
    @app.before_request
    def revisar_reels():
        if request.blueprint != 'reels':
            return None

        if not session.get('usuario'):
            return redirect(url_for('login'))

        if request.endpoint == 'reels.crear':
            return (
                'La creación de Reels está pausada mientras '
                'mejoramos la seguridad.',
                403
            )

        return None
