import os
import secrets
import sqlite3

from flask import flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


DB = 'instagram.db'
CLAVE = 'clave_sesion_nexogram.txt'
RESPALDO = 'instagram_antes_seguridad.db'


def conectar():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def preparar_base():
    con = conectar()

    try:
        columnas = {
            fila['name']
            for fila in con.execute('PRAGMA table_info(usuarios)')
        }

        # La primera vez, guarda la base antes de convertir contraseñas.
        if 'password_hash' not in columnas:
            if os.path.exists(RESPALDO):
                raise RuntimeError(
                    'Ya existe el respaldo de seguridad. '
                    'No se modificó la base; revisa el archivo de respaldo.'
                )

            copia = sqlite3.connect(RESPALDO)
            try:
                con.backup(copia)
            finally:
                copia.close()

            con.execute(
                'ALTER TABLE usuarios ADD COLUMN password_hash TEXT'
            )

        filas = con.execute(
            'SELECT id, password, password_hash FROM usuarios'
        ).fetchall()

        for fila in filas:
            if not fila['password_hash'] and fila['password']:
                codigo = generate_password_hash(fila['password'])
                con.execute(
                    'UPDATE usuarios SET password_hash=?, password=? WHERE id=?',
                    (codigo, '', fila['id'])
                )

        con.commit()
    finally:
        con.close()


def obtener_clave():
    if not os.path.exists(CLAVE):
        with open(CLAVE, 'x', encoding='utf-8') as archivo:
            archivo.write(secrets.token_hex(32))

    with open(CLAVE, 'r', encoding='utf-8') as archivo:
        clave = archivo.read().strip()

    if len(clave) < 32:
        raise RuntimeError('La clave de sesión no es válida.')

    return clave


def instalar_seguridad(app):
    preparar_base()
    app.secret_key = obtener_clave()

    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax'
    )

    def registro_seguro():
        if request.method == 'POST':
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '')

            if not email or len(password) < 8:
                flash('Escribe tu correo y una contraseña de al menos 8 caracteres.')
                return render_template('registro.html')

            try:
                with conectar() as con:
                    con.execute(
                        'INSERT INTO usuarios (email, password, password_hash) VALUES (?, ?, ?)',
                        (email, '', generate_password_hash(password))
                    )
                flash('¡Cuenta creada! Ya puedes iniciar sesión.')
                return redirect(url_for('login'))
            except sqlite3.IntegrityError:
                flash('Ese correo ya está registrado.')

        return render_template('registro.html')

    def entrar_seguro():
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        with conectar() as con:
            usuario = con.execute(
                'SELECT password_hash FROM usuarios WHERE email=?',
                (email,)
            ).fetchone()

        if usuario and usuario['password_hash'] and check_password_hash(
            usuario['password_hash'], password
        ):
            session.clear()
            session['usuario'] = email
            return redirect(url_for('feed'))

        flash('Datos incorrectos.')
        return redirect(url_for('login'))

    def cambiar_password_seguro():
        usuario = session.get('usuario')
        if not usuario:
            return redirect(url_for('login'))

        actual = request.form.get('password_actual', '')
        nueva = request.form.get('nueva_password', '')
        confirmar = request.form.get('confirmar_password', '')

        with conectar() as con:
            fila = con.execute(
                'SELECT password_hash FROM usuarios WHERE email=?',
                (usuario,)
            ).fetchone()

            if not fila or not fila['password_hash'] or not check_password_hash(
                fila['password_hash'], actual
            ):
                flash('La contraseña actual no es correcta.')
            elif len(nueva) < 8:
                flash('La nueva contraseña debe tener al menos 8 caracteres.')
            elif nueva != confirmar:
                flash('Las contraseñas nuevas no coinciden.')
            else:
                con.execute(
                    'UPDATE usuarios SET password_hash=?, password=? WHERE email=?',
                    (generate_password_hash(nueva), '', usuario)
                )
                flash('Contraseña actualizada correctamente.')

        return redirect(url_for('centro_cuentas'))

    app.view_functions['registro'] = registro_seguro
    app.view_functions['entrar'] = entrar_seguro
    app.view_functions['cambiar_password'] = cambiar_password_seguro
