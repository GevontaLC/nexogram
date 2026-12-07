import io
import os
import sqlite3
import uuid

from PIL import Image, ImageOps, UnidentifiedImageError
from mutagen import MutagenError
from mutagen.mp3 import MP3

# MUSICA_PUBLICADA_NEXOGRAM
from flask import (
    flash, redirect, render_template, request, session, url_for
)

DB = 'instagram.db'
CARPETA = os.path.join('static', 'fotos_publicadas')
MAX_BYTES = 5 * 1024 * 1024
MAX_PIXELES = 20_000_000


def conectar():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def instalar_publicaciones(app, ejemplos, historias, sugerencias):
    os.makedirs(CARPETA, exist_ok=True)

    with conectar() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS historias_publicadas_reales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                publicacion_id INTEGER NOT NULL,
                creado TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS publicaciones_reales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                autor TEXT NOT NULL,
                archivo TEXT NOT NULL,
                descripcion TEXT NOT NULL,
                creado TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

    carpeta_musica = os.path.join('static', 'musica_publicada')
    os.makedirs(carpeta_musica, exist_ok=True)

    with conectar() as con:
        columnas = {
            fila['name']
            for fila in con.execute('PRAGMA table_info(publicaciones_reales)')
        }
        if 'musica' not in columnas:
            con.execute('ALTER TABLE publicaciones_reales ADD COLUMN musica TEXT')

    def crear_publicacion():
        usuario = session.get('usuario')
        if not usuario:
            return redirect(url_for('login'))

        if request.method == 'GET':
            return render_template('crear_foto_real.html', usuario=usuario)

        archivo = request.files.get('foto')
        descripcion = request.form.get('descripcion', '').strip()[:2000]

        if not archivo or not archivo.filename:
            flash('Selecciona una foto.')
            return redirect(url_for('crear'))

        musica = request.files.get('musica')
        datos_musica = None
        nombre_musica = None
        ruta_musica = None

        if musica and musica.filename:
            if not musica.filename.lower().endswith('.mp3'):
                flash('La música debe ser un archivo MP3.')
                return redirect(url_for('crear'))

            datos_musica = musica.stream.read(8 * 1024 * 1024 + 1)

            if len(datos_musica) > 8 * 1024 * 1024:
                flash('El MP3 debe pesar como máximo 8 MB.')
                return redirect(url_for('crear'))

            try:
                MP3(io.BytesIO(datos_musica))
            except (MutagenError, ValueError, OSError):
                flash('No se pudo leer el MP3. Prueba con otro archivo.')
                return redirect(url_for('crear'))

            nombre_musica = uuid.uuid4().hex + '.mp3'
            ruta_musica = os.path.join(carpeta_musica, nombre_musica)

        datos = archivo.stream.read(MAX_BYTES + 1)

        if len(datos) > MAX_BYTES:
            flash('La foto debe pesar como máximo 5 MB.')
            return redirect(url_for('crear'))

        nombre = uuid.uuid4().hex + '.jpg'
        ruta = os.path.join(CARPETA, nombre)

        try:
            with Image.open(io.BytesIO(datos)) as imagen:
                if imagen.format not in ('JPEG', 'PNG', 'WEBP'):
                    flash('Usa una imagen JPG, PNG o WEBP.')
                    return redirect(url_for('crear'))

                if imagen.width * imagen.height > MAX_PIXELES:
                    flash('La imagen es demasiado grande.')
                    return redirect(url_for('crear'))

                imagen.load()
                imagen = ImageOps.exif_transpose(imagen)
                imagen = imagen.convert('RGB')
                imagen.save(ruta, 'JPEG', quality=85)

            try:
                if ruta_musica:
                    with open(ruta_musica, 'wb') as destino:
                        destino.write(datos_musica)

                with conectar() as con:
                    resultado = con.execute(
                        '''INSERT INTO publicaciones_reales
                           (autor, archivo, descripcion, musica)
                           VALUES (?, ?, ?, ?)''',
                        (usuario, nombre, descripcion, nombre_musica)
                    )
                    con.execute(
                        "INSERT INTO historias_publicadas_reales (publicacion_id) VALUES (?)",
                        (resultado.lastrowid,)
                    )
            except Exception:
                if os.path.exists(ruta):
                    os.remove(ruta)
                if ruta_musica and os.path.exists(ruta_musica):
                    os.remove(ruta_musica)
                raise

        except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
            flash('No se pudo leer la imagen. Prueba con otra foto.')
            return redirect(url_for('crear'))

        return redirect(url_for('feed'))

    def inicio_con_publicaciones():
        usuario = session.get('usuario')
        if not usuario:
            return redirect(url_for('login'))

        with conectar() as con:
            filas = con.execute(
                '''SELECT r.id, r.archivo, r.descripcion, r.creado, r.musica,
                          COALESCE(NULLIF(p.nombre, ''), 'Usuario de Nexogram') AS nombre_autor
                   FROM publicaciones_reales r
                   LEFT JOIN perfiles_reales p ON p.cuenta = r.autor
                   ORDER BY r.id DESC'''
            ).fetchall()

        with conectar() as con:
            filas_historias = con.execute("""
                SELECT r.archivo, r.musica,
                       COALESCE(NULLIF(p.nombre, ''), 'Usuario de Nexogram')
                           AS nombre_autor
                FROM historias_publicadas_reales h
                JOIN publicaciones_reales r ON r.id = h.publicacion_id
                LEFT JOIN perfiles_reales p ON p.cuenta = r.autor
                WHERE h.creado >= datetime('now', '-24 hours')
                ORDER BY h.id DESC
            """).fetchall()

        historias_nuevas = [
            {
                'usuario': fila['nombre_autor'],
                'foto': url_for(
                    'static',
                    filename='fotos_publicadas/' + fila['archivo']
                ),
                'visto': False,
                'musica': url_for(
                    'static',
                    filename='musica_publicada/' + fila['musica']
                ) if fila['musica'] else ''
            }
            for fila in filas_historias
        ]

        # Conserva "Tu historia" y las historias de ejemplo.
        historias_visibles = (
            historias[:1] + historias_nuevas + historias[1:]
        )

        reales = []
        for fila in filas:
            reales.append({
                'id': 1000000 + fila['id'],
                'usuario': fila['nombre_autor'],
                'foto_perfil': url_for('static', filename='avatar_predeterminado.svg'),
                'imagen': url_for(
                    'static',
                    filename='fotos_publicadas/' + fila['archivo']
                ),
                'caption': fila['descripcion'],
                'musica': url_for(
                    'static',
                    filename='musica_publicada/' + fila['musica']
                ) if fila['musica'] else '', 
                'likes': 0,
                'comentarios': [],
                'lugar': '',
                'fecha': fila['creado'],
                'etiquetas': [],
                'liked': False,
                'guardado': False,
                'tipo': 'foto'
            })

        return render_template(
            'index.html',
            publicaciones=reales + ejemplos,
            historias=historias_visibles,
            sugerencias=sugerencias,
            usuario=usuario
        )

    app.view_functions['crear'] = crear_publicacion
    app.view_functions['feed'] = inicio_con_publicaciones
