import sqlite3
# --- 1. Parchar app.py (si ya está, no lo repite) ---
t=open('app.py').read()
if 'salud_cardio' not in t:
    t=t.replace("        tutor TEXT, fecha_carga TEXT DEFAULT CURRENT_TIMESTAMP",
    "        tutor TEXT,\n        salud_cardio TEXT, salud_resp TEXT, salud_metab TEXT, salud_epitelial TEXT, salud_psico TEXT,\n        salud_convulsiones TEXT, salud_operaciones TEXT, salud_columna TEXT, salud_quebraduras TEXT, salud_otra_med TEXT,\n        necesidades_esp TEXT,\n        fecha_carga TEXT DEFAULT CURRENT_TIMESTAMP")
    t=t.replace("aut1,aut1_dni,aut2,aut2_dni,aut3,aut3_dni,aut4,aut4_dni,tutor)",
    "aut1,aut1_dni,aut2,aut2_dni,aut3,aut3_dni,aut4,aut4_dni,tutor, salud_cardio, salud_resp, salud_metab, salud_epitelial, salud_psico, salud_convulsiones, salud_operaciones, salud_columna, salud_quebraduras, salud_otra_med, necesidades_esp)")
    t=t.replace("VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
    "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)")
    t=t.replace('f.get("aut4"), f.get("aut4_dni"),\n              f.get("tutor")))',
    'f.get("aut4"), f.get("aut4_dni"),\n              f.get("tutor"),\n              f.get("salud_cardio"), f.get("salud_resp"), f.get("salud_metab"), f.get("salud_epitelial"), f.get("salud_psico"),\n              f.get("salud_convulsiones"), f.get("salud_operaciones"), f.get("salud_columna"), f.get("salud_quebraduras"), f.get("salud_otra_med"),\n              f.get("necesidades_esp")))')
    open('app.py','w').write(t)
    print("app.py parchado")
else:
    print("app.py ya estaba")

# --- 2. Migrar base ---
db=sqlite3.connect('esc_verano.db')
cols=[c[1] for c in db.execute("PRAGMA table_info(inscripciones)")]
for c in ["salud_cardio","salud_resp","salud_metab","salud_epitelial","salud_psico","salud_convulsiones","salud_operaciones","salud_columna","salud_quebraduras","salud_otra_med","necesidades_esp"]:
    if c not in cols:
        db.execute(f"ALTER TABLE inscripciones ADD COLUMN {c} TEXT")
        print("DB agregada",c)
db.commit(); db.close()
print("DB lista")

# --- 3. Parchar formulario.html ---
f=open('templates/formulario.html').read()
if 'Antecedentes de Salud' not in f:
    salud="""
<h3>Antecedentes de Salud</h3>
<p style="font-size:13px;color:#555">Marca SI / NO en cada uno. Si es SI, detalla abajo.</p>
<div class="row"><div><label>Cardiologico</label><select name="salud_cardio"><option value="NO">NO</option><option value="SI">SI</option></select></div><div><label>Respiratorio</label><select name="salud_resp"><option value="NO">NO</option><option value="SI">SI</option></select></div></div>
<div class="row"><div><label>Metabolico</label><select name="salud_metab"><option value="NO">NO</option><option value="SI">SI</option></select></div><div><label>Epitelial / Piel</label><select name="salud_epitelial"><option value="NO">NO</option><option value="SI">SI</option></select></div></div>
<div class="row"><div><label>Psicologico</label><select name="salud_psico"><option value="NO">NO</option><option value="SI">SI</option></select></div><div><label>Convulsiones</label><select name="salud_convulsiones"><option value="NO">NO</option><option value="SI">SI</option></select></div></div>
<div class="row"><div><label>Operaciones recientes</label><select name="salud_operaciones"><option value="NO">NO</option><option value="SI">SI</option></select></div><div><label>Columna</label><select name="salud_columna"><option value="NO">NO</option><option value="SI">SI</option></select></div></div>
<div class="row"><div><label>Quebraduras recientes</label><select name="salud_quebraduras"><option value="NO">NO</option><option value="SI">SI</option></select></div><div><label>Otra medicacion</label><input name="salud_otra_med" placeholder="Si toma otra, cual?"></div></div>
<label>Necesidades especiales / Info que debemos saber</label><textarea name="necesidades_esp" rows="3" placeholder="Ej: usa lentes, necesita acompanamiento, etc."></textarea>
"""
    f=f.replace("<h3>Autorizados a retirar", salud + "<h3>Autorizados a retirar")
    open('templates/formulario.html','w').write(f)
    print("formulario parchado")
else:
    print("formulario ya estaba")
print("LISTO GATO MAGICO 🐱✨")
