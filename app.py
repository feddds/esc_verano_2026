import os, sqlite3
from flask import Flask, render_template, request, redirect, url_for, g

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "esc_verano.db")

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop("db", None)
    if db: db.close()

def init_db():
    db = sqlite3.connect(DB)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS habilitados (
        dni TEXT PRIMARY KEY,
        codigo TEXT, nombre TEXT, categoria TEXT,
        cargo TEXT, edad INTEGER, telefono TEXT,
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
        fecha_carga TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)
    db.commit(); db.close()

@app.route("/", methods=["GET","POST"])
def index():
    msg = ""
    habilitado = None
    if request.method == "POST":
        dni = request.form.get("dni","").strip()
        db = get_db()
        habilitado = db.execute("SELECT * FROM habilitados WHERE dni=?", (dni,)).fetchone()
        if not habilitado:
            msg = f"DNI {dni} no esta habilitado como SOCIO. Consulta en secretaria."
        else:
            return redirect(url_for("formulario", dni=dni))
    return render_template("index.html", msg=msg)

@app.route("/formulario/<dni>", methods=["GET","POST"])
def formulario(dni):
    db = get_db()
    hab = db.execute("SELECT * FROM habilitados WHERE dni=?", (dni,)).fetchone()
    if not hab:
        return redirect(url_for("index"))
    prev = db.execute("SELECT * FROM inscripciones WHERE dni=?", (dni,)).fetchone()
    if request.method == "POST":
        f = request.form
        db.execute("""
        INSERT OR REPLACE INTO inscripciones
        (dni,nombre,fecha_nac,edad,domicilio,tel_papa,tel_mama,tel_otros,
         obra_social,nro_afiliado,alergico,medicacion_si,medicacion_cual,
         asistio,sabe_nadar,nota_profes,
         aut1,aut1_dni,aut2,aut2_dni,aut3,aut3_dni,aut4,aut4_dni,tutor, salud_cardio, salud_resp, salud_metab, salud_epitelial, salud_psico, salud_convulsiones, salud_operaciones, salud_columna, salud_quebraduras, salud_otra_med, necesidades_esp)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (dni, f.get("nombre"), f.get("fecha_nac"), f.get("edad"), f.get("domicilio"),
              f.get("tel_papa"), f.get("tel_mama"), f.get("tel_otros"),
              f.get("obra_social"), f.get("nro_afiliado"), f.get("alergico"),
              f.get("medicacion_si"), f.get("medicacion_cual"),
              f.get("asistio"), f.get("sabe_nadar"), f.get("nota_profes"),
              f.get("aut1"), f.get("aut1_dni"), f.get("aut2"), f.get("aut2_dni"),
              f.get("aut3"), f.get("aut3_dni"), f.get("aut4"), f.get("aut4_dni"),
              f.get("tutor"),
              f.get("salud_cardio"), f.get("salud_resp"), f.get("salud_metab"), f.get("salud_epitelial"), f.get("salud_psico"),
              f.get("salud_convulsiones"), f.get("salud_operaciones"), f.get("salud_columna"), f.get("salud_quebraduras"), f.get("salud_otra_med"),
              f.get("necesidades_esp")))
        db.commit()
        return redirect(url_for("reporte"))
    return render_template("formulario.html", hab=hab, prev=prev)

@app.route("/reporte")
def reporte():
    db = get_db()
    rows = db.execute("""
        SELECT h.codigo, h.nombre, h.categoria, h.dni, h.cargo, h.horario_extendido,
               i.* FROM habilitados h
        LEFT JOIN inscripciones i ON i.dni = h.dni
        ORDER BY h.nombre
    """).fetchall()
    total = db.execute("SELECT COUNT(*) c FROM habilitados").fetchone()["c"]
    completos = db.execute("SELECT COUNT(*) c FROM inscripciones").fetchone()["c"]
    return render_template("reporte.html", rows=rows, total=total, completos=completos)

if __name__ == "__main__":
    init_db()
    import os
    app.run(debug=False, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
