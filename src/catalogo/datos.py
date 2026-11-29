# --8<-- encabezado-grupo
# Archivo: src/catalogo/datos.py
# Objetivo: Fuente ÚNICA del catálogo de catering (3 cocinas): ingredientes con costo/alérgenos/kcal y recetas.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261128
# Última modificación: 20261128
# --8<-- fin-encabezado-grupo
"""Catálogo de catering (chilena · peruana · china) — **fuente única de verdad**.

Se usa para (a) **costear** recetas, (b) derivar **alérgenos** y **nutrición**, (c) aplicar las **reglas
de clima** (`sensible_calor`), (d) armar menús por `tipo`/`cocina`, y (e) generar los **documentos del
RAG**. Desde aquí se **estructura en PostgreSQL** (ver `deploy/sql/catalogo.sql` y
`tools/cargar_catalogo_pg.py`). **Objetivo del proyecto: la persistencia vive en PostgreSQL, no en SQLite.**

Convención de costeo (igual que en tarea_2): el precio se guarda **en función de la unidad que usa la
receta**, así el costo por ingrediente es `cantidad × precio_unitario` (sin conversión). Para N personas
se escala por `N / porciones_base`. **Precios en CLP, referenciales/simulados.**

Estructuras:
  INGREDIENTES[nombre] = {unidad, precio_clp, kcal, alergenos:set, grupo}
  RECETAS[nombre]      = {cocina, tipo, sensible_calor, porciones_base, descripcion, items:[(ing, cant)]}

`alergenos` admite: gluten, soya, mani, sesamo, pescado, mariscos, lacteos, huevo.
`grupo` admite: carne, pollo, cerdo, pescado, marisco, lacteo, huevo, vegetal, fruta, cereal, legumbre,
                condimento, aceite, bebida, endulzante.
`tipo` admite: entrada, fondo, acompanamiento, postre, bebida.
"""
from __future__ import annotations

# ── Ingredientes: unidad + precio CLP por 1 unidad (sin conversión) + kcal/unidad + alérgenos + grupo ──
INGREDIENTES: dict[str, dict] = {
    # --- base chilena (heredada de tarea_2, con alérgenos/grupo explícitos) ---
    "harina":            {"unidad": "g",      "precio_clp": 1.1,  "kcal": 3.6, "alergenos": {"gluten"}, "grupo": "cereal"},
    "carne molida":      {"unidad": "g",      "precio_clp": 8.0,  "kcal": 2.5, "alergenos": set(),      "grupo": "carne"},
    "posta de vacuno":   {"unidad": "g",      "precio_clp": 9.0,  "kcal": 1.4, "alergenos": set(),      "grupo": "carne"},
    "trutro de pollo":   {"unidad": "g",      "precio_clp": 4.5,  "kcal": 2.1, "alergenos": set(),      "grupo": "pollo"},
    "longaniza":         {"unidad": "g",      "precio_clp": 7.0,  "kcal": 3.0, "alergenos": set(),      "grupo": "cerdo"},
    "congrio":           {"unidad": "g",      "precio_clp": 12.0, "kcal": 1.0, "alergenos": {"pescado"},"grupo": "pescado"},
    "cebolla":           {"unidad": "unidad", "precio_clp": 300.0,"kcal": 40,  "alergenos": set(),      "grupo": "vegetal"},
    "ajo":               {"unidad": "diente", "precio_clp": 50.0, "kcal": 4,   "alergenos": set(),      "grupo": "vegetal"},
    "huevo":             {"unidad": "unidad", "precio_clp": 200.0,"kcal": 78,  "alergenos": {"huevo"},  "grupo": "huevo"},
    "aceite":            {"unidad": "ml",     "precio_clp": 3.0,  "kcal": 8.8, "alergenos": set(),      "grupo": "aceite"},
    "aceitunas":         {"unidad": "unidad", "precio_clp": 80.0, "kcal": 5,   "alergenos": set(),      "grupo": "vegetal"},
    "pasas":             {"unidad": "g",      "precio_clp": 6.0,  "kcal": 3.0, "alergenos": set(),      "grupo": "fruta"},
    "choclo":            {"unidad": "unidad", "precio_clp": 500.0,"kcal": 120, "alergenos": set(),      "grupo": "vegetal"},
    "albahaca":          {"unidad": "g",      "precio_clp": 20.0, "kcal": 0.2, "alergenos": set(),      "grupo": "condimento"},
    "zapallo":           {"unidad": "g",      "precio_clp": 1.5,  "kcal": 0.4, "alergenos": set(),      "grupo": "vegetal"},
    "porotos":           {"unidad": "g",      "precio_clp": 3.0,  "kcal": 3.3, "alergenos": set(),      "grupo": "legumbre"},
    "papa":              {"unidad": "g",      "precio_clp": 1.2,  "kcal": 0.8, "alergenos": set(),      "grupo": "vegetal"},
    "zanahoria":         {"unidad": "unidad", "precio_clp": 200.0,"kcal": 40,  "alergenos": set(),      "grupo": "vegetal"},
    "tomate":            {"unidad": "unidad", "precio_clp": 350.0,"kcal": 20,  "alergenos": set(),      "grupo": "vegetal"},
    "ají verde":         {"unidad": "unidad", "precio_clp": 150.0,"kcal": 15,  "alergenos": set(),      "grupo": "vegetal"},
    "cilantro":          {"unidad": "g",      "precio_clp": 15.0, "kcal": 0.2, "alergenos": set(),      "grupo": "condimento"},
    "pan de completo":   {"unidad": "unidad", "precio_clp": 250.0,"kcal": 180, "alergenos": {"gluten"}, "grupo": "cereal"},
    "vienesa":           {"unidad": "unidad", "precio_clp": 300.0,"kcal": 150, "alergenos": {"gluten"}, "grupo": "cerdo"},
    "palta":             {"unidad": "unidad", "precio_clp": 800.0,"kcal": 240, "alergenos": set(),      "grupo": "fruta"},
    "mayonesa":          {"unidad": "g",      "precio_clp": 5.0,  "kcal": 6.8, "alergenos": {"huevo"},  "grupo": "huevo"},
    "arroz":             {"unidad": "g",      "precio_clp": 1.5,  "kcal": 3.6, "alergenos": set(),      "grupo": "cereal"},
    "lentejas":          {"unidad": "g",      "precio_clp": 2.5,  "kcal": 3.5, "alergenos": set(),      "grupo": "legumbre"},
    "pancutras":         {"unidad": "g",      "precio_clp": 2.0,  "kcal": 2.8, "alergenos": {"gluten"}, "grupo": "cereal"},
    "leche":             {"unidad": "ml",     "precio_clp": 1.2,  "kcal": 0.6, "alergenos": {"lacteos"},"grupo": "lacteo"},
    "azúcar":            {"unidad": "g",      "precio_clp": 1.3,  "kcal": 4.0, "alergenos": set(),      "grupo": "endulzante"},
    "huesillo":          {"unidad": "unidad", "precio_clp": 120.0,"kcal": 90,  "alergenos": set(),      "grupo": "fruta"},
    "mote":              {"unidad": "g",      "precio_clp": 3.0,  "kcal": 3.6, "alergenos": {"gluten"}, "grupo": "cereal"},
    "comino":            {"unidad": "g",      "precio_clp": 30.0, "kcal": 3.8, "alergenos": set(),      "grupo": "condimento"},
    "vino tinto":        {"unidad": "ml",     "precio_clp": 2.0,  "kcal": 0.85,"alergenos": set(),      "grupo": "bebida"},
    "manteca":           {"unidad": "g",      "precio_clp": 4.0,  "kcal": 9.0, "alergenos": set(),      "grupo": "aceite"},
    "polvos de hornear": {"unidad": "g",      "precio_clp": 20.0, "kcal": 0.5, "alergenos": set(),      "grupo": "condimento"},
    "poroto verde":      {"unidad": "g",      "precio_clp": 3.0,  "kcal": 0.3, "alergenos": set(),      "grupo": "vegetal"},

    # --- cocina peruana ---
    "pescado blanco":    {"unidad": "g",      "precio_clp": 11.0, "kcal": 1.0, "alergenos": {"pescado"},  "grupo": "pescado"},
    "limón":             {"unidad": "unidad", "precio_clp": 150.0,"kcal": 20,  "alergenos": set(),        "grupo": "fruta"},
    "ají amarillo":      {"unidad": "g",      "precio_clp": 9.0,  "kcal": 0.4, "alergenos": set(),        "grupo": "condimento"},
    "camote":            {"unidad": "g",      "precio_clp": 1.4,  "kcal": 0.9, "alergenos": set(),        "grupo": "vegetal"},
    "choclo peruano":    {"unidad": "unidad", "precio_clp": 600.0,"kcal": 130, "alergenos": set(),        "grupo": "vegetal"},
    "pechuga de pollo":  {"unidad": "g",      "precio_clp": 6.0,  "kcal": 1.65,"alergenos": set(),        "grupo": "pollo"},
    "pan de molde":      {"unidad": "rebanada","precio_clp": 120.0,"kcal": 80, "alergenos": {"gluten"},   "grupo": "cereal"},
    "queso fresco":      {"unidad": "g",      "precio_clp": 6.5,  "kcal": 2.6, "alergenos": {"lacteos"},  "grupo": "lacteo"},
    "galletas de soda":  {"unidad": "unidad", "precio_clp": 60.0, "kcal": 30,  "alergenos": {"gluten"},   "grupo": "cereal"},
    "lomo de vacuno":    {"unidad": "g",      "precio_clp": 10.0, "kcal": 2.1, "alergenos": set(),        "grupo": "carne"},
    "salsa de soya":     {"unidad": "ml",     "precio_clp": 4.0,  "kcal": 0.6, "alergenos": {"soya", "gluten"}, "grupo": "condimento"},
    "sillao":            {"unidad": "ml",     "precio_clp": 4.0,  "kcal": 0.6, "alergenos": {"soya", "gluten"}, "grupo": "condimento"},
    "maíz morado":       {"unidad": "g",      "precio_clp": 3.5,  "kcal": 3.5, "alergenos": set(),        "grupo": "fruta"},
    "piña":              {"unidad": "g",      "precio_clp": 1.8,  "kcal": 0.5, "alergenos": set(),        "grupo": "fruta"},
    "canela":            {"unidad": "g",      "precio_clp": 25.0, "kcal": 2.5, "alergenos": set(),        "grupo": "condimento"},
    "leche condensada":  {"unidad": "g",      "precio_clp": 4.0,  "kcal": 3.2, "alergenos": {"lacteos"},  "grupo": "lacteo"},

    # --- cocina china / chifa ---
    "fideos de huevo":   {"unidad": "g",      "precio_clp": 3.0,  "kcal": 3.8, "alergenos": {"gluten", "huevo"}, "grupo": "cereal"},
    "masa wantán":       {"unidad": "unidad", "precio_clp": 40.0, "kcal": 25,  "alergenos": {"gluten", "huevo"}, "grupo": "cereal"},
    "brotes de soya":    {"unidad": "g",      "precio_clp": 2.0,  "kcal": 0.3, "alergenos": {"soya"},     "grupo": "vegetal"},
    "jengibre":          {"unidad": "g",      "precio_clp": 8.0,  "kcal": 0.8, "alergenos": set(),        "grupo": "condimento"},
    "cebollín":          {"unidad": "g",      "precio_clp": 6.0,  "kcal": 0.3, "alergenos": set(),        "grupo": "vegetal"},
    "maní":              {"unidad": "g",      "precio_clp": 6.0,  "kcal": 5.7, "alergenos": {"mani"},     "grupo": "legumbre"},
    "sésamo":            {"unidad": "g",      "precio_clp": 10.0, "kcal": 5.7, "alergenos": {"sesamo"},   "grupo": "condimento"},
    "aceite de sésamo":  {"unidad": "ml",     "precio_clp": 12.0, "kcal": 8.8, "alergenos": {"sesamo"},   "grupo": "aceite"},
    "cerdo":             {"unidad": "g",      "precio_clp": 7.5,  "kcal": 2.4, "alergenos": set(),        "grupo": "cerdo"},
    "camarón":           {"unidad": "g",      "precio_clp": 14.0, "kcal": 1.0, "alergenos": {"mariscos"}, "grupo": "marisco"},
    "pimiento":          {"unidad": "unidad", "precio_clp": 400.0,"kcal": 30,  "alergenos": set(),        "grupo": "vegetal"},
    "repollo":           {"unidad": "g",      "precio_clp": 0.9,  "kcal": 0.25,"alergenos": set(),        "grupo": "vegetal"},
    "vinagre de arroz":  {"unidad": "ml",     "precio_clp": 3.0,  "kcal": 0.2, "alergenos": set(),        "grupo": "condimento"},
    "salsa de ostras":   {"unidad": "ml",     "precio_clp": 6.0,  "kcal": 0.5, "alergenos": {"mariscos", "soya"}, "grupo": "condimento"},
    "tamari":            {"unidad": "ml",     "precio_clp": 7.0,  "kcal": 0.6, "alergenos": {"soya"},     "grupo": "condimento"},
    "champiñón":         {"unidad": "g",      "precio_clp": 4.0,  "kcal": 0.22,"alergenos": set(),        "grupo": "vegetal"},
    "ketchup":           {"unidad": "g",      "precio_clp": 3.5,  "kcal": 1.0, "alergenos": set(),        "grupo": "condimento"},
}

# ── Recetas: cocina · tipo · sensible_calor · porciones_base · descripcion · items[(ingrediente, cantidad)] ──
# `sensible_calor` = True si lleva pescado/marisco crudo, mayonesa o lácteos fríos (reglas C3/C4 del clima).
RECETAS: dict[str, dict] = {
    # ===================== COCINA CHILENA =====================
    "Empanadas de pino": {"cocina": "chilena", "tipo": "fondo", "sensible_calor": False, "porciones_base": 6,
        "descripcion": "Empanadas al horno rellenas de pino (carne, cebolla, huevo, aceituna).",
        "items": [("harina", 500), ("carne molida", 300), ("cebolla", 3), ("huevo", 3), ("aceitunas", 6), ("pasas", 30), ("comino", 5), ("aceite", 50)]},
    "Pastel de choclo": {"cocina": "chilena", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Pastel de choclo con pino de carne y pollo.",
        "items": [("choclo", 6), ("carne molida", 400), ("trutro de pollo", 300), ("cebolla", 2), ("huevo", 3), ("albahaca", 10), ("azúcar", 20)]},
    "Cazuela de vacuno": {"cocina": "chilena", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Cazuela con posta, papa, zapallo y choclo.",
        "items": [("posta de vacuno", 500), ("papa", 600), ("zapallo", 400), ("choclo", 2), ("zanahoria", 2), ("arroz", 60), ("cilantro", 15)]},
    "Porotos granados": {"cocina": "chilena", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Porotos con mazamorra de choclo y zapallo.",
        "items": [("porotos", 500), ("zapallo", 300), ("choclo", 2), ("cebolla", 1), ("albahaca", 10)]},
    "Charquicán": {"cocina": "chilena", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Guiso de carne con papa y zapallo, con huevo frito.",
        "items": [("posta de vacuno", 300), ("papa", 500), ("zapallo", 400), ("cebolla", 1), ("choclo", 1), ("huevo", 4)]},
    "Humitas": {"cocina": "chilena", "tipo": "acompanamiento", "sensible_calor": False, "porciones_base": 6,
        "descripcion": "Humitas de choclo molido cocidas en sus hojas.",
        "items": [("choclo", 8), ("cebolla", 1), ("albahaca", 10), ("manteca", 50)]},
    "Sopaipillas": {"cocina": "chilena", "tipo": "acompanamiento", "sensible_calor": False, "porciones_base": 6,
        "descripcion": "Sopaipillas de zapallo fritas.",
        "items": [("harina", 500), ("zapallo", 300), ("manteca", 80), ("polvos de hornear", 10), ("aceite", 300)]},
    "Completo italiano": {"cocina": "chilena", "tipo": "entrada", "sensible_calor": True, "porciones_base": 4,
        "descripcion": "Completo con palta, tomate y mayonesa (colores de la bandera italiana).",
        "items": [("pan de completo", 4), ("vienesa", 4), ("palta", 2), ("tomate", 2), ("mayonesa", 100)]},
    "Chorrillana": {"cocina": "chilena", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Papas fritas con carne, cebolla y huevo.",
        "items": [("papa", 800), ("posta de vacuno", 400), ("cebolla", 2), ("huevo", 4), ("aceite", 200)]},
    "Pebre": {"cocina": "chilena", "tipo": "acompanamiento", "sensible_calor": False, "porciones_base": 8,
        "descripcion": "Salsa fresca de tomate, cebolla, cilantro y ají.",
        "items": [("tomate", 2), ("cebolla", 1), ("cilantro", 20), ("ají verde", 2), ("aceite", 30)]},
    "Ensalada chilena": {"cocina": "chilena", "tipo": "acompanamiento", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Tomate y cebolla pluma con cilantro.",
        "items": [("tomate", 4), ("cebolla", 2), ("cilantro", 15), ("aceite", 20)]},
    "Caldillo de congrio": {"cocina": "chilena", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Caldillo de congrio con papa y verduras.",
        "items": [("congrio", 600), ("papa", 400), ("cebolla", 2), ("zanahoria", 1), ("tomate", 2), ("vino tinto", 100)]},
    "Lentejas": {"cocina": "chilena", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Guiso de lentejas con longaniza.",
        "items": [("lentejas", 400), ("longaniza", 200), ("cebolla", 1), ("zanahoria", 1), ("papa", 300)]},
    "Carbonada": {"cocina": "chilena", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Sopa-guiso de carne en cubos con verduras y arroz.",
        "items": [("posta de vacuno", 300), ("papa", 400), ("zapallo", 300), ("choclo", 1), ("zanahoria", 1), ("arroz", 50), ("poroto verde", 150)]},
    "Pantrucas": {"cocina": "chilena", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Sopa con láminas de masa (pancutras) y carne.",
        "items": [("pancutras", 300), ("posta de vacuno", 200), ("cebolla", 1), ("zanahoria", 1), ("huevo", 2), ("cilantro", 10)]},
    "Ajiaco": {"cocina": "chilena", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Sopa de carne con papas en rodajas y huevo.",
        "items": [("posta de vacuno", 300), ("papa", 500), ("cebolla", 2), ("huevo", 4), ("ají verde", 1), ("comino", 5)]},
    "Mote con huesillo": {"cocina": "chilena", "tipo": "bebida", "sensible_calor": False, "porciones_base": 6,
        "descripcion": "Bebida de mote de trigo con huesillos y jugo dulce.",
        "items": [("mote", 200), ("huesillo", 12), ("azúcar", 150)]},
    "Leche asada": {"cocina": "chilena", "tipo": "postre", "sensible_calor": True, "porciones_base": 6,
        "descripcion": "Postre horneado de leche, huevo y azúcar.",
        "items": [("leche", 1000), ("huevo", 6), ("azúcar", 200)]},
    "Arroz graneado": {"cocina": "chilena", "tipo": "acompanamiento", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Arroz graneado a la chilena con cebolla y zanahoria.",
        "items": [("arroz", 400), ("cebolla", 1), ("aceite", 30), ("zanahoria", 1)]},
    "Tomaticán": {"cocina": "chilena", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Guiso de carne con tomate, cebolla y choclo.",
        "items": [("posta de vacuno", 300), ("tomate", 4), ("cebolla", 2), ("choclo", 1), ("huevo", 2)]},

    # ===================== COCINA PERUANA =====================
    "Ceviche": {"cocina": "peruana", "tipo": "entrada", "sensible_calor": True, "porciones_base": 4,
        "descripcion": "Pescado blanco crudo marinado en limón con ají amarillo, cebolla y camote.",
        "items": [("pescado blanco", 600), ("limón", 10), ("cebolla", 2), ("ají amarillo", 30), ("camote", 300), ("choclo peruano", 1), ("cilantro", 15)]},
    "Lomo saltado": {"cocina": "peruana", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Salteado de lomo con cebolla, tomate y papas fritas, al wok con sillao.",
        "items": [("lomo de vacuno", 500), ("cebolla", 2), ("tomate", 3), ("papa", 500), ("sillao", 40), ("ají amarillo", 15), ("aceite", 60)]},
    "Ají de gallina": {"cocina": "peruana", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Pollo deshilachado en crema de ají amarillo, pan y queso, sobre papas.",
        "items": [("pechuga de pollo", 500), ("ají amarillo", 60), ("pan de molde", 4), ("leche", 300), ("queso fresco", 80), ("papa", 400), ("aceite", 40)]},
    "Causa limeña": {"cocina": "peruana", "tipo": "entrada", "sensible_calor": True, "porciones_base": 6,
        "descripcion": "Masa de papa amarilla con ají y limón, rellena con pollo y mayonesa.",
        "items": [("papa", 800), ("ají amarillo", 40), ("limón", 4), ("pechuga de pollo", 300), ("mayonesa", 120), ("palta", 2)]},
    "Papa a la huancaína": {"cocina": "peruana", "tipo": "entrada", "sensible_calor": True, "porciones_base": 6,
        "descripcion": "Papas cocidas con salsa de ají amarillo, queso y galletas.",
        "items": [("papa", 700), ("ají amarillo", 60), ("queso fresco", 200), ("leche", 200), ("galletas de soda", 6), ("huevo", 3)]},
    "Arroz con pollo peruano": {"cocina": "peruana", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Arroz verde con culantro y pollo guisado.",
        "items": [("arroz", 400), ("pechuga de pollo", 500), ("cilantro", 40), ("ají amarillo", 20), ("cebolla", 1), ("zanahoria", 1), ("aceite", 40)]},
    "Tallarín saltado criollo": {"cocina": "peruana", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Tallarín salteado al wok con carne, verduras y sillao (chifa peruano).",
        "items": [("fideos de huevo", 400), ("lomo de vacuno", 300), ("cebolla", 1), ("tomate", 2), ("sillao", 40), ("cebollín", 30)]},
    "Suspiro limeño": {"cocina": "peruana", "tipo": "postre", "sensible_calor": True, "porciones_base": 6,
        "descripcion": "Manjar de leche condensada con merengue al oporto.",
        "items": [("leche condensada", 400), ("leche", 200), ("huevo", 4), ("azúcar", 150), ("canela", 5)]},
    "Chicha morada": {"cocina": "peruana", "tipo": "bebida", "sensible_calor": False, "porciones_base": 6,
        "descripcion": "Refresco de maíz morado hervido con piña, limón y canela.",
        "items": [("maíz morado", 300), ("piña", 300), ("limón", 4), ("azúcar", 150), ("canela", 8)]},
    "Papa rellena": {"cocina": "peruana", "tipo": "entrada", "sensible_calor": False, "porciones_base": 6,
        "descripcion": "Masa de papa rellena de carne, cebolla, huevo y aceituna, frita.",
        "items": [("papa", 800), ("carne molida", 300), ("cebolla", 2), ("huevo", 3), ("aceitunas", 6), ("ají amarillo", 20), ("aceite", 200)]},

    # ===================== COCINA CHINA / CHIFA =====================
    "Arroz chaufa": {"cocina": "china", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Arroz frito al wok con huevo, pollo, cebollín y sillao.",
        "items": [("arroz", 400), ("huevo", 3), ("pechuga de pollo", 300), ("cebollín", 40), ("salsa de soya", 40), ("aceite", 50), ("jengibre", 10)]},
    "Wantán frito": {"cocina": "china", "tipo": "entrada", "sensible_calor": False, "porciones_base": 6,
        "descripcion": "Wantán relleno de cerdo, fritos y crujientes, con salsa agridulce.",
        "items": [("masa wantán", 24), ("cerdo", 300), ("cebollín", 20), ("jengibre", 10), ("aceite", 300), ("ketchup", 80)]},
    "Chapsui de verduras": {"cocina": "china", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Salteado de verduras al wok (vegano) con brotes de soya y tamari.",
        "items": [("repollo", 300), ("brotes de soya", 200), ("zanahoria", 2), ("pimiento", 1), ("champiñón", 150), ("tamari", 40), ("aceite", 40), ("jengibre", 10)]},
    "Pollo con maní": {"cocina": "china", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Pollo salteado con maní, pimiento y salsa de soya (kung pao suave).",
        "items": [("pechuga de pollo", 500), ("maní", 120), ("pimiento", 2), ("cebollín", 30), ("salsa de soya", 40), ("aceite de sésamo", 15), ("jengibre", 10)]},
    "Tallarín saltado chino": {"cocina": "china", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Fideos de huevo salteados con cerdo, verduras y salsa de ostras.",
        "items": [("fideos de huevo", 400), ("cerdo", 300), ("repollo", 200), ("zanahoria", 1), ("salsa de ostras", 40), ("sillao", 20), ("aceite", 40)]},
    "Cerdo agridulce": {"cocina": "china", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Cerdo apanado con salsa agridulce de piña y pimiento.",
        "items": [("cerdo", 500), ("piña", 200), ("pimiento", 2), ("ketchup", 100), ("vinagre de arroz", 40), ("azúcar", 60), ("harina", 80), ("aceite", 300)]},
    "Rollitos primavera": {"cocina": "china", "tipo": "entrada", "sensible_calor": False, "porciones_base": 6,
        "descripcion": "Rollitos crujientes de verdura y brotes de soya.",
        "items": [("masa wantán", 18), ("repollo", 200), ("brotes de soya", 150), ("zanahoria", 2), ("cebollín", 20), ("aceite", 300)]},
    "Sopa wantán": {"cocina": "china", "tipo": "entrada", "sensible_calor": False, "porciones_base": 6,
        "descripcion": "Caldo con wantanes rellenos de cerdo, cebollín y jengibre.",
        "items": [("masa wantán", 24), ("cerdo", 250), ("cebollín", 30), ("jengibre", 15), ("salsa de soya", 30), ("champiñón", 100)]},
    "Chaufa de camarones": {"cocina": "china", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Arroz frito al wok con camarones, huevo y cebollín.",
        "items": [("arroz", 400), ("camarón", 300), ("huevo", 3), ("cebollín", 40), ("salsa de soya", 40), ("aceite de sésamo", 15), ("jengibre", 10)]},
    "Pollo con verduras al wok": {"cocina": "china", "tipo": "fondo", "sensible_calor": False, "porciones_base": 4,
        "descripcion": "Pollo salteado con brócoli, pimiento y salsa de ostras (sin gluten con tamari).",
        "items": [("pechuga de pollo", 500), ("pimiento", 2), ("champiñón", 150), ("brotes de soya", 150), ("salsa de ostras", 40), ("jengibre", 10), ("aceite", 40)]},
}


# ── Derivaciones (para alérgenos, nutrición, restricciones y reglas de clima) ──────────────────────
def alergenos_de(nombre: str) -> set[str]:
    """Alérgenos presentes en una receta (unión de los de sus ingredientes)."""
    r = RECETAS.get(nombre)
    if not r:
        return set()
    out: set[str] = set()
    for ing, _ in r["items"]:
        out |= INGREDIENTES.get(ing, {}).get("alergenos", set())
    return out


def recetas_por_cocina(cocina: str) -> list[str]:
    """Nombres de recetas de una cocina ('chilena'|'peruana'|'china')."""
    c = (cocina or "").strip().lower()
    return [n for n, r in RECETAS.items() if r["cocina"] == c]


def resumen() -> dict:
    """Conteos para verificación/tests (nº de ingredientes y recetas por cocina)."""
    por_cocina: dict[str, int] = {}
    for r in RECETAS.values():
        por_cocina[r["cocina"]] = por_cocina.get(r["cocina"], 0) + 1
    return {"ingredientes": len(INGREDIENTES), "recetas": len(RECETAS), "por_cocina": por_cocina}
