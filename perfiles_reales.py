import sqlite3

from flask import flash, redirect, render_template, request, session, url_for


def conectar():
    con = sqlite3.connect('instagram.db')
    con.row_factory = sqlite3.Row
    return con


def instalar_perfiles(app):
    with conectar() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS perfiles_reales (
                cuenta TEXT PRIMARY KEY,
                nombre TEXT NOT NULL DEFAULT '',
                biografia TEXT NOT NULL DEFAULT ''
            )
        """)

    def leer_perfil(cuenta):
        with conectar() as con:
            fila = con.execute(
                'SELECT nombre, biografia FROM perfiles_reales WHERE cuenta=?',
                (cuenta,)
            ).fetchone()

        if fila:
            return dict(fila)

        return {'nombre': '', 'biografia': ''}

    def editar():
        cuenta = session.get('usuario')
        if not cuenta:
            return redirect(url_for('login'))

        if request.method == 'POST':
            nombre = request.form.get('nombre', '').strip()[:50]
            biografia = request.form.get('biografia', '').strip()[:150]

            if not nombre:
                flash('Escribe un nombre público.')
                return redirect(url_for('editar_perfil'))

            with conectar() as con:
                con.execute("""
                    INSERT INTO perfiles_reales (cuenta, nombre, biografia)
                    VALUES (?, ?, ?)
                    ON CONFLICT(cuenta) DO UPDATE SET
                        nombre=excluded.nombre,
                        biografia=excluded.biografia
                """, (cuenta, nombre, biografia))

            session['perfil_nombre'] = nombre
            session['perfil_biografia'] = biografia
            flash('Perfil guardado.')
            return redirect(url_for('editar_perfil'))

        return render_template(
            'editar_perfil_real.html',
            datos=leer_perfil(cuenta)
        )

    # Carga los datos guardados antes de mostrar el perfil existente.
    perfil_original = app.view_functions['perfil']

    def perfil_con_datos():
        cuenta = session.get('usuario')
        if cuenta:
            datos = leer_perfil(cuenta)
            session['perfil_nombre'] = datos['nombre'] or 'Usuario de Nexogram'
            session['perfil_biografia'] = datos['biografia']
        return perfil_original()

    app.view_functions['editar_perfil'] = editar
    app.view_functions['perfil'] = perfil_con_datos
