import os
import io
from datetime import date
import psycopg2
import psycopg2.extras
from functools import wraps
from openpyxl import Workbook
from flask import Flask, render_template, request, redirect, url_for, g, Response
import functools

app = Flask(__name__)
REPORTE_USER = os.environ.get("REPORTE_USER", "clubaleman")
REPORTE_PASS = os.environ.get("REPORTE_PASS", "aleman2026")

def requiere_login_reporte(f):
    @functools.wraps(f)
    def decorada(*args, **kwargs):
        auth = request.authorization
        if not auth or auth.username != REPORTE_USER or auth.password != REPORTE_PASS:
            return Response("Acceso restringido - Club Aleman", 401, {"WWW-Authenticate": 'Basic realm="Reporte Club Aleman"'})
        return f(*args, **kwargs)
    return decorada

DATABASE_URL = os.environ.get("DATABASE_URL")

def get_db():
    if "db" not in g:
        g.db = psycopg2.connect(DATABASE_URL)
        g.db.cursor_factory = psycopg2.extras.DictCursor
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop("db", None)
    if db:
        db.close()

def init_db():
    db = psycopg2.connect(DATABASE_URL)
    cur = db.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS habilitados (
        dni TEXT PRIMARY KEY,
        codigo TEXT, nombre TEXT, categoria TEXT,
        cargo TEXT, edad INTEGER, telefono TEXT, fecha_nac_socio TEXT, celular TEXT, mail1 TEXT,
        horario_extendido TEXT, monto TEXT, fecha TEXT
    );
    CREATE TABLE IF NOT EXISTS inscripciones (
        dni TEXT PRIMARY KEY,
        nombre TEXT, fecha_nac TEXT, edad INTEGER,
        domicilio TEXT, tel_papa TEXT, tel_mama TEXT, tel_otros TEXT,
        obra_social TEXT, nro_afiliado TEXT,
        alergico TEXT, medicacion_si TEXT, medicacion_cual TEXT,
        asistio TEXT, sabe_nadar TEXT, nota_profes TEXT,
        aut1 TEXT, aut1_dni TEXT,
        aut2 TEXT, aut2_dni TEXT,
        aut3 TEXT, aut3_dni TEXT,
        aut4 TEXT, aut4_dni TEXT,
        tutor TEXT,
        salud_cardio TEXT, salud_resp TEXT, salud_metab TEXT, salud_epitelial TEXT, salud_psico TEXT,
        salud_convulsiones TEXT, salud_operaciones TEXT, salud_columna TEXT, salud_quebraduras TEXT, salud_otra_med TEXT,
        necesidades_esp TEXT,
        fecha_carga TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    db.commit(); cur.close(); db.close()

try:
    if DATABASE_URL:
        init_db()
except Exception as e:
    print(f"init_db error: {e}")

@app.route("/", methods=["GET","POST"])
def index():
    msg = ""
    if request.method == "POST":
        dni = request.form.get("dni","").strip()
        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT * FROM habilitados WHERE dni=%s", (dni,))
        habilitado = cur.fetchone()
        cur.close()
        if not habilitado:
            msg = f"DNI {dni} no esta habilitado como SOCIO. Consulta en secretaria."
        else:
            return redirect(url_for("formulario", dni=dni))
    return render_template("index.html", msg=msg)

@app.route("/formulario/<dni>", methods=["GET","POST"])
def formulario(dni):
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT * FROM habilitados WHERE dni=%s", (dni,))
    hab = cur.fetchone()
    if not hab:
        cur.close()
        return redirect(url_for("index"))
    cur.execute("SELECT * FROM inscripciones WHERE dni=%s", (dni,))
    prev = cur.fetchone()
    if request.method == "POST":
        f = request.form
        _tn = f.get("tutor_nombre","").strip()
        _td = f.get("tutor_dni","").strip()
        tutor_combinado = f"{_tn} - DNI {_td}" if _tn else f.get("tutor","")
        cur.execute("""
        INSERT INTO inscripciones
        (dni,nombre,fecha_nac,edad,domicilio,tel_papa,tel_mama,tel_otros,
         obra_social,nro_afiliado,alergico,medicacion_si,medicacion_cual,
         asistio,sabe_nadar,nota_profes,
         aut1,aut1_dni,aut2,aut2_dni,aut3,aut3_dni,aut4,aut4_dni,tutor,
         salud_cardio, salud_resp, salud_metab, salud_epitelial, salud_psico,
         salud_convulsiones, salud_operaciones, salud_columna, salud_quebraduras, salud_otra_med, necesidades_esp)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (dni) DO UPDATE SET
        nombre=EXCLUDED.nombre, fecha_nac=EXCLUDED.fecha_nac, edad=EXCLUDED.edad,
        domicilio=EXCLUDED.domicilio, tel_papa=EXCLUDED.tel_papa, tel_mama=EXCLUDED.tel_mama, tel_otros=EXCLUDED.tel_otros,
        obra_social=EXCLUDED.obra_social, nro_afiliado=EXCLUDED.nro_afiliado,
        alergico=EXCLUDED.alergico, medicacion_si=EXCLUDED.medicacion_si, medicacion_cual=EXCLUDED.medicacion_cual,
        asistio=EXCLUDED.asistio, sabe_nadar=EXCLUDED.sabe_nadar, nota_profes=EXCLUDED.nota_profes,
        aut1=EXCLUDED.aut1, aut1_dni=EXCLUDED.aut1_dni, aut2=EXCLUDED.aut2, aut2_dni=EXCLUDED.aut2_dni,
        aut3=EXCLUDED.aut3, aut3_dni=EXCLUDED.aut3_dni, aut4=EXCLUDED.aut4, aut4_dni=EXCLUDED.aut4_dni, tutor=EXCLUDED.tutor,
        salud_cardio=EXCLUDED.salud_cardio, salud_resp=EXCLUDED.salud_resp, salud_metab=EXCLUDED.salud_metab,
        salud_epitelial=EXCLUDED.salud_epitelial, salud_psico=EXCLUDED.salud_psico,
        salud_convulsiones=EXCLUDED.salud_convulsiones, salud_operaciones=EXCLUDED.salud_operaciones,
        salud_columna=EXCLUDED.salud_columna, salud_quebraduras=EXCLUDED.salud_quebraduras,
        salud_otra_med=EXCLUDED.salud_otra_med, necesidades_esp=EXCLUDED.necesidades_esp
        """, (dni, f.get("nombre"), f.get("fecha_nac"), f.get("edad") or None, f.get("domicilio"),
              f.get("tel_papa"), f.get("tel_mama"), f.get("tel_otros"),
              f.get("obra_social"), f.get("nro_afiliado"), f.get("alergico"),
              f.get("medicacion_si"), f.get("medicacion_cual"),
              f.get("asistio"), f.get("sabe_nadar"), f.get("nota_profes"),
              f.get("aut1"), f.get("aut1_dni"), f.get("aut2"), f.get("aut2_dni"),
              f.get("aut3"), f.get("aut3_dni"), f.get("aut4"), f.get("aut4_dni"),
              tutor_combinado,
              f.get("salud_cardio"), f.get("salud_resp"), f.get("salud_metab"), f.get("salud_epitelial"), f.get("salud_psico"),
              f.get("salud_convulsiones"), f.get("salud_operaciones"), f.get("salud_columna"), f.get("salud_quebraduras"), f.get("salud_otra_med"),
              f.get("necesidades_esp")))
        db.commit()
        cur.close()
        return redirect(url_for("index", ok=1))
    # Prellenar con datos de base_socios si es la primera vez
    if not prev and hab:
        try:
            from datetime import date as _d
            fn = hab["fecha_nac_socio"] if "fecha_nac_socio" in hab.keys() else None
            edad_calc = hab["edad"] if "edad" in hab.keys() else None
            if fn:
                y,m,d = map(int, str(fn).split("-"))
                hoy = _d.today()
                edad_calc = hoy.year - y - ((hoy.month, hoy.day) < (m, d))
        except:
            fn = hab["fecha_nac_socio"] if "fecha_nac_socio" in hab.keys() else None
            edad_calc = hab["edad"] if "edad" in hab.keys() else None
        prev = {
            "fecha_nac": fn,
            "edad": edad_calc,
            "tel_papa": hab["celular"] if "celular" in hab.keys() else "",
            "nombre": hab["nombre"],
        }
    # Separar tutor combinado en nombre y dni para mostrar
    if prev and prev.get("tutor"):
        try:
            _tt = str(prev["tutor"])
            if " - DNI " in _tt:
                _n, _d = _tt.split(" - DNI ", 1)
                prev = dict(prev)
                prev["tutor_nombre"] = _n.strip()
                prev["tutor_dni"] = _d.strip().split(" - ")[0].strip()
            else:
                prev = dict(prev)
                prev["tutor_nombre"] = _tt
                prev["tutor_dni"] = ""
        except:
            pass
    cur.close()
    return render_template("formulario.html", hab=hab, prev=prev)


# --- Acceso reporte ---
import os as _os
from functools import wraps
from flask import Response
REPORTE_USER = _os.environ.get("REPORTE_USER", "clubaleman")
REPORTE_PASS = _os.environ.get("REPORTE_PASS", "ca2026")
def check_auth(username, password):
    return username == REPORTE_USER and password == REPORTE_PASS
def authenticate():
    return Response("Necesitas usuario y clave para ver el reporte.", 401, {"WWW-Authenticate": 'Basic realm="Reporte Club Aleman"'})
def requires_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password):
            return authenticate()
        return f(*args, **kwargs)
    return decorated

@app.route("/reporte")
@requires_auth
@requiere_login_reporte
def reporte():
    # 🐱 Filtros gatitos mimosos
    filtro_edad = request.args.get('edad', '').strip()
    filtro_buscar = request.args.get('buscar', '').strip().lower()
    filtro_estado = request.args.get('estado', '').strip()
    # Para el dropdown: todas las edades posibles 5 a 17
    edades_disponibles = list(range(5, 18))
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT h.fecha_nac_socio AS fecha_hab, h.edad AS edad_hab, h.dni AS dni_hab, h.nombre AS nombre_hab, h.codigo, h.nombre, h.categoria, h.dni, h.cargo, h.horario_extendido,
               i.* FROM habilitados h
        LEFT JOIN inscripciones i ON i.dni = h.dni
        ORDER BY h.nombre
    """)
    rows = cur.fetchall()
    for r in rows:
        if not r.get('dni'):
            r['dni'] = r.get('dni_hab')
        if not r.get('nombre'):
            r['nombre'] = r.get('nombre_hab')
        if not r.get('edad') and r.get('edad_hab'):
            r['edad'] = r.get('edad_hab')
        if not r.get('edad') and r.get('fecha_hab'):
            try:
                fn = r.get('fecha_hab')
                if hasattr(fn, 'year'):
                    hoy = date.today()
                    r['edad'] = hoy.year - fn.year - ((hoy.month, hoy.day) < (fn.month, fn.day))
                elif isinstance(fn, str) and len(fn) >= 4:
                    r['edad'] = date.today().year - int(fn[:4])
            except Exception:
                pass
    # 🐱 Gatito calcula conteo por edad ANTES de filtrar (para los grupos)
    from collections import Counter
    conteo_por_edad = dict(sorted(Counter([str(r.get('edad')) for r in rows if r.get('edad') is not None]).items(), key=lambda x: int(x[0]) if str(x[0]).isdigit() else 999))

    # 🐱 Gatito filtra
    rows_filtradas = []
    for r in rows:
        # Filtro Edad
        if filtro_edad and str(r.get('edad')) != filtro_edad:
            continue
        # Filtro Buscar (nombre o dni)
        if filtro_buscar:
            texto = f"{r.get('nombre','')} {r.get('dni','')} {r.get('dni_hab','')}".lower()
            if filtro_buscar not in texto:
                continue
        # Filtro Estado: Completado = tiene inscripción (tiene id de inscripciones), Pendiente = no tiene
        if filtro_estado:
            tiene_insc = bool(r.get('tutor'))  # 🐱 Completo = tiene tutor, como en el HTML
            if filtro_estado == 'Completado' and not tiene_insc:
                continue
            if filtro_estado == 'Pendiente' and tiene_insc:
                continue
        rows_filtradas.append(r)
    rows = rows_filtradas

    cur.execute("SELECT COUNT(*) AS c FROM habilitados")
    total = cur.fetchone()["c"]
    cur.execute("SELECT COUNT(*) AS c FROM inscripciones")
    completos = cur.fetchone()["c"]
    cur.close()
    return render_template("reporte.html", rows=rows, total=total, completos=completos,
                           filtro_edad=filtro_edad, filtro_buscar=filtro_buscar, filtro_estado=filtro_estado,
                           edades_disponibles=edades_disponibles, conteo_por_edad=conteo_por_edad,
                           total_filtrado=len(rows))


@app.route("/reporte.xlsx")
@requires_auth
@requiere_login_reporte
def reporte_xlsx():
    from flask import send_file
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT h.nombre AS nombre_hab, h.codigo, h.categoria, h.dni, h.cargo, h.horario_extendido, h.fecha_nac_socio AS fecha_hab, h.edad AS edad_hab, h.dni AS dni_hab,
               i.* FROM habilitados h
        LEFT JOIN inscripciones i ON i.dni = h.dni
        ORDER BY h.nombre
    """)
    rows = cur.fetchall()
    wb = Workbook()
    ws = wb.active
    ws.title = "Reporte"
    ws.append(["Menor", "Codigo", "Categoria", "DNI", "Edad", "Cargo", "Horario Extendido", "Alergia", "Medicacion", "Obra Social", "Nro Afiliado", "Sabe Nadar", "Asistio", "Nota Profes", "Tel Papa", "Tel Mama", "Domicilio", "Aut 1", "DNI Aut1", "Aut 2", "DNI Aut2", "Aut 3", "DNI Aut3", "Aut 4", "DNI Aut4", "Tutor", "Estado"])
    for r in rows:
        nombre = r.get('nombre') or r.get('nombre_hab') or ''
        dni_val = r.get('dni') or r.get('dni_hab') or ''
        edad = r.get('edad') or r.get('edad_hab')
        if not edad and r.get('fecha_hab'):
            try:
                fn = r.get('fecha_hab')
                if hasattr(fn, 'year'):
                    hoy = date.today()
                    edad = hoy.year - fn.year - ((hoy.month, hoy.day) < (fn.month, fn.day))
                elif isinstance(fn, str) and len(fn) >= 4:
                    edad = date.today().year - int(fn[:4])
            except Exception:
                edad = ''
        ws.append([
            nombre, r.get('codigo') or '', r.get('categoria') or '', dni_val, edad or '',
            r.get('cargo') or '', r.get('horario_extendido') or '',
            r.get('alergico') or '', f"{r.get('medicacion_si') or ''} {r.get('medicacion_cual') or ''}".strip(),
            r.get('obra_social') or '', r.get('nro_afiliado') or '',
            r.get('sabe_nadar') or '', r.get('asistio') or '', r.get('nota_profes') or '',
            r.get('tel_papa') or '', r.get('tel_mama') or '', r.get('domicilio') or '',
            r.get('aut1') or '', r.get('aut1_dni') or '', r.get('aut2') or '', r.get('aut2_dni') or '',
            r.get('aut3') or '', r.get('aut3_dni') or '', r.get('aut4') or '', r.get('aut4_dni') or '',
            r.get('tutor') or '', 'Completo' if r.get('tutor') else 'Pendiente'
        ])
    # ancho columnas
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = 18
    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['Q'].width = 22
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = ws.dimensions
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return send_file(buf, as_attachment=True, download_name="reporte_escuela_verano.xlsx", mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
