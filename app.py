from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import psycopg2
from werkzeug.utils import secure_filename
import uuid

app = Flask(__name__)
from reels import bp as reels_bp
app.register_blueprint(reels_bp)
app.secret_key = 'clave_secreta_super_segura'

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://nexogram:51RvZ0ms77jzF2BboLUPyCCckglq62Si@dpg-dcg59iavcj2c73d0p2fg-a/nexogram")

def get_db():
    return psycopg2.connect(DATABASE_URL)

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS usuarios (
        id SERIAL PRIMARY KEY,
        email TEXT UNIQUE,
        password TEXT,
        nombre TEXT DEFAULT '',
        bio TEXT DEFAULT ''
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS publicaciones (
        id SERIAL PRIMARY KEY,
        usuario TEXT,
        imagen TEXT,
        caption TEXT,
        lugar TEXT DEFAULT 'Sin ubicación',
        likes INTEGER DEFAULT 0,
        fecha TEXT DEFAULT 'Hace un momento'
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS comentarios (
        id SERIAL PRIMARY KEY,
        post_id INTEGER,
        usuario TEXT,
        texto TEXT,
        fecha TEXT DEFAULT 'Ahora'
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS seguidores (
        id SERIAL PRIMARY KEY,
        seguidor TEXT,
        seguido TEXT,
        UNIQUE(seguidor, seguido)
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS mensajes (
        id SERIAL PRIMARY KEY,
        de_usuario TEXT,
        para_usuario TEXT,
        texto TEXT,
        fecha TEXT DEFAULT 'Ahora'
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS notificaciones (
        id SERIAL PRIMARY KEY,
        para_usuario TEXT,
        de_usuario TEXT,
        tipo TEXT,
        texto TEXT,
        fecha TEXT DEFAULT 'Ahora',
        leida BOOLEAN DEFAULT FALSE
    )''')
    conn.commit()
    conn.close()
init_db()

def crear_notificacion(para, de, tipo, texto):
    conn = get_db(); c = conn.cursor()
    c.execute("INSERT INTO notificaciones (para_usuario, de_usuario, tipo, texto) VALUES (%s, %s, %s, %s)",
              (para, de, tipo, texto))
    conn.commit(); conn.close()

historias = [
    {"usuario": "Tu historia", "foto": "https://i.pravatar.cc/150?img=10", "visto": False},
    {"usuario": "maria.viaja", "foto": "https://i.pravatar.cc/150?img=5", "visto": False},
]

sugerencias = [
    {"usuario": "tech.gamer", "foto": "https://i.pravatar.cc/150?img=12", "seguidores": "45K"},
    {"usuario": "moda.estilo", "foto": "https://i.pravatar.cc/150?img=20", "seguidores": "12K"}
]

reels = [
    {"id": 1, "usuario": "maria.viaja", "foto_creador": "https://i.pravatar.cc/150?img=5", "imagen": "https://picsum.photos/seed/r1/600/1000", "descripcion": "Un día en la playa. #viajes", "audio": "Sonido original", "likes": 1500, "comentarios": [], "siguiendo": False, "liked": False},
]

usuarios_db = [
    {"nombre": "Maria Viaja", "usuario": "maria.viaja", "foto": "https://i.pravatar.cc/150?img=5", "seguidores": "12K", "tipo": "Creador", "verificado": True, "publico": True},
    {"nombre": "Café con Luz", "usuario": "cafeconluz", "foto": "https://i.pravatar.cc/150?img=15", "seguidores": "5K", "tipo": "Empresa", "verificado": False, "publico": True},
]

hashtags_db = ["#viajes", "#cafe", "#gastronomia", "#tecnologia", "#moda"]
lugares_db = ["Lima, Perú", "Barranco, Lima", "México"]

@app.route("/")
def login(): return render_template("login.html")

@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        email, password = request.form.get("email"), request.form.get("password")
        try:
            conn = get_db(); c = conn.cursor()
            c.execute("INSERT INTO usuarios (email, password, nombre) VALUES (%s, %s, %s)", (email, password, email))
            conn.commit(); conn.close()
            flash("¡Cuenta creada! Ya puedes iniciar sesión."); return redirect(url_for("login"))
        except Exception:
            flash("Ese correo ya está registrado.")
    return render_template("registro.html")

@app.route("/entrar", methods=["POST"])
def entrar():
    email, password = request.form.get("email"), request.form.get("password")
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT * FROM usuarios WHERE email = %s AND password = %s", (email, password))
    user = c.fetchone(); conn.close()
    if user:
        session['usuario'] = email
        return redirect(url_for("feed"))
    else:
        flash("Datos incorrectos."); return redirect(url_for("login"))

@app.route("/feed")
def feed():
    if 'usuario' not in session: return redirect(url_for("login"))
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT id, usuario, imagen, caption, lugar, likes, fecha FROM publicaciones ORDER BY id DESC")
    rows = c.fetchall()
    publicaciones_db = []
    for r in rows:
        post_id = r[0]
        c.execute("SELECT usuario, texto FROM comentarios WHERE post_id = %s ORDER BY id ASC", (post_id,))
        coments = [{"usuario": row[0], "texto": row[1]} for row in c.fetchall()]
        publicaciones_db.append({
            "id": post_id, "usuario": r[1], "imagen": r[2], "caption": r[3],
            "lugar": r[4], "likes": r[5], "fecha": r[6],
            "foto_perfil": "https://i.pravatar.cc/150?img=10",
            "comentarios": coments, "etiquetas": [], "liked": False, "guardado": False, "tipo": "foto"
        })
    conn.close()
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT usuario, imagen FROM historias ORDER BY id DESC LIMIT 10")
    historias_db = [{"usuario": r[0], "foto": r[1], "visto": False} for r in c.fetchall()]
    conn.close()
    return render_template("index.html", publicaciones=publicaciones_db, historias=historias_db, sugerencias=sugerencias, usuario=session["usuario"])

@app.route("/crear", methods=["GET", "POST"])
def crear():
    if 'usuario' not in session: return redirect(url_for("login"))
    if request.method == "POST":
        imagen_url = request.form.get("imagen_url", "").strip()
        caption = request.form.get("caption", "")
        lugar = request.form.get("lugar", "Sin ubicación")
        archivo = request.files.get("foto_archivo")
        if archivo and archivo.filename != '':
            ext = archivo.filename.rsplit('.', 1)[-1].lower()
            if ext in ALLOWED_EXTENSIONS:
                nombre = f"{uuid.uuid4().hex}.{ext}"
                archivo.save(os.path.join(app.config['UPLOAD_FOLDER'], nombre))
                imagen_url = f"/static/uploads/{nombre}"
        if not imagen_url:
            imagen_url = "https://picsum.photos/seed/nueva/800/800"
        conn = get_db(); c = conn.cursor()
        c.execute("INSERT INTO publicaciones (usuario, imagen, caption, lugar) VALUES (%s, %s, %s, %s)",
                  (session['usuario'], imagen_url, caption, lugar))
        conn.commit(); conn.close()
        flash("¡Publicación compartida con éxito!")
        return redirect(url_for("feed"))
    return render_template("crear.html", usuario=session['usuario'])

@app.route("/like/<int:post_id>")
def dar_like(post_id):
    if 'usuario' not in session: return redirect(url_for("login"))
    conn = get_db(); c = conn.cursor()
    c.execute("UPDATE publicaciones SET likes = likes + 1 WHERE id = %s", (post_id,))
    c.execute("SELECT usuario FROM publicaciones WHERE id = %s", (post_id,))
    dueno = c.fetchone()
    conn.commit(); conn.close()
    if dueno and dueno[0] != session['usuario']:
        crear_notificacion(dueno[0], session['usuario'], 'like', f"A {session['usuario']} le gustó tu publicación.")
    return redirect(url_for("feed"))

@app.route("/comentar/<int:post_id>", methods=["POST"])
def comentar(post_id):
    if 'usuario' not in session: return redirect(url_for("login"))
    texto = request.form.get("texto")
    if texto:
        conn = get_db(); c = conn.cursor()
        c.execute("INSERT INTO comentarios (post_id, usuario, texto) VALUES (%s, %s, %s)", (post_id, session['usuario'], texto))
        c.execute("SELECT usuario FROM publicaciones WHERE id = %s", (post_id,))
        dueno = c.fetchone()
        conn.commit(); conn.close()
        if dueno and dueno[0] != session['usuario']:
            crear_notificacion(dueno[0], session['usuario'], 'comentario', f"{session['usuario']} comentó: {texto}")
    return redirect(url_for("feed"))

@app.route("/seguir/<string:usuario_a_seguir>")
def seguir(usuario_a_seguir):
    if 'usuario' not in session: return redirect(url_for("login"))
    conn = get_db(); c = conn.cursor()
    try:
        c.execute("INSERT INTO seguidores (seguidor, seguido) VALUES (%s, %s)", (session['usuario'], usuario_a_seguir))
        conn.commit()
        crear_notificacion(usuario_a_seguir, session['usuario'], 'seguidor', f"{session['usuario']} empezó a seguirte.")
        flash(f"¡Ahora sigues a {usuario_a_seguir}!")
    except Exception:
        flash("Ya lo seguías.")
    conn.close()
    return redirect(request.referrer or url_for("feed"))

@app.route("/mensajes")
def mensajes():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("mensajes.html", conversaciones=[], usuario=session['usuario'])

@app.route("/mensajes/<string:otro_usuario>", methods=["GET", "POST"])
def chat_con(otro_usuario):
    if 'usuario' not in session: return redirect(url_for("login"))
    conn = get_db(); c = conn.cursor()
    if request.method == "POST":
        texto = request.form.get("texto")
        if texto:
            c.execute("INSERT INTO mensajes (de_usuario, para_usuario, texto) VALUES (%s, %s, %s)", (session['usuario'], otro_usuario, texto))
            conn.commit()
    c.execute("""SELECT de_usuario, texto, fecha FROM mensajes
                 WHERE (de_usuario = %s AND para_usuario = %s) OR (de_usuario = %s AND para_usuario = %s)
                 ORDER BY id ASC""", (session['usuario'], otro_usuario, otro_usuario, session['usuario']))
    msgs = [{"de": r[0], "texto": r[1], "hora": r[2]} for r in c.fetchall()]
    conn.close()
    return render_template("chat.html", chat={"usuario": otro_usuario, "mensajes": msgs}, usuario=session['usuario'])

@app.route("/api/mensajes/<string:otro_usuario>")
def api_mensajes(otro_usuario):
    if 'usuario' not in session: return {"error": "no auth"}, 401
    conn = get_db(); c = conn.cursor()
    c.execute("""SELECT de_usuario, texto, fecha FROM mensajes
                 WHERE (de_usuario = %s AND para_usuario = %s) OR (de_usuario = %s AND para_usuario = %s)
                 ORDER BY id ASC""", (session['usuario'], otro_usuario, otro_usuario, session['usuario']))
    msgs = [{"de": r[0], "texto": r[1], "hora": r[2]} for r in c.fetchall()]
    conn.close()
    return {"mensajes": msgs}

@app.route("/explorar")
def explorar():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("explorar.html", publicaciones=[], reels=reels, usuarios_db=usuarios_db, usuario=session['usuario'])

@app.route("/buscar")
def buscar():
    if 'usuario' not in session: return redirect(url_for("login"))
    q = request.args.get("q", "").lower().strip()
    res_usuarios = [u for u in usuarios_db if q in u["usuario"].lower() or q in u["nombre"].lower()] if q else []
    res_hashtags = [h for h in hashtags_db if q in h.lower()] if q else []
    res_lugares = [l for l in lugares_db if q in l.lower()] if q else []
    return render_template("buscar.html", busqueda=q, usuarios=res_usuarios, posts=[], hashtags=res_hashtags, lugares=res_lugares, todos_usuarios=usuarios_db, todos_tags=hashtags_db, todos_lugares=lugares_db, usuario=session['usuario'])

@app.route("/reels")
def ver_reels(): return redirect(url_for("reels.ver"))

@app.route("/notificaciones")
def notificaciones():
    if 'usuario' not in session: return redirect(url_for("login"))
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT id, de_usuario, tipo, texto, fecha, leida FROM notificaciones WHERE para_usuario = %s ORDER BY id DESC", (session['usuario'],))
    rows = c.fetchall()
    conn.close()
    notifs = []
    for r in rows:
        icono = "❤️" if r[2] == "like" else "💬" if r[2] == "comentario" else "👤"
        notifs.append({"id": r[0], "de_usuario": r[1], "tipo": r[2], "texto": r[3], "hora": r[4], "icono": icono, "leida": r[5]})
    return render_template("notificaciones.html", usuario=session.get('usuario'), notificaciones=notifs)

@app.route("/perfil")
def perfil():
    if 'usuario' not in session: return redirect(url_for("login"))
    perfil_db = {
        "usuario": session['usuario'],
        "nombre": session.get("perfil_nombre", session['usuario']),
        "biografia": session.get("perfil_biografia", "Amante del código y los viajes. 🌍✨"),
        "foto": url_for("static", filename="avatar_predeterminado.svg"),
        "seguidores": 150, "seguidos": 120, "publicaciones_count": 12,
        "historias_destacadas": [], "publicaciones": [], "etiquetadas": [], "archivo": [], "actividad": []
    }
    return render_template("perfil.html", usuario=session['usuario'], perfil=perfil_db)

@app.route("/perfil_usuario/<string:nombre_usuario>")
def perfil_usuario(nombre_usuario):
    if 'usuario' not in session: return redirect(url_for("login"))
    user_info = next((u for u in usuarios_db if u["usuario"] == nombre_usuario), None)
    if not user_info:
        flash("Usuario no encontrado."); return redirect(url_for("explorar"))
    return render_template("perfil_usuario.html", user_info=user_info, publicaciones=[], usuario=session['usuario'])

@app.route("/configuracion")
def configuracion():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("configuracion.html", usuario=session['usuario'])

@app.route("/tu_actividad")
def tu_actividad():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("tu_actividad.html", usuario=session['usuario'])

@app.route("/guardado")
def guardado():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("guardado.html", usuario=session['usuario'])

@app.route("/centro_cuentas")
def centro_cuentas():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("centro_cuentas.html", usuario=session['usuario'])

@app.route("/seguridad")
def seguridad():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("seguridad.html", usuario=session['usuario'])

@app.route("/privacidad")
def privacidad():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("privacidad.html", usuario=session['usuario'])

@app.route("/notificaciones_config")
def notificaciones_config():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("notificaciones_config.html", usuario=session['usuario'])

@app.route("/preferencias")
def preferencias():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("preferencias.html", usuario=session['usuario'])

@app.route("/cambiar_password", methods=["POST"])
def cambiar_password():
    if 'usuario' not in session: return redirect(url_for("login"))
    nueva_pass = request.form.get("nueva_password")
    confirmar_pass = request.form.get("confirmar_password")
    if nueva_pass and nueva_pass == confirmar_pass:
        conn = get_db(); c = conn.cursor()
        c.execute("UPDATE usuarios SET password = %s WHERE email = %s", (nueva_pass, session['usuario']))
        conn.commit(); conn.close()
        flash("¡Contraseña actualizada correctamente!")
    else:
        flash("Las contraseñas no coinciden.")
    return redirect(url_for("centro_cuentas"))

@app.route("/editar_perfil", methods=["GET", "POST"])
def editar_perfil():
    if 'usuario' not in session: return redirect(url_for("login"))
    if request.method == "POST":
        session['perfil_nombre'] = request.form.get("nombre", session['usuario'])
        session['perfil_biografia'] = request.form.get("biografia", "")
        flash("¡Perfil actualizado!")
        return redirect(url_for("perfil"))
    return redirect(url_for("perfil"))

@app.route("/reportar")
def reportar():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("reportar.html", usuario=session['usuario'])

@app.route("/meta_verified")
def meta_verified():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("meta_verified.html", usuario=session['usuario'])

@app.route("/cambiar_cuenta")
def cambiar_cuenta():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("cambiar_cuenta.html", usuario=session['usuario'])

@app.route("/salir")
def salir(): session.pop('usuario', None); return redirect(url_for("login"))

if __name__ == "__main__": app.run(debug=True)

from seguridad_formularios import instalar_seguridad_formularios
instalar_seguridad_formularios(app)

# Asegurar que la carpeta de historias exista
HISTORIAS_FOLDER = 'static/historias'
os.makedirs(HISTORIAS_FOLDER, exist_ok=True)

# --- RUTAS PARA HISTORIAS ---
@app.route("/crear_historia", methods=["POST"])
def crear_historia():
    if 'usuario' not in session: return redirect(url_for("login"))
    imagen_url = request.form.get("imagen_url", "").strip()
    archivo = request.files.get("foto_historia")
    if archivo and archivo.filename != '':
        ext = archivo.filename.rsplit('.', 1)[-1].lower()
        if ext in ALLOWED_EXTENSIONS:
            nombre = f"hist_{uuid.uuid4().hex}.{ext}"
            archivo.save(os.path.join('static/historias', nombre))
            imagen_url = f"/static/historias/{nombre}"
    if not imagen_url:
        imagen_url = "https://picsum.photos/seed/historia/600/1000"
    conn = get_db(); c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS historias (
        id SERIAL PRIMARY KEY,
        usuario TEXT,
        imagen TEXT,
        fecha TEXT DEFAULT 'Ahora'
    )''')
    c.execute("INSERT INTO historias (usuario, imagen) VALUES (%s, %s)", (session['usuario'], imagen_url))
    conn.commit(); conn.close()
    flash("¡Historia publicada!")
    return redirect(url_for("feed"))

@app.route("/api/historias")
def api_historias():
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT id, usuario, imagen FROM historias ORDER BY id DESC LIMIT 20")
    rows = c.fetchall()
    conn.close()
    return {"historias": [{"id": r[0], "usuario": r[1], "imagen": r[2]} for r in rows]}

# --- RUTAS PARA HISTORIAS ---
@app.route("/crear_historia", methods=["POST"])
def crear_historia():
    if 'usuario' not in session: return redirect(url_for("login"))
    imagen_url = request.form.get("imagen_url", "").strip()
    archivo = request.files.get("foto_historia")
    if archivo and archivo.filename != '':
        ext = archivo.filename.rsplit('.', 1)[-1].lower()
        if ext in ALLOWED_EXTENSIONS:
            nombre = f"hist_{uuid.uuid4().hex}.{ext}"
            archivo.save(os.path.join('static/historias', nombre))
            imagen_url = f"/static/historias/{nombre}"
    if not imagen_url:
        imagen_url = "https://picsum.photos/seed/historia/600/1000"
    conn = get_db(); c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS historias (
        id SERIAL PRIMARY KEY,
        usuario TEXT,
        imagen TEXT,
        fecha TEXT DEFAULT 'Ahora'
    )''')
    c.execute("INSERT INTO historias (usuario, imagen) VALUES (%s, %s)", (session['usuario'], imagen_url))
    conn.commit(); conn.close()
    flash("¡Historia publicada!")
    return redirect(url_for("feed"))

@app.route("/api/historias")
def api_historias():
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT id, usuario, imagen FROM historias ORDER BY id DESC LIMIT 20")
    rows = c.fetchall()
    conn.close()
    return {"historias": [{"id": r[0], "usuario": r[1], "imagen": r[2]} for r in rows]}
