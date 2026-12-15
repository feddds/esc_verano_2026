import openpyxl, sqlite3
wb = openpyxl.load_workbook("esc_verano_socios_2026.xlsx", data_only=True)
ws = wb.active
rows = list(ws.iter_rows(values_only=True))
groups = {}
for r in rows:
    dni = str(r[3]).strip()
    groups.setdefault(dni, []).append(r)
db = sqlite3.connect("esc_verano.db")
db.execute("DELETE FROM habilitados")
for dni, g in groups.items():
    ext = "SI" if any("JORNADA" in str(x[4]) for x in g) else "NO"
    main = [x for x in g if "JORNADA" not in str(x[4])]
    main = [x for x in main if " NO SOCIOS" not in str(x[4]) and " NO-SOCIOS" not in str(x[4])]
    if not main: continue
    combo = [x for x in main if "COMBO" in str(x[4])]
    pick = sorted(combo if combo else main, key=lambda x: str(x[5]), reverse=True)[0]
    db.execute("INSERT OR REPLACE INTO habilitados VALUES (?,?,?,?,?,?,?,?,?,?)",
        (dni, str(pick[0]), str(pick[1]), str(pick[2]), str(pick[4]), pick[7], str(pick[8]), ext, str(pick[5]), str(pick[9])))
db.commit()
print("Cargados:", db.execute("SELECT COUNT(*) FROM habilitados").fetchone()[0])
