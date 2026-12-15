from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3

app = Flask(__name__)
from reels import bp as reels_bp
app.register_blueprint(reels_bp)
app.secret_key = 'clave_secreta_super_segura'

def init_db():
    conn = sqlite3.connect('instagram.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY, email TEXT UNIQUE, password TEXT)''')
    conn.commit()
    conn.close()
init_db()

# --- DATOS DEL FEED ---
publicaciones = [
    {"id": 1, "usuario": "maria.viaja", "foto_perfil": "https://i.pravatar.cc/150?img=5", "imagen": "https://picsum.photos/seed/p1/800/800", "caption": "Hay lugares que siempre se sienten como casa. ✨ #viajes", "likes": 1284, "comentarios": [], "lugar": "Lima, Perú", "fecha": "Hace 2 horas", "etiquetas": ["@cafeconluz"], "liked": False, "guardado": False, "tipo": "foto"},
    {"id": 2, "usuario": "cafeconluz", "foto_perfil": "https://i.pravatar.cc/150?img=15", "imagen": "https://picsum.photos/seed/p2/800/800", "caption": "El café de hoy. ☕ #cafe", "likes": 450, "comentarios": [], "lugar": "Barranco, Lima", "fecha": "Hace 5 horas", "etiquetas": [], "liked": False, "guardado": False, "tipo": "foto"},
]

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
audios_db = ["Lo-Fi Beats", "Rock Clásico"]
lugares_db = ["Lima, Perú", "Barranco, Lima", "México"]

# --- DATOS DE MENSAJES ---
conversaciones = [
    {"id": 1, "usuario": "maria.viaja", "foto": "https://i.pravatar.cc/150?img=5", "ultimo_mensaje": "¡Hola! ¿Cómo va todo?", "hora": "10:30 AM", "mensajes": [
        {"de": "maria.viaja", "texto": "¡Hola! ¿Cómo va todo?", "hora": "10:30 AM"},
        {"de": "yo", "texto": "Todo bien, ¡programando en Python!", "hora": "10:31 AM"}
    ]},
    {"id": 2, "usuario": "cafeconluz", "foto": "https://i.pravatar.cc/150?img=15", "ultimo_mensaje": "Te envié una foto del café.", "hora": "Ayer", "mensajes": [
        {"de": "cafeconluz", "texto": "Te envié una foto del café.", "hora": "Ayer"}
    ]},
]

# --- RUTAS ---
@app.route("/")
def login(): return render_template("login.html")

@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        email, password = request.form.get("email"), request.form.get("password")
        try:
            conn = sqlite3.connect('instagram.db'); c = conn.cursor()
            c.execute("INSERT INTO usuarios (email, password) VALUES (?, ?)", (email, password))
            conn.commit(); conn.close()
            flash("¡Cuenta creada!"); return redirect(url_for("login"))
        except: flash("Ese correo ya está registrado.")
    return render_template("registro.html")

@app.route("/entrar", methods=["POST"])
def entrar():
    email, password = request.form.get("email"), request.form.get("password")
    conn = sqlite3.connect('instagram.db'); c = conn.cursor()
    c.execute("SELECT * FROM usuarios WHERE email = ? AND password = ?", (email, password))
    user = c.fetchone(); conn.close()
    if user: session['usuario'] = email; return redirect(url_for("feed"))
    else: flash("Datos incorrectos."); return redirect(url_for("login"))

@app.route("/feed")
def feed():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("index.html", publicaciones=publicaciones, historias=historias, sugerencias=sugerencias, usuario=session['usuario'])

# --- RUTAS DE MENSAJES ---
@app.route("/mensajes")
def mensajes():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("mensajes.html", conversaciones=conversaciones, usuario=session['usuario'])

@app.route("/mensajes/<int:chat_id>")
def chat(chat_id):
    if 'usuario' not in session: return redirect(url_for("login"))
    chat_actual = next((c for c in conversaciones if c["id"] == chat_id), None)
    return render_template("chat.html", chat=chat_actual, usuario=session['usuario'])

@app.route("/enviar_mensaje/<int:chat_id>", methods=["POST"])
def enviar_mensaje(chat_id):
    texto = request.form.get("texto")
    if texto:
        for c in conversaciones:
            if c["id"] == chat_id:
                c["mensajes"].append({"de": "yo", "texto": texto, "hora": "Ahora"})
                c["ultimo_mensaje"] = texto
    return redirect(url_for("chat", chat_id=chat_id))

# --- RUTAS DE OTRAS SECCIONES ---
@app.route("/explorar")
def explorar(): return render_template("explorar.html", publicaciones=publicaciones, reels=reels, usuarios_db=usuarios_db, usuario=session.get('usuario'))

@app.route("/buscar")
def buscar():
    if 'usuario' not in session: return redirect(url_for("login"))
    q = request.args.get("q", "").lower().strip()
    res_usuarios = [u for u in usuarios_db if q in u["usuario"].lower() or q in u["nombre"].lower()] if q else []
    res_posts = [p for p in publicaciones if q in p["caption"].lower()] if q else []
    res_hashtags = [h for h in hashtags_db if q in h.lower()] if q else []
    res_lugares = [l for l in lugares_db if q in l.lower()] if q else []
    return render_template("buscar.html", busqueda=q, usuarios=res_usuarios, posts=res_posts, hashtags=res_hashtags, lugares=res_lugares, todos_usuarios=usuarios_db, todos_tags=hashtags_db, todos_lugares=lugares_db, usuario=session['usuario'])

@app.route("/reels")
def ver_reels(): return redirect(url_for("reels.ver"))

@app.route("/notificaciones")
def notificaciones(): return render_template("notificaciones.html", usuario=session.get('usuario'))

@app.route("/crear", methods=["GET", "POST"])
def crear(): return render_template("crear.html", usuario=session.get('usuario'))

@app.route("/perfil")
def perfil():
    if 'usuario' not in session: return redirect(url_for("login"))
    perfil_db = {
        "usuario": session['usuario'],
        "nombre": session.get("perfil_nombre", "Tu Nombre Completo"),
        "biografia": "Amante del código y los viajes. 🌍✨",
        "foto": url_for("static", filename="avatar_predeterminado.svg"),
        "seguidores": 150,
        "seguidos": 120,
        "publicaciones_count": 12,
        "historias_destacadas": [
            {"titulo": "Viajes", "foto": "https://picsum.photos/seed/h1/100/100"},
            {"titulo": "Café", "foto": "https://picsum.photos/seed/h2/100/100"},
            {"titulo": "Código", "foto": "https://picsum.photos/seed/h3/100/100"},
        ],
        "publicaciones": publicaciones,
        "etiquetadas": [
            {"imagen": "https://picsum.photos/seed/e1/600/600"},
            {"imagen": "https://picsum.photos/seed/e2/600/600"},
        ],
        "archivo": [
            {"imagen": "https://picsum.photos/seed/a1/600/600"},
            {"imagen": "https://picsum.photos/seed/a2/600/600"},
        ],
        "actividad": [
            {"texto": "Te gustó una publicación de maria.viaja.", "hora": "Hace 2 horas"},
            {"texto": "Comentaste en la foto de cafeconluz.", "hora": "Ayer"},
        ]
    }
    return render_template("perfil.html", usuario=session['usuario'], perfil=perfil_db)

@app.route("/perfil_usuario/<string:nombre_usuario>")
def perfil_usuario(nombre_usuario):
    if 'usuario' not in session: return redirect(url_for("login"))
    # Buscamos al usuario en la base de datos
    user_info = next((u for u in usuarios_db if u["usuario"] == nombre_usuario), None)
    if not user_info:
        flash("Usuario no encontrado.")
        return redirect(url_for("explorar"))
    
    # Buscamos sus publicaciones
    sus_posts = [p for p in publicaciones if p["usuario"] == nombre_usuario]
    
    return render_template("perfil_usuario.html", user_info=user_info, publicaciones=sus_posts, usuario=session['usuario'])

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

    return redirect(url_for("perfil"))
    if 'usuario' not in session: return redirect(url_for("login"))
    if request.method == "POST":
        # Aquí simulamos que guardamos los datos nuevos
        flash("¡Perfil actualizado con éxito!")
        return redirect(url_for("perfil"))
    return render_template("editar_perfil.html", usuario=session['usuario'])


@app.route("/cambiar_password", methods=["POST"])
def cambiar_password():
    if 'usuario' not in session:
        return redirect(url_for("login"))
    
    nueva_pass = request.form.get("nueva_password")
    confirmar_pass = request.form.get("confirmar_password")
    
    if nueva_pass and nueva_pass == confirmar_pass:
        conn = sqlite3.connect('instagram.db')
        c = conn.cursor()
        c.execute("UPDATE usuarios SET password = ? WHERE email = ?", (nueva_pass, session['usuario']))
        conn.commit()
        conn.close()
        flash("¡Contraseña actualizada correctamente!")
    else:
        flash("Las contraseñas no coinciden. Inténtalo de nuevo.")
        
    return redirect(url_for("centro_cuentas"))

@app.route("/coleccion/<nombre>")
def ver_coleccion(nombre):
    if 'usuario' not in session: return redirect(url_for("login"))
    # Simulamos fotos dependiendo de la colección
    fotos = []
    if nombre == "Inspiración":
        fotos = ["https://picsum.photos/seed/i1/300/300", "https://picsum.photos/seed/i2/300/300", "https://picsum.photos/seed/i3/300/300"]
    elif nombre == "Viajes":
        fotos = ["https://picsum.photos/seed/v1/300/300", "https://picsum.photos/seed/v2/300/300", "https://picsum.photos/seed/v3/300/300", "https://picsum.photos/seed/v4/300/300"]
    else:
        fotos = ["https://picsum.photos/seed/g1/300/300"]
        
    return render_template("ver_coleccion.html", nombre_coleccion=nombre, fotos=fotos, usuario=session['usuario'])

@app.route("/actividad/<seccion>")
def ver_actividad(seccion):
    if 'usuario' not in session: return redirect(url_for("login"))
    titulo = seccion.replace("_", " ").title()
    # Generamos fotos de ejemplo dependiendo de la sección
    fotos = [f"https://picsum.photos/seed/{seccion}{i}/300/300" for i in range(1, 7)]
    return render_template("ver_actividad.html", titulo=titulo, fotos=fotos, usuario=session['usuario'])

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

@app.route("/enviar_reporte", methods=["POST"])
def enviar_reporte():
    if 'usuario' not in session: return redirect(url_for("login"))
    # Aquí simplemente mostramos un mensaje de éxito
    flash("¡Gracias! Tu reporte ha sido enviado a nuestro equipo de soporte.")
    return redirect(url_for("reportar"))

@app.route("/ocultar/<int:post_id>")
def ocultar(post_id):
    flash("Publicación ocultada.")
    return redirect(url_for("feed"))

@app.route("/no_interesa/<int:post_id>")
def no_interesa(post_id):
    flash("Marcada como No me interesa.")
    return redirect(url_for("feed"))

@app.route("/reportar/<int:post_id>")
def reportar_feed(post_id):
    flash("Publicación reportada.")
    return redirect(url_for("feed"))

@app.route("/like/<int:post_id>")
def dar_like(post_id):
    if 'usuario' not in session: return redirect(url_for("login"))
    for p in publicaciones:
        if p["id"] == post_id:
            p["liked"] = not p["liked"]
            p["likes"] += 1 if p["liked"] else -1
    return redirect(url_for("feed"))

@app.route("/subir_reel", methods=["GET", "POST"])
def subir_reel():
    if 'usuario' not in session: return redirect(url_for("login"))
    if request.method == "POST":
        flash("¡Reel publicado con éxito!")
        return redirect(url_for("ver_reels"))
    return render_template("subir_reel.html", usuario=session['usuario'])

@app.route("/eliminar_reel/<int:reel_id>")
def eliminar_reel(reel_id):
    flash("Reel eliminado correctamente.")
    return redirect(url_for("ver_reels"))


    if 'usuario' not in session: return redirect(url_for("login"))
    if request.method == "POST":
        # Guardamos los datos en la sesión para que no se pierdan al recargar
        session['perfil_nombre'] = request.form.get("nombre", "Tu Nombre Completo")
        session['perfil_biografia'] = request.form.get("biografia", "Amante del código.")
        session['perfil_usuario'] = request.form.get("usuario", "")
        flash("¡Perfil actualizado con éxito!")
        return redirect(url_for("perfil"))
    return redirect(url_for("perfil"))
    return redirect(url_for("perfil"))
@app.route("/editar_perfil", methods=["GET", "POST"])
def editar_perfil():
    if 'usuario' not in session: return redirect(url_for("login"))
    if request.method == "POST":
        # Guardar datos de texto
        session['perfil_nombre'] = request.form.get("nombre", "Tu Nombre Completo")
        session['perfil_biografia'] = request.form.get("biografia", "Amante del código.")
        session['perfil_usuario'] = request.form.get("usuario", "")
        
        # Guardar la foto si se subió un archivo
        archivo = request.files.get('foto_archivo')
        if False and archivo and archivo.filename != '':
            # Guardar el archivo en la carpeta static
            nombre_archivo = "perfil_" + session['usuario'] + ".jpg"
            archivo.save(f"static/{nombre_archivo}")
            session['perfil_foto'] = "/static/" + nombre_archivo
            
        flash("¡Perfil actualizado con éxito!")
        return redirect(url_for("perfil"))
    return redirect(url_for("perfil"))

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
@app.route("/salir")
def salir(): session.pop('usuario', None); return redirect(url_for("login"))

from mensajes_guardados import instalar_mensajes
instalar_mensajes(app, conversaciones)

from seguridad_cuentas import instalar_seguridad
instalar_seguridad(app)

from publicaciones_reales import instalar_publicaciones
instalar_publicaciones(app, publicaciones, historias, sugerencias)

from perfiles_reales import instalar_perfiles
instalar_perfiles(app)

from chats_reales import instalar_chats_reales
instalar_chats_reales(app)

from seguridad_reels import instalar_seguridad_reels
instalar_seguridad_reels(app)

from seguridad_formularios import instalar_seguridad_formularios
instalar_seguridad_formularios(app)

from avisos_mensajes import instalar_avisos_mensajes
instalar_avisos_mensajes(app)

if __name__ == "__main__": app.run(debug=True)
