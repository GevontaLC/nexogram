from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'clave_secreta_super_segura'

def init_db():
    conn = sqlite3.connect('instagram.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY, email TEXT UNIQUE, password TEXT)''')
    conn.commit()
    conn.close()
init_db()

# --- DATOS GLOBALES (No se tocan) ---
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
    {"id": 1, "usuario": "maria.viaja", "foto_creador": "https://i.pravatar.cc/150?img=5", "imagen": "https://picsum.photos/seed/r1/600/1000", "descripcion": "Un día en la playa. #viajes", "audio": "Sonido original - maria.viaja", "likes": 1500, "comentarios": ["¡Qué lindo!"], "siguiendo": False, "liked": False},
    {"id": 2, "usuario": "cafeconluz", "foto_creador": "https://i.pravatar.cc/150?img=15", "imagen": "https://picsum.photos/seed/r2/600/1000", "descripcion": "El mejor café. #cafe", "audio": "Lo-Fi Beats", "likes": 850, "comentarios": [], "siguiendo": False, "liked": False}
]

usuarios_db = [
    {"nombre": "Maria Viaja", "usuario": "maria.viaja", "foto": "https://i.pravatar.cc/150?img=5", "seguidores": "12K", "tipo": "Creador", "verificado": True, "publico": True},
    {"nombre": "Café con Luz", "usuario": "cafeconluz", "foto": "https://i.pravatar.cc/150?img=15", "seguidores": "5K", "tipo": "Empresa", "verificado": False, "publico": True},
    {"nombre": "Tech Gamer", "usuario": "tech.gamer", "foto": "https://i.pravatar.cc/150?img=12", "seguidores": "45K", "tipo": "Creador", "verificado": True, "publico": False}
]

hashtags_db = ["#viajes", "#cafe", "#gastronomia", "#tecnologia", "#moda", "#deportes", "#fotografia", "#gaming", "#playa", "#musica"]
audios_db = ["Lo-Fi Beats", "Sonido original - maria.viaja", "Rock Clásico", "Pop 2026", "Sonido original - cafeconluz"]
lugares_db = ["Lima, Perú", "Cusco, Perú", "Playa Máncora", "Barranco, Lima", "México", "Bogotá, Colombia", "Madrid, España", "Restaurante Central", "Centro Comercial Larcomar"]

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

# --- RUTAS DE INICIO ---
@app.route("/feed")
def feed():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("index.html", publicaciones=publicaciones, historias=historias, sugerencias=sugerencias, usuario=session['usuario'])

@app.route("/like/<int:post_id>")
def dar_like(post_id):
    for p in publicaciones:
        if p["id"] == post_id:
            p["liked"] = not p["liked"]
            p["likes"] += 1 if p["liked"] else -1
    return redirect(url_for("feed"))

@app.route("/guardar/<int:post_id>")
def guardar(post_id):
    for p in publicaciones:
        if p["id"] == post_id: p["guardado"] = not p["guardado"]
    return redirect(url_for("feed"))

@app.route("/comentar/<int:post_id>", methods=["POST"])
def comentar(post_id):
    texto = request.form.get("texto")
    if texto:
        for p in publicaciones:
            if p["id"] == post_id: p["comentarios"].append(texto)
    return redirect(url_for("feed"))

@app.route("/mensajes")
def mensajes():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("mensajes.html", usuario=session['usuario'])

@app.route("/notificaciones")
def notificaciones():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("notificaciones.html", usuario=session['usuario'])

@app.route("/crear")
def crear():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("crear.html", usuario=session['usuario'])

@app.route("/perfil")
def perfil():
    if 'usuario' not in session: return redirect(url_for("login"))
    return render_template("perfil.html", usuario=session['usuario'])

@app.route("/salir")
def salir():
    session.pop('usuario', None); return redirect(url_for("login"))

# --- RUTA DE BÚSQUEDA Y TODAS SUS ACCIONES ---
@app.route("/buscar")
def buscar():
    if 'usuario' not in session: return redirect(url_for("login"))
    q = request.args.get("q", "").lower().strip()
    filtro = request.args.get("filtro", "todo")
    
    res_usuarios, res_posts, res_hashtags, res_audios, res_lugares, res_reels = [], [], [], [], [], []
    
    if q:
        res_usuarios = [u for u in usuarios_db if q in u["usuario"].lower() or q in u["nombre"].lower() or (q == "verificado" and u["verificado"]) or (q == "privado" and not u["publico"])]
        res_posts = [p for p in publicaciones if q in p["caption"].lower() or q in p["usuario"].lower()]
        res_hashtags = [h for h in hashtags_db if q in h.lower()]
        res_audios = [a for a in audios_db if q in a.lower()]
        res_lugares = [l for l in lugares_db if q in l.lower()]
        res_reels = [r for r in reels if q in r["descripcion"].lower() or q in r["usuario"].lower() or q in r["audio"].lower()]
    
    return render_template("buscar.html", 
        usuario=session['usuario'], busqueda=q, filtro=filtro,
        usuarios=res_usuarios, posts=res_posts, hashtags=res_hashtags,
        audios=res_audios, lugares=res_lugares, reels=res_reels,
        todos_usuarios=usuarios_db, todos_tags=hashtags_db, todos_audios=audios_db, todos_lugares=lugares_db
    )

@app.route("/buscar_like/<int:post_id>")
def buscar_like(post_id):
    for p in publicaciones:
        if p["id"] == post_id:
            p["liked"] = not p["liked"]
            p["likes"] += 1 if p["liked"] else -1
    return redirect(request.referrer or url_for("buscar"))

@app.route("/buscar_guardar/<int:post_id>")
def buscar_guardar(post_id):
    for p in publicaciones:
        if p["id"] == post_id: p["guardado"] = not p["guardado"]
    flash("Publicación guardada en tu colección.")
    return redirect(request.referrer or url_for("buscar"))

@app.route("/buscar_comentar/<int:post_id>", methods=["POST"])
def buscar_comentar(post_id):
    texto = request.form.get("texto")
    if texto:
        for p in publicaciones:
            if p["id"] == post_id: p["comentarios"].append(texto)
    return redirect(request.referrer or url_for("buscar"))

if __name__ == "__main__": app.run(debug=True)
