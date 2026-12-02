# --8<-- encabezado-grupo
# Archivo: tools/aplicar_encabezados.py
# Objetivo: Inserta/actualiza el encabezado de grupo en los archivos del repo (idempotente).
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261110 1746
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""Inserta/actualiza el encabezado de grupo en los archivos del repo (idempotente).

Si el archivo ya tiene el encabezado (al inicio), conserva la fecha de Creación y
solo refresca la de Última modificación. Ver CONVENCIONES.md para el formato.

La detección y el borrado están anclados al INICIO del archivo (tras un posible
shebang): así el script puede procesarse a sí mismo y a CONVENCIONES.md aunque su
cuerpo mencione los centinelas como texto.

Uso:
    python tools/aplicar_encabezados.py           # aplica/actualiza
    python tools/aplicar_encabezados.py --check            # sale !=0 si falta un campo en algún archivo
    python tools/aplicar_encabezados.py --check --staged   # solo lo que se va a commitear (pre-commit)
"""
from __future__ import annotations

import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

GRUPO = "Fabio Durán - Gustavo Reyes - Ezequiel Muñoz"
PROYECTO = 'Trabajo Final Curso 2 — "Catering Sabores de Chile".'
AHORA = datetime.now().strftime("%Y%m%d %H%M")
RAIZ = Path(__file__).resolve().parent.parent

HASH_EXT = {".py", ".toml", ".txt", ".sh", ".ps1", ".cfg", ".ini"}
MARKUP_EXT = {".md", ".html", ".htm"}
HASH_FILES = {".gitignore", ".env.example", ".dockerignore"}

EXCLUIR_EXT = {".json", ".lock", ".bru", ".woff2", ".png", ".jpg", ".svg", ".ipynb"}
EXCLUIR_NOMBRE = {"uv.lock", ".python-version"}
EXCLUIR_DIR = {".git", ".venv", "__pycache__", ".langgraph_api", ".ipynb_checkpoints", ".pytest_cache"}

# Alcance del encabezado (reglas §4.1): lo que NO lo lleva, y por qué.
CAMPOS = ("Archivo:", "Objetivo:", "Proyecto:", "Grupo del curso:", "Creación:", "Última modificación:")
EXENTOS_PREFIJO = (
    "data/catering/recetas/",   # corpus del RAG, se regenera de src/catalogo/datos.py
    "docs/referencias/",        # lo genera scripts/referencias_cruzadas.py
)
EXENTOS_EXACTOS = {
    "CLAUDE.md",                # puntero de una línea a AGENTS.md
    "docs/PROPUESTA.txt",       # origen externo: diseño acordado con el grupo
    "CREDENCIALES.txt",         # gitignored, nunca se versiona
    "referencias_cruzadas.toml",  # configuración generada por el plugin de ingeniería
    ".github/pull_request_template.md",  # su contenido es el cuerpo del PR: encabezado en comentario HTML
}


def exento(rel: str) -> bool:
    """Objetivo: decir si un archivo queda fuera del encabezado por el alcance de reglas §4.1.
    Entradas: rel (str) ruta relativa a la raíz, en formato posix.
    Salida: bool — True si NO debe llevar encabezado."""
    if rel in EXENTOS_EXACTOS or rel.startswith(EXENTOS_PREFIJO):
        return True
    # Salidas crudas de comando guardadas como evidencia: son transcripciones, no archivos escritos.
    return rel.startswith("evidencias/") and rel.endswith(".txt")

# Centinelas. En almohadilla (.py, etc.) el encabezado es texto visible.
_TAG = "--8<-- encabezado-grupo"
_TAG_FIN = "--8<-- fin-encabezado-grupo"
INI_HASH, FIN_HASH = f"# {_TAG}", f"# {_TAG_FIN}"
# En markup (.md/.html) el encabezado es un blockquote VISIBLE al renderizar,
# entre centinelas HTML invisibles. (El formato viejo era un comentario HTML oculto.)
INI_MK, FIN_MK = "<!--encabezado-grupo-->", "<!--/encabezado-grupo-->"
INI_MK_VIEJO, FIN_MK_VIEJO = "<!-- --8<-- encabezado-grupo", "--8<-- fin-encabezado-grupo -->"


def _git_creacion(rel: str) -> str | None:
    """Objetivo: fecha de alta del archivo en git (yyyymmdd HHMM).
    Entradas: rel (str) ruta relativa. Salida: str | None si no está versionado."""
    try:
        out = subprocess.run(
            ["git", "-C", str(RAIZ), "log", "--diff-filter=A", "--follow",
             "--format=%ad", "--date=format:%Y%m%d %H%M", "-1", "--", rel],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        return out or None
    except subprocess.CalledProcessError:
        return None


def _git_modificacion(rel: str) -> str | None:
    """Objetivo: fecha del último commit que tocó el archivo (yyyymmdd HHMM).
    Entradas: rel (str) ruta relativa. Salida: str | None si no está versionado.
    Se usa SOLO en `--completar`: para un registro histórico, la verdad sobre cuándo cambió su
    contenido la tiene git, no el reloj de hoy."""
    try:
        out = subprocess.run(
            ["git", "-C", str(RAIZ), "log", "--format=%ad", "--date=format:%Y%m%d %H%M", "-1", "--", rel],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        return out or None
    except subprocess.CalledProcessError:
        return None


def _objetivo(path: Path, ext: str, cuerpo: str) -> str:
    """Objetivo: deducir el "Objetivo" del encabezado (1ª línea del docstring/H1, o genérico).
    Entradas: path (Path), ext (str), cuerpo (str) sin encabezado. Salida: str."""
    if ext == ".py":
        m = re.search(r'"""(.+?)(?:\n|""")', cuerpo, re.S)
        if m:
            return m.group(1).strip()
    if ext in MARKUP_EXT:
        for linea in cuerpo.splitlines():
            s = linea.strip()
            if s.startswith("#"):
                return s.lstrip("# ").strip()
            if s.startswith("<title>"):
                return re.sub(r"</?title>", "", s).strip()
    genericos = {
        ".gitignore": "Archivos y carpetas ignorados por git.",
        ".env.example": "Plantilla de variables de entorno (sin secretos).",
        "pyproject.toml": "Configuración del proyecto y dependencias (uv).",
        "requirements.txt": "Dependencias del proyecto (pip).",
    }
    return genericos.get(path.name, f"{path.name} del proyecto.")


def _construir(rel: str, objetivo: str, creacion: str, markup: bool) -> str:
    """Objetivo: construir el bloque de encabezado (markup=blockquote visible, o hash con #).
    Entradas: rel (str), objetivo (str), creacion (str), markup (bool). Salida: str — el encabezado."""
    if markup:
        # Blockquote visible al renderizar, entre centinelas HTML.
        return "\n".join([
            INI_MK,
            f"> **Archivo:** `{rel}`  ",
            f"> **Objetivo:** {objetivo}  ",
            f"> **Proyecto:** {PROYECTO}  ",
            f"> **Grupo del curso:** {GRUPO}  ",
            f"> **Creación:** {creacion} · **Última modificación:** {AHORA}",
            FIN_MK,
        ])
    campos = [
        f"Archivo: {rel}",
        f"Objetivo: {objetivo}",
        f"Proyecto: {PROYECTO}",
        f"Grupo del curso: {GRUPO}",
        f"Creación: {creacion}",
        f"Última modificación: {AHORA}",
    ]
    return "\n".join([INI_HASH, *[f"# {c}" for c in campos], FIN_HASH])


def _split_shebang(texto: str) -> tuple[str, str]:
    """Objetivo: separar un posible shebang del resto del archivo.
    Entradas: texto (str). Salida: (shebang, resto) — shebang '' si no hay."""
    if texto.startswith("#!"):
        nl = texto.find("\n")
        if nl != -1:
            return texto[: nl + 1], texto[nl + 1:]
    return "", texto


def _tiene_encabezado_inicio(cuerpo: str, markup: bool) -> bool:
    """Objetivo: decir si el cuerpo empieza con el encabezado (formato nuevo o viejo).
    Entradas: cuerpo (str), markup (bool). Salida: bool."""
    c = cuerpo.lstrip("\n")
    if markup:
        return c.startswith(INI_MK) or c.startswith(INI_MK_VIEJO)
    return c.startswith(INI_HASH)


def _quitar_encabezado_inicio(cuerpo: str, markup: bool) -> str:
    """Objetivo: quitar el encabezado del inicio del cuerpo (formato nuevo o viejo).
    Entradas: cuerpo (str), markup (bool). Salida: str — cuerpo sin encabezado."""
    c = cuerpo.lstrip("\n")
    if markup:
        # Quita el encabezado al inicio, en formato nuevo (visible) o viejo (comentario).
        for ini, fin in ((INI_MK, FIN_MK), (INI_MK_VIEJO, FIN_MK_VIEJO)):
            if c.startswith(ini):
                idx = c.find(fin)
                if idx != -1:
                    return c[idx + len(fin):].lstrip("\n")
        return cuerpo
    if not c.startswith(INI_HASH):
        return cuerpo
    idx = c.find(FIN_HASH)
    if idx == -1:
        return cuerpo
    return c[idx + len(FIN_HASH):].lstrip("\n")


def _creacion_previa(texto: str) -> str | None:
    """Objetivo: recuperar la fecha de Creación ya presente en un encabezado.
    Entradas: texto (str). Salida: str (yyyymmdd HHMM) | None."""
    m = re.search(r"Creaci[oó]n:\s*\**\s*(\d{8} \d{4})", texto)
    return m.group(1) if m else None


def _header_hash_lines(rel: str, objetivo: str, creacion: str) -> list[str]:
    """Objetivo: construir las líneas `#` del encabezado (para archivos con frontmatter YAML).
    Entradas: rel, objetivo, creacion (str). Salida: list[str] — líneas del encabezado."""
    campos = [
        f"Archivo: {rel}",
        f"Objetivo: {objetivo}",
        f"Proyecto: {PROYECTO}",
        f"Grupo del curso: {GRUPO}",
        f"Creación: {creacion}",
        f"Última modificación: {AHORA}",
    ]
    return [INI_HASH, *[f"# {c}" for c in campos], FIN_HASH]


def _frontmatter(cuerpo: str) -> tuple[list[str], str] | None:
    """Objetivo: detectar frontmatter YAML al inicio (--- … ---).
    Entradas: cuerpo (str). Salida: (líneas internas, resto) | None si no hay frontmatter."""
    c = cuerpo.lstrip("\n")
    lines = c.split("\n")
    if not lines or lines[0].strip() != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], "\n".join(lines[i + 1:])
    return None


def _strip_header_inner(inner: list[str]) -> list[str]:
    """Objetivo: quitar el encabezado `#` de dentro de un frontmatter YAML.
    Entradas: inner (list[str]) líneas del frontmatter. Salida: list[str] sin el encabezado."""
    out, skip = [], False
    for ln in inner:
        if ln.strip() == INI_HASH:
            skip = True
            continue
        if skip and ln.strip() == FIN_HASH:
            skip = False
            continue
        if not skip:
            out.append(ln)
    return out


def _tiene_encabezado(cuerpo: str, markup: bool) -> bool:
    """Objetivo: decir si hay encabezado al inicio o dentro del frontmatter.
    Entradas: cuerpo (str), markup (bool). Salida: bool."""
    if _tiene_encabezado_inicio(cuerpo, markup):
        return True
    fm = _frontmatter(cuerpo)
    return fm is not None and any(ln.strip() == INI_HASH for ln in fm[0])


HOY = datetime.now().strftime("%Y%m%d")


def fecha_al_dia(path: Path) -> bool:
    """Objetivo: decir si `Última modificación` del encabezado es de HOY.

    Existe porque el chequeo de §4.1 verifica que los 6 campos **estén**, no que la fecha sea
    cierta — y esa fecha se escribe a mano, así que se queda vieja sola. Pasó: nueve archivos
    editados el 2026-12-02 declaraban el 2026-11-28 o el 01. Un encabezado que miente sobre su
    propia fecha es peor que no tenerlo, porque invita a confiar en él.

    Se aplica **solo a lo staged** (modo `--staged`, el del hook `pre-commit`): si el archivo está
    en el commit, se está modificando hoy.

    Entradas: path (Path). Salida: bool — True si está al día o si no se puede saber."""
    try:
        cabecera = "".join(path.read_text(encoding="utf-8").splitlines(keepends=True)[:14])
    except Exception:  # noqa: BLE001 - binarios u otros ilegibles: no se juzga
        return True
    i = cabecera.find("Última modificación:")
    if i < 0:
        return True          # la ausencia del campo ya la reporta el chequeo de los 6 campos
    # Se acepta cualquier formato que empiece con la fecha de hoy ('20261202', '20261202 1430'…).
    resto = cabecera[i + len("Última modificación:"):].lstrip(" *:")
    return resto[:8] == HOY


def procesar(path: Path, check: bool) -> bool:
    """Objetivo: insertar/actualizar el encabezado de un archivo (o verificarlo con check).
    Entradas: path (Path), check (bool) solo verifica si True.
    Salida: bool — en check, True si tiene encabezado; al aplicar, True."""
    rel = path.relative_to(RAIZ).as_posix()
    ext = path.suffix.lower()
    markup = ext in MARKUP_EXT
    texto = path.read_text(encoding="utf-8")
    # BOM: los .ps1 lo necesitan para que Windows PowerShell 5.1 lea bien las tildes.
    # Se quita para analizar y se repone al escribir (siempre en .ps1).
    bom = "\ufeff" if (texto.startswith("\ufeff") or ext == ".ps1") else ""
    texto = texto.removeprefix("\ufeff")
    shebang, cuerpo = _split_shebang(texto)
    shebang = bom + shebang

    if check:
        if not _tiene_encabezado(cuerpo, markup):
            return False
        # No basta el bloque: tienen que estar los 6 campos (reglas §4.1).
        cabecera = "".join(cuerpo.splitlines(keepends=True)[:14])
        return all(c in cabecera for c in CAMPOS)

    creacion = _creacion_previa(texto) or _git_creacion(rel) or AHORA
    # Quitar cualquier encabezado previo al inicio (esquema viejo: HTML o hash).
    cuerpo = _quitar_encabezado_inicio(_quitar_encabezado_inicio(cuerpo, True), False)

    fm = _frontmatter(cuerpo)
    if fm is not None:
        # Archivos con frontmatter YAML (p. ej. agentes OpenCode): el encabezado va
        # DENTRO del frontmatter como comentarios `#`, para no romper el `---` inicial.
        inner, resto = fm
        inner = _strip_header_inner(inner)
        desc = next((ln.split(":", 1)[1].strip() for ln in inner if ln.strip().startswith("description:")), None)
        objetivo = desc or _objetivo(path, ext, resto)
        nuevo = "\n".join(["---", *_header_hash_lines(rel, objetivo, creacion), *inner, "---"]) + "\n" + resto
        path.write_text(shebang + nuevo, encoding="utf-8")
        return True

    objetivo = _objetivo(path, ext, cuerpo)
    encabezado = _construir(rel, objetivo, creacion, markup)
    path.write_text(shebang + encabezado + "\n\n" + cuerpo, encoding="utf-8")
    return True


def completar(path: Path) -> list[str] | None:
    """Objetivo: AGREGAR los campos §4.1 que falten, **sin tocar nada de lo que ya está**.

    Existe porque el modo normal (`procesar`) reconstruye el encabezado entero: regenera el
    `Objetivo:` con una heurística y pone `Última modificación:` al reloj de hoy. Para un archivo
    vivo eso está bien; para los **51 registros de bitácora** es destructivo —ya ocurrió dos veces,
    118 y 244 archivos reescritos— porque borra objetivos escritos a mano y falsearía la fecha de
    algo que no cambió.

    Este modo sólo **inserta**, en el orden de §4.1, y **copia tal cual toda línea que no sea uno
    de los 6 campos** (notas, comentarios): no son suyas. La garantía que ofrece, verificable con
    `git diff --numstat`, es que el diff sea **puras inserciones**.

    Las fechas ausentes salen de **git**, no del reloj: `Creación:` del commit que dio de alta el
    archivo y `Última modificación:` del último que lo tocó.

    Entradas: path (Path).
    Salida: list[str] — campos agregados (vacía si no faltaba ninguno), o **None** si falta el
    `Objetivo:` o no hay bloque de encabezado: eso lo escribe una persona, no se inventa."""
    rel = path.relative_to(RAIZ).as_posix()
    markup = path.suffix.lower() in MARKUP_EXT
    texto = path.read_text(encoding="utf-8")
    bom = "\ufeff" if texto.startswith("\ufeff") else ""
    lineas = texto.removeprefix("\ufeff").splitlines(keepends=True)

    ini, fin = (INI_MK, FIN_MK) if markup else (INI_HASH, FIN_HASH)
    try:
        i = next(n for n, ln in enumerate(lineas[:20]) if ln.strip() == ini)
        j = next(n for n, ln in enumerate(lineas[i + 1:i + 20], i + 1) if ln.strip() == fin)
    except StopIteration:
        return None

    bloque = lineas[i + 1:j]
    presentes = {c for c in CAMPOS if any(c in ln for ln in bloque)}
    if len(presentes) == len(CAMPOS):
        return []

    pendientes = [c for c in CAMPOS if c not in presentes]
    if "Objetivo:" in pendientes:
        return None

    # Imitar el estilo del bloque: en markdown, dos espacios al final fuerzan el salto de línea,
    # y el repo los usa a medias. Así la inserción no desentona con sus vecinas.
    cola = "  \n" if markup and any(ln.rstrip("\n").endswith("  ") for ln in bloque) else "\n"

    def linea(campo: str, valor: str) -> str:
        return f"> **{campo}** {valor}{cola}" if markup else f"# {campo} {valor}\n"

    creacion = _creacion_previa(texto) or _git_creacion(rel) or AHORA
    modif = _git_modificacion(rel) or creacion
    valores = {"Archivo:": f"`{rel}`" if markup else rel, "Proyecto:": PROYECTO,
               "Grupo del curso:": GRUPO, "Creación:": creacion, "Última modificación:": modif}
    agregados: list[str] = []

    def emitir(campo: str) -> str:
        """Objetivo: la línea nueva de un campo; junta las dos fechas si faltan las dos, que es
        como las escribe el resto del repo. Entradas: campo (str). Salida: str — la línea."""
        if campo == "Creación:" and markup and "Última modificación:" in pendientes:
            pendientes.remove("Última modificación:")
            agregados.append("Última modificación:")
            return linea("Creación:", f"{creacion} · **Última modificación:** {modif}")
        return linea(campo, valores[campo])

    orden = {c: n for n, c in enumerate(CAMPOS)}
    nuevas: list[int] = []     # posiciones de lo insertado, para no retocar lo ajeno
    salida: list[str] = []
    for ln in bloque:
        etq = next((c for c in CAMPOS if c in ln), None)
        if etq is not None:
            while pendientes and orden[pendientes[0]] < orden[etq]:
                campo = pendientes.pop(0)
                agregados.append(campo)
                nuevas.append(len(salida))
                salida.append(emitir(campo))
        salida.append(ln)        # toda línea existente se copia, campo o no
    while pendientes:
        campo = pendientes.pop(0)
        agregados.append(campo)
        nuevas.append(len(salida))
        salida.append(emitir(campo))

    # La última línea del bloque no lleva el salto forzado, igual que en `_construir`. Sólo se
    # normaliza si es una que ACABAMOS de insertar: retocar una preexistente rompería la garantía.
    if markup and salida and (len(salida) - 1) in nuevas and salida[-1].endswith("  \n"):
        salida[-1] = salida[-1][:-3] + "\n"
    path.write_text(bom + "".join(lineas[:i + 1] + salida + lineas[j:]), encoding="utf-8")
    return agregados


def _notebooks(check: bool) -> list[str]:
    """Objetivo: poner/actualizar el encabezado como 1ª celda Markdown en cada .ipynb.
    Entradas: check (bool). Salida: list[str] — notebooks sin encabezado (en modo check)."""
    import nbformat

    faltan = []
    for path in RAIZ.rglob("*.ipynb"):
        if any(d in path.parts for d in EXCLUIR_DIR):
            continue
        rel = path.relative_to(RAIZ).as_posix()
        nb = nbformat.read(str(path), 4)
        celdas = nb.cells
        tiene = bool(celdas) and celdas[0].cell_type == "markdown" and (
            celdas[0].source.startswith(INI_MK) or celdas[0].source.startswith(INI_MK_VIEJO)
        )
        if check:
            if not tiene:
                faltan.append(rel)
            continue
        creacion = (_creacion_previa(celdas[0].source) if tiene else None) or _git_creacion(rel) or AHORA
        celda = nbformat.v4.new_markdown_cell(_construir(rel, f"Notebook: {path.stem}", creacion, markup=True))
        if tiene:
            celdas[0] = celda
        else:
            celdas.insert(0, celda)
        nbformat.write(nb, str(path))
    return faltan


def _del_repositorio() -> set[Path] | None:
    """Objetivo: los archivos que git considera parte del repositorio —versionados o nuevos sin
    ignorar—, para no exigirle encabezado a lo que `.gitignore` ya excluye. Recorrer el disco a
    secas hacía que `--check` reclamara por material en bruto de `work/`, que nunca se commitea.
    Entradas: ninguna. Salida: set[Path] absolutos, o None si esto no es un repositorio git."""
    r = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                       capture_output=True, text=True, cwd=RAIZ)
    if r.returncode != 0:
        return None            # sin git no se puede saber qué se ignora: se revisa todo
    return {RAIZ / rel for rel in r.stdout.split("\0") if rel}


def iter_archivos():
    """Objetivo: iterar los archivos del repo que admiten encabezado de almohadilla/markup.
    Entradas: ninguna. Salida: generador de Path."""
    del_repo = _del_repositorio()
    for path in sorted(RAIZ.rglob("*")):
        if not path.is_file() or any(d in path.parts for d in EXCLUIR_DIR):
            continue
        if del_repo is not None and path not in del_repo:
            continue
        if path.name in EXCLUIR_NOMBRE or path.suffix.lower() in EXCLUIR_EXT:
            continue
        if path.suffix.lower() in HASH_EXT or path.suffix.lower() in MARKUP_EXT or path.name in HASH_FILES:
            yield path


def _staged() -> list[Path]:
    """Objetivo: archivos agregados o modificados en el índice, que son los que se van a commitear.
    Entradas: ninguna. Salida: list[Path] — rutas absolutas existentes y no excluidas."""
    salida = subprocess.run(["git", "diff", "--cached", "--name-only", "--diff-filter=AM"],
                            capture_output=True, text=True, cwd=RAIZ).stdout.split("\n")
    out = []
    for rel in (r.strip() for r in salida if r.strip()):
        path = RAIZ / rel
        if not path.is_file() or any(d in path.parts for d in EXCLUIR_DIR):
            continue
        if path.name in EXCLUIR_NOMBRE or path.suffix.lower() in EXCLUIR_EXT:
            continue
        if path.suffix.lower() not in (HASH_EXT | MARKUP_EXT) and path.name not in HASH_FILES:
            continue
        out.append(path)
    return out


def main() -> int:
    """Objetivo: aplicar/actualizar (o verificar con --check) el encabezado en todo el repo.
    Entradas: argv (--check opcional). Salida: int — código de salida (0 ok)."""
    argv = sys.argv[1:]
    check = "--check" in argv
    solo_staged = "--staged" in argv
    completar_modo = "--completar" in argv
    if solo_staged and not check:
        print("--staged solo tiene sentido con --check")
        return 2
    if completar_modo and check:
        print("--completar y --check son excluyentes")
        return 2

    if completar_modo:
        tocados, a_mano = [], []
        for path in iter_archivos():
            rel = path.relative_to(RAIZ).as_posix()
            if exento(rel) or procesar(path, True):
                continue
            agregados = completar(path)
            if agregados is None:
                a_mano.append(rel)
            elif agregados:
                tocados.append((rel, agregados))
        for rel, agregados in tocados:
            print(f"  + {rel}: {', '.join(agregados)}")
        print(f"\nCompletados {len(tocados)} archivos, SIN tocar ninguna línea existente.")
        print("Compruébalo con:  git diff --numstat   (la columna de borradas debe ser 0)")
        if a_mano:
            print("\nRequieren mano humana (falta el Objetivo o el bloque; no se inventa):",
                  *a_mano, sep="\n  ")
        return 0
    objetivo = _staged() if solo_staged else list(iter_archivos())
    faltan, n, viejos = [], 0, []
    for path in objetivo:
        rel = path.relative_to(RAIZ).as_posix()
        if exento(rel):
            continue
        ok = procesar(path, check)
        n += 1
        if check and not ok:
            faltan.append(rel)
        elif check and solo_staged and not fecha_al_dia(path):
            viejos.append(rel)
    if not solo_staged:
        faltan += _notebooks(check)

    if check:
        if faltan:
            print("Encabezado ausente o incompleto (reglas §4.1 pide 6 campos):", *faltan, sep="\n  ")
            print("\n  Arréglalo con:  uv run python tools/aplicar_encabezados.py")
            return 1
        if viejos:
            print(f"`Última modificación` no dice hoy ({HOY}) en archivos de este commit:",
                  *viejos, sep="\n  ")
            print("\n  Actualiza esa línea a mano en cada uno. Un encabezado que miente sobre su\n"
                  "  propia fecha es peor que no tenerlo.")
            return 1
        print(f"OK · {n} archivos con los 6 campos del encabezado"
              f"{' (solo lo staged)' if solo_staged else ''}.")
        return 0
    print(f"Encabezado aplicado/actualizado en {n} archivos (+ notebooks). Modificación: {AHORA}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
