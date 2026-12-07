import os, uuid, sqlite3
from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify, current_app
from werkzeug.utils import secure_filename

bp = Blueprint('reels', __name__, url_prefix='/reels')
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reels.db')

MUSICA = ['Sin música', 'Lo-Fi Beats', 'Rock Clásico', 'Pop Dance', 'Reggaeton Mix']
FILTROS = {
    'Normal': 'none',
    'Vintage': 'sepia(60%) contrast(110%)',
    'Blanco y negro': 'grayscale(100%)',
    'Vivo': 'saturate(180%) contrast(110%)',
    'Frío': 'hue-rotate(180deg) saturate(120%)',
    'Suave': 'blur(1px) brightness(110%)',
}
PLANTILLAS = [
    {'id': 1, 'nombre': 'Retro', 'filtro': FILTROS['Vintage'], 'musica': 'Lo-Fi Beats', 'caption': 'Vibras retro ✨'},
    {'id': 2, 'nombre': 'Clásico B/N', 'filtro': FILTROS['Blanco y negro'], 'musica': 'Rock Clásico', 'caption': 'Sin color, con estilo'},
    {'id': 3, 'nombre': 'Fiesta', 'filtro': FILTROS['Vivo'], 'musica': 'Reggaeton Mix', 'caption': 'Hoy se baila 🔥'},
    {'id': 4, 'nombre': 'Chill', 'filtro': FILTROS['Suave'], 'musica': 'Lo-Fi Beats', 'caption': 'Tranquilidad total'},
]

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init():
    con = db()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS reels(id INTEGER PRIMARY KEY AUTOINCREMENT, usuario TEXT, url TEXT,
        caption TEXT, musica TEXT, filtro TEXT, borrador INTEGER DEFAULT 0, remix_de INTEGER,
        compartidos INTEGER DEFAULT 0, creado TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS likes(reel_id INTEGER, usuario TEXT, PRIMARY KEY(reel_id, usuario));
    CREATE TABLE IF NOT EXISTS guardados(reel_id INTEGER, usuario TEXT, PRIMARY KEY(reel_id, usuario));
    CREATE TABLE IF NOT EXISTS comentarios(id INTEGER PRIMARY KEY AUTOINCREMENT, reel_id INTEGER,
        usuario TEXT, texto TEXT, creado TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS reportes(id INTEGER PRIMARY KEY AUTOINCREMENT, reel_id INTEGER,
        usuario TEXT, motivo TEXT, creado TEXT DEFAULT CURRENT_TIMESTAMP);
    """)
    con.commit(); con.close()
init()

def user():
    return session.get('usuario') or 'invitado'

SEL = """SELECT r.*,
 (SELECT COUNT(*) FROM likes l WHERE l.reel_id=r.id) AS likes,
 (SELECT COUNT(*) FROM comentarios c WHERE c.reel_id=r.id) AS ncom,
 (SELECT COUNT(*) FROM likes l WHERE l.reel_id=r.id AND l.usuario=:u) AS me_gusta,
 (SELECT COUNT(*) FROM guardados g WHERE g.reel_id=r.id AND g.usuario=:u) AS guardado
 FROM reels r """

def listar(where='r.borrador=0', params=None, orden='r.id DESC'):
    p = {'u': user()}
    p.update(params or {})
    con = db()
    rows = con.execute(SEL + ' WHERE ' + where + ' ORDER BY ' + orden, p).fetchall()
    con.close()
    return rows

def pagina(reels, titulo='', q=''):
    return render_template('reels/lista.html', reels=reels, titulo=titulo, q=q, usuario=user())

# ---------- VER ----------
@bp.route('/')
def ver():
    return pagina(listar())

@bp.route('/<int:rid>')
def uno(rid):
    return pagina(listar('r.id=:id', {'id': rid}), 'Reel')

# ---------- BUSCAR ----------
@bp.route('/buscar')
def buscar():
    q = request.args.get('q', '').strip()
    r = listar("r.borrador=0 AND (r.caption LIKE :q OR r.usuario LIKE :q OR r.musica LIKE :q)", {'q': '%' + q + '%'})
    return pagina(r, 'Resultados para: ' + q, q)

# ---------- PERFIL DEL CREADOR ----------
@bp.route('/usuario/<nombre>')
def perfil(nombre):
    r = listar('r.borrador=0 AND r.usuario=:n', {'n': nombre})
    con = db()
    total_likes = con.execute("SELECT COUNT(*) FROM likes WHERE reel_id IN (SELECT id FROM reels WHERE usuario=?)", (nombre,)).fetchone()[0]
    con.close()
    return pagina(r, '@%s · %d reels · %d me gusta' % (nombre, len(r), total_likes))

# ---------- GUARDADOS ----------
@bp.route('/guardados')
def guardados():
    r = listar('r.id IN (SELECT reel_id FROM guardados WHERE usuario=:u)')
    return pagina(r, 'Reels guardados')

# ---------- CREAR / REMIX / PLANTILLAS ----------
@bp.route('/crear', methods=['GET', 'POST'])
def crear():
    if request.method == 'POST':
        url = request.form.get('url', '').strip()
        f = request.files.get('archivo')
        if f and f.filename:
            carpeta = os.path.join(current_app.static_folder, 'reels')
            os.makedirs(carpeta, exist_ok=True)
            nombre = uuid.uuid4().hex + '_' + secure_filename(f.filename)
            f.save(os.path.join(carpeta, nombre))
            url = url_for('static', filename='reels/' + nombre)
        if not url:
            return redirect(url_for('reels.crear'))
        borrador = 1 if request.form.get('accion') == 'borrador' else 0
        remix = request.form.get('remix_de') or None
        con = db()
        con.execute("INSERT INTO reels(usuario,url,caption,musica,filtro,borrador,remix_de) VALUES(?,?,?,?,?,?,?)",
                    (user(), url, request.form.get('caption', ''), request.form.get('musica', ''),
                     request.form.get('filtro', 'none'), borrador, remix))
        con.commit(); con.close()
        return redirect(url_for('reels.borradores' if borrador else 'reels.ver'))

    base = {'url': '', 'caption': '', 'musica': '', 'filtro': 'none', 'remix_de': ''}
    if request.args.get('remix'):
        con = db()
        o = con.execute("SELECT * FROM reels WHERE id=?", (request.args['remix'],)).fetchone()
        con.close()
        if o:
            base.update(url=o['url'], musica=o['musica'], filtro=o['filtro'],
                        caption='Remix de @' + o['usuario'], remix_de=o['id'])
    if request.args.get('plantilla'):
        for p in PLANTILLAS:
            if str(p['id']) == request.args['plantilla']:
                base.update(caption=p['caption'], musica=p['musica'], filtro=p['filtro'])
    return render_template('reels/crear.html', base=base, musica=MUSICA, filtros=FILTROS, usuario=user())

@bp.route('/plantillas')
def plantillas():
    return render_template('reels/plantillas.html', plantillas=PLANTILLAS, usuario=user())

# ---------- BORRADORES ----------
@bp.route('/borradores')
def borradores():
    r = listar('r.borrador=1 AND r.usuario=:n', {'n': user()})
    return render_template('reels/borradores.html', reels=r, usuario=user())

@bp.route('/<int:rid>/publicar', methods=['POST'])
def publicar(rid):
    con = db()
    con.execute("UPDATE reels SET borrador=0 WHERE id=? AND usuario=?", (rid, user()))
    con.commit(); con.close()
    return redirect(url_for('reels.ver'))

@bp.route('/<int:rid>/eliminar', methods=['POST'])
def eliminar(rid):
    con = db()
    con.execute("DELETE FROM reels WHERE id=? AND usuario=?", (rid, user()))
    con.commit(); con.close()
    return redirect(request.referrer or url_for('reels.ver'))

# ---------- ACCIONES (AJAX) ----------
def toggle(tabla, rid):
    con = db()
    u = user()
    ya = con.execute("SELECT 1 FROM %s WHERE reel_id=? AND usuario=?" % tabla, (rid, u)).fetchone()
    if ya:
        con.execute("DELETE FROM %s WHERE reel_id=? AND usuario=?" % tabla, (rid, u))
    else:
        con.execute("INSERT INTO %s(reel_id,usuario) VALUES(?,?)" % tabla, (rid, u))
    con.commit()
    n = con.execute("SELECT COUNT(*) FROM %s WHERE reel_id=?" % tabla, (rid,)).fetchone()[0]
    con.close()
    return jsonify(activo=not ya, total=n)

@bp.route('/<int:rid>/like', methods=['POST'])
def like(rid):
    return toggle('likes', rid)

@bp.route('/<int:rid>/guardar', methods=['POST'])
def guardar(rid):
    return toggle('guardados', rid)

@bp.route('/<int:rid>/compartir', methods=['POST'])
def compartir(rid):
    con = db()
    con.execute("UPDATE reels SET compartidos=compartidos+1 WHERE id=?", (rid,))
    con.commit(); con.close()
    return jsonify(ok=True)

@bp.route('/<int:rid>/comentarios', methods=['GET', 'POST'])
def comentarios(rid):
    con = db()
    if request.method == 'POST':
        t = (request.get_json(silent=True) or {}).get('texto', '').strip()
        if t:
            con.execute("INSERT INTO comentarios(reel_id,usuario,texto) VALUES(?,?,?)", (rid, user(), t))
            con.commit()
    rows = con.execute("SELECT usuario,texto FROM comentarios WHERE reel_id=? ORDER BY id", (rid,)).fetchall()
    con.close()
    return jsonify([dict(r) for r in rows])

@bp.route('/<int:rid>/reportar', methods=['POST'])
def reportar(rid):
    motivo = (request.get_json(silent=True) or {}).get('motivo', 'otro')
    con = db()
    con.execute("INSERT INTO reportes(reel_id,usuario,motivo) VALUES(?,?,?)", (rid, user(), motivo))
    con.commit(); con.close()
    return jsonify(ok=True)
