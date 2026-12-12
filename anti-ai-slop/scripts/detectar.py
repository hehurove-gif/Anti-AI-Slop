#!/usr/bin/env python3
"""Busca señales de AI slop en sitios web y comprueba las cifras contra los hechos del cliente.

Uso: python detectar.py <archivo_o_carpeta> [--hechos hechos.md]

Con --hechos, toda cifra o testimonio que no esté en ese archivo es P0.

Gravedad:  P0 falso o roto · P1 decisión por defecto visible · P2 pulido
Salida:    0 sin P0 ni P1 · 1 hay P0 o P1 · 2 error de uso o nada que revisar
Ignorar:   comentario «slop-ok: id-de-regla» en la misma línea o en la anterior.

Es una heurística: cada aviso hay que revisarlo a mano."""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revisiones  # noqa: E402

EXT = {".html", ".htm", ".css", ".scss", ".jsx", ".tsx", ".js", ".ts", ".vue", ".svelte", ".astro", ".md", ".mdx"}
ESTILO = {".css", ".scss"}
CODIGO = {".js", ".ts", ".jsx", ".tsx"}
SKIP = {"node_modules", "dist", "build", "out", ".git", ".next", ".astro", ".svelte-kit", ".nuxt", "vendor", "coverage"}
# Documentación del repo, no contenido del sitio.
SKIP_NOMBRES = {"readme.md", "changelog.md", "contributing.md", "license.md", "claude.md", "agents.md", "design.md", "hechos.md"}

# (id, gravedad, nombre, patrón). Se aplican al código fuente sin comentarios.
REGLAS_CODIGO = [
    ("cursiva-titular", "P1", "Palabra en cursiva en titular",
     r"<h[1-3]\b[^>]*>(?:(?!</h[1-3]>)[\s\S]){0,300}?(<em\b|<i\b(?![^>]*(?:icon|fa-))|\bitalic\b)"),
    ("instrument-serif", "P1", "Instrument Serif", r"Instrument[ +_-]?Serif"),
    ("borde-izquierdo", "P2", "Borde izquierdo de color", r"border-left\s*:\s*[2-9]px|\bborder-l-[248]\b"),
    ("punto-parpadeante", "P2", "Punto parpadeante", r"animate-(ping|pulse)|@keyframes\s+(blink|pulse|ping)"),
    ("flecha", "P2", "Flecha en botón o enlace", r"<(a|button)\b[^\n]*(→|&rarr;|ArrowRight)"),
    ("antetitulo", "P1", "Antetítulo o píldora en mayúsculas",
     r"eyebrow|kicker|overline|\buppercase\b[^\"'\n]*\btracking-|\btracking-[^\"'\n]*\buppercase\b"),
    ("numeracion", "P2", "Numeración de sección", r">\s*0[1-9]\s*[/.—-]?\s*<"),
    ("fondo-crema", "P1", "Fondo crema", r"#(F4F1EA|FAF7F2|FAF9F6|F5F0E8|FDFBF7|F5F5DC|FFFDD0)\b"),
    ("degradado", "P1", "Degradado morado o azul",
     r"from-(purple|violet|indigo)-\d+|linear-gradient\([^)]*#(667eea|764ba2|8b5cf6|6366f1)"),
    ("texto-degradado", "P1", "Texto con degradado", r"bg-clip-text|background-clip\s*:\s*text"),
    ("blur", "P2", "Glassmorphism", r"backdrop-blur|backdrop-filter"),
    ("tres-columnas", "P2", "Tres columnas iguales", r"grid-cols-3|repeat\(\s*3\s*,\s*1fr\s*\)"),
    ("enlace-vacio", "P0", "Enlace vacío", r"href=[\"']#?[\"']"),
    ("plantilla-inicial", "P0", "Resto de la plantilla del framework",
     r"Create Next App|Vite \+ React|Get started by editing|/(vite|next|vercel)\.svg"),
    ("avatar-relleno", "P1", "Avatar o imagen de relleno",
     r"dicebear|pravatar|boring-?avatars|ui-avatars|randomuser\.me|placehold(er)?\.(co|com)|placekitten|picsum\.photos"),
    ("firma-generador", "P1", "Firma del generador", r"lovable-tagger|gpteng\.co|gptengineer|content=[\"']v0\.dev"),
    ("inter", "P2", "Inter como primera fuente", r"font-family\s*:\s*[\"']?Inter\b|family=Inter\b|\bInter\(\{"),
    ("elevacion-hover", "P2", "La tarjeta se levanta al pasar el cursor",
     r"hover:-translate-y-|\.card[\w-]*:hover\s*\{[^}]*translateY\(-"),
    ("fade-scroll", "P2", "Aparición al hacer scroll en serie", r"data-aos=|whileInView"),
]

_EMOJI = "[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2728]"
REGLAS_CODIGO.append(("emoji-icono", "P1", "Emoji usado como icono",
                      rf"<(h[1-4]|li|button|a)\b[^>]*>\s*(<span[^>]*>\s*)?(?![★☆✓✔])({_EMOJI})"))

# Se aplican solo al texto que ve el visitante.
REGLAS_TEXTO = [
    ("placeholder", "P0", "Placeholder sin reemplazar",
     r"lorem ipsum|your company|tu empresa aqu[ií]|\[PENDIENTE|\bAcme( Inc)?\b|\bJohn Doe\b|\b(tu|your)?@?(ejemplo|example)\.com\b"),
    ("error-vago", "P1", "Error que no dice qué pasó ni qué hacer",
     r"\balgo (sali[oó]|fue) mal\b|\bocurri[oó] un error\b|\b(ups|oops)!|\bsomething went wrong\b"),
    ("muletilla", "P1", "Muletilla de redacción",
     r"\bcabe (destacar|mencionar|señalar)\b|\ben definitiva\b|\bes importante (destacar|mencionar)\b|\bsin lugar a dudas\b"),
    ("marketing", "P1", "Frase de marketing genérica",
     r"\b(potencia|impulsa|transforma|eleva|revoluciona) (tu|su)\b|\bal siguiente nivel\b|\bsoluci[oó]n integral\b|"
     r"\bsin (fricciones|complicaciones)\b|\bdesbloquea\b|\b(unleash|elevate|supercharge|seamless(ly)?)\b"),
    ("apertura-ia", "P1", "Apertura o gancho de IA",
     r"\ben el mundo (actual|digital)\b|\bhoy en d[ií]a\b|\blo que (casi )?nadie te (dice|cuenta)\b|"
     r"\bya sea que\b|\bdescubre c[oó]mo\b"),
    ("no-es-x", "P1", "Fórmula «No es X, es Y»",
     r"\bno (es|se trata de) (solo |sólo )?[^.;\n]{2,40}[,.;] ?(es|sino|se trata de)\b"),
    ("triada", "P2", "Tríada de una palabra", r"(?<![\w,])(?:[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+\. ){2}[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+\."),
    ("boton-vago", "P2", "Botón o enlace vago", r"^\s*(saber más|ver más|empezar|comenzar|descubre más|learn more|get started)\s*$"),
    ("puntos-medios", "P2", "Puntos medios entre palabras", r"\w[ \t]*(·|&middot;|•)[ \t]*\w"),
    ("relleno-real", "P2", "Relleno «real» o «de verdad»",
     r"\b(resultados?|soluciones|clientes?|impacto|experiencias?) (reales?|de verdad)\b"),
]


# Señales de estilo que, acumuladas, hacen que una página se lea como plantilla.
DISENO = {"cursiva-titular", "instrument-serif", "borde-izquierdo", "punto-parpadeante", "flecha", "antetitulo",
          "numeracion", "fondo-crema", "degradado", "texto-degradado", "blur", "tres-columnas", "puntos-medios",
          "inter", "elevacion-hover", "fade-scroll", "emoji-icono"}


def _blanquear(patron, texto, flags=0):
    """Sustituye las coincidencias por espacios sin mover los números de línea."""
    return re.sub(patron, lambda m: re.sub(r"[^\n]", " ", m.group()), texto, flags=flags)


def sin_comentarios(texto):
    texto = _blanquear(r"<!--[\s\S]*?-->|/\*[\s\S]*?\*/", texto)
    return _blanquear(r"(?m)^[ \t]*//.*$", texto)


def texto_visible(limpio, ext):
    """Aproxima lo que ve el visitante. Recibe el código ya sin comentarios."""
    if ext in ESTILO:
        return ""
    t = _blanquear(r"<(script|style)\b[^>]*>[\s\S]*?</\1>", limpio, re.IGNORECASE)
    if ext in CODIGO:
        # Solo nodos de texto JSX y cadenas con espacios: el resto es código.
        fuera = [" " if c != "\n" else "\n" for c in t]
        for m in re.finditer(r">([^<>{}=;]+)<|([\"'`])((?:(?!\2)[^\n\\])*\s(?:(?!\2)[^\n\\])*)\2", t):
            g = 1 if m.group(1) is not None else 3
            fuera[m.start(g):m.end(g)] = list(m.group(g))
        return "".join(fuera)
    return _blanquear(r"</?[A-Za-z!][^<>]*>", t)


def _linea(texto, pos):
    return texto.count("\n", 0, pos) + 1


def ignorado(lineas, n, regla):
    for linea in lineas[max(0, n - 2):n]:
        m = re.search(r"slop-ok:\s*([\w, -]+)", linea)
        if m and regla in re.split(r"[,\s]+", m.group(1)):
            return True
    return False


# Afirmaciones que el cliente tiene que poder respaldar.
_NUM = r"\d+(?:[.,\u00a0]\d{3})*(?:[.,]\d+)?"
_UNIDADES = (r"clientes|alumnos|estudiantes|usuarios|proyectos|empresas|negocios|a[ñn]os|sesiones|casos|"
             r"jugadores|torneos|pacientes|pedidos|descargas|clients|users|customers|projects|years")
CIFRAS = [
    ("dinero", rf"\$\s?({_NUM})(\s?(?:mil|k)\b)?"),
    ("porcentaje", rf"({_NUM})\s?%(?=\s+[^\W\d_]{{2}})"),
    ("cantidad", rf"\+\s?({_NUM})(\s?(?:mil|k)\b)?(?=\s+(?:{_UNIDADES}))|"
                 rf"\b({_NUM})(\s?(?:mil|k)\b)?\s?\+?\s+(?:de\s+)?({_UNIDADES})\b"),
    ("cantidad", rf"\bm[aá]s de ({_NUM})(\s?(?:mil|k)\b)?"),
    ("calificacion", r"\b([0-5][.,]\d)\s?(?:/\s?5|★|estrellas)"),
    ("desde", r"\b(?:desde|fundad[oa]s? en|since)\s+((?:19|20)\d\d)\b"),
]


def valor(numero, sufijo=""):
    """Normaliza «10 mil», «10k» y «10,000» a 10000."""
    n = numero.replace("\u00a0", "")
    n = re.sub(r"[.,](?=\d{3}(?!\d))", "", n).replace(",", ".")
    return float(n) * (1000 if (sufijo or "").strip().lower() in ("mil", "k") else 1)


def _plano(texto):
    return " ".join(re.sub(r"[^\w\s]", " ", texto.lower()).split())


def cifras_de(texto):
    """[(posición, tipo, valor, fragmento)] de las cifras que afirma un texto."""
    out, vistos = [], set()
    for tipo, patron in CIFRAS:
        for m in re.finditer(patron, texto, re.IGNORECASE):
            grupos = list(m.groups())
            i = next(i for i, g in enumerate(grupos) if g and g[0].isdigit())
            sufijo = grupos[i + 1] if i + 1 < len(grupos) and tipo != "calificacion" else ""
            if m.start(i + 1) in vistos:
                continue
            vistos.add(m.start(i + 1))
            out.append((m.start(), tipo, valor(grupos[i], sufijo), m.group().strip()))
    return out


def respaldada(tipo, v, fragmento, hechos):
    """La cifra debe aparecer en una línea de hechos que hable de lo mismo."""
    unidad = re.search(rf"({_UNIDADES})", fragmento, re.IGNORECASE)
    for linea in hechos.split("\n"):
        if unidad and unidad.group(1).lower()[:4] not in linea.lower():
            continue
        if tipo == "dinero" and not re.search(r"\$|peso|mxn|usd|precio|cuesta", linea, re.IGNORECASE):
            continue
        if tipo == "porcentaje" and not re.search(r"%|por ciento", linea, re.IGNORECASE):
            continue
        for m in re.finditer(rf"({_NUM})(\s?(?:mil|k)\b)?", linea, re.IGNORECASE):
            if valor(m.group(1), m.group(2)) == v:
                return True
    return False


def revisar_hechos(texto, ext, hechos=None):
    """Cifras y citas sin respaldo. Sin archivo de hechos solo las señala."""
    limpio = sin_comentarios(texto)
    visible = texto_visible(limpio, ext)
    grav = "P1" if hechos is None else "P0"
    motivo = "por verificar" if hechos is None else "que no está en hechos"
    hechos_utiles = None if hechos is None else _blanquear(r"<!--[\s\S]*?-->", hechos)
    out = []
    for pos, tipo, v, frag in cifras_de(visible):
        if hechos is None or not respaldada(tipo, v, frag, hechos_utiles):
            out.append((_linea(visible, pos), grav, "cifra", f"Cifra {motivo}: «{frag}»"))
    for m in re.finditer(r"<blockquote\b[^>]*>([\s\S]*?)</blockquote>", limpio, re.IGNORECASE):
        cita = _plano(re.sub(r"<(cite|footer)\b[\s\S]*?</\1>|<[^>]+>", " ", m.group(1)))
        if cita and (hechos is None or cita not in _plano(hechos_utiles)):
            out.append((_linea(limpio, m.start()), grav, "testimonio", f"Testimonio {motivo}"))
    for m in re.finditer(r"★{5}|(<Star\b[^>]*/>\s*){5}", limpio):
        if hechos is None or "★" not in hechos_utiles and not re.search(r"estrellas|calificaci", hechos_utiles, re.IGNORECASE):
            out.append((_linea(limpio, m.start()), grav, "estrellas", f"Cinco estrellas {motivo}"))
    lineas = texto.split("\n")
    return sorted(h for h in set(out) if not ignorado(lineas, h[0], h[2]))


INFLADAS = (r"\b(crucial|fundamental|primordial|innovador[a]?|revolucionari[oa]|de vanguardia|hol[ií]stic[oa]|"
            r"robust[oa]|sinergia|ecosistema|paradigma|potenciar|empoderar?|inigualable|sin precedentes)\b")


def revisar_espanol(visible):
    """Señales que solo aplican si el texto está en español."""
    if len(re.findall(r"\b(el|la|los|las|que|para|con|una?|tu|su|de)\b", visible, re.IGNORECASE)) < 3:
        return
    for m in re.finditer(r"[^.!?¿\n<>]*\?", visible):
        frase = m.group().strip()
        anterior = visible[max(0, m.start() - 200):m.start()]
        abre = anterior.rfind("¿") > max(anterior.rfind("?"), anterior.rfind("."))
        if " " in frase and not abre and re.match(r"(?i)(qu[eé]|c[oó]mo|cu[aá]ndo|d[oó]nde|cu[aá]nto|por qu[eé]|listo|necesitas|quieres|tienes|buscas)\b", frase):
            yield (_linea(visible, m.start()), "P1", "sin-signo-apertura", f"Falta «¿»: {frase[:40]}")
    palabras = [m for m in re.finditer(INFLADAS, visible, re.IGNORECASE)]
    if len(palabras) >= 3:
        lista = ", ".join(sorted({m.group().lower() for m in palabras}))
        yield (_linea(visible, palabras[0].start()), "P2", "vocabulario", f"Vocabulario inflado: {lista}")
    m = re.search(r"<h[1-3][^>]*>\s*(?:[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?: (?:de|y|para|en|la|el))* ){2,}[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+\s*</h", visible)
    if m:
        yield (_linea(visible, m.start()), "P2", "mayusculas", "Mayúsculas a la inglesa en un título")


def revisar(texto, ext):
    """Devuelve [(línea, gravedad, id, nombre)] para un archivo."""
    lineas = texto.split("\n")
    limpio = sin_comentarios(texto)
    visible = texto_visible(limpio, ext)
    halladas = set()
    for reglas, fuente in ((REGLAS_CODIGO, "" if ext in {".md", ".mdx"} else limpio), (REGLAS_TEXTO, visible)):
        for regla, grav, nombre, patron in reglas:
            for m in re.finditer(patron, fuente, re.IGNORECASE | re.MULTILINE if regla != "triada" else 0):
                # En los titulares la señal está al final de la coincidencia.
                pos = m.start(1) if regla == "cursiva-titular" else m.start()
                halladas.add((_linea(fuente, pos), grav, regla, nombre))
    rayas = [m.start() for m in re.finditer("—", visible)]
    if len(rayas) >= 3:
        halladas.add((_linea(visible, rayas[0]), "P2", "raya-larga", f"Raya larga como muletilla ({len(rayas)})"))
    # Los títulos se revisan sobre el código, que conserva las etiquetas.
    halladas.update(h for h in revisar_espanol(visible) if h[2] != "mayusculas")
    if ext not in {".md", ".mdx"}:
        halladas.update(h for h in revisar_espanol(limpio) if h[2] == "mayusculas")
        halladas.update(revisiones.revisar_contraste(limpio))
        if ext not in ESTILO:
            halladas.update(revisiones.revisar_elementos(limpio))
            halladas.update(revisiones.revisar_documento(limpio))
    return sorted(h for h in halladas if not ignorado(lineas, h[0], h[2]))


def archivos(ruta):
    if ruta.is_file():
        return [ruta]
    return [p for p in sorted(ruta.rglob("*"))
            if p.is_file() and p.suffix.lower() in EXT and p.name.lower() not in SKIP_NOMBRES
            and not p.name.endswith((".min.js", ".min.css")) and not SKIP & set(p.relative_to(ruta).parts)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ruta", type=Path)
    ap.add_argument("--hechos", type=Path, help="datos confirmados por el cliente (ver plantillas/hechos.md)")
    ap.add_argument("--json", action="store_true", help="salida para otros programas")
    args = ap.parse_args(argv)
    if args.hechos and not args.hechos.is_file():
        print(f"No existe el archivo de hechos: {args.hechos}", file=sys.stderr)
        return 2
    hechos = args.hechos.read_text(encoding="utf-8") if args.hechos else None
    lista = archivos(args.ruta) if args.ruta.exists() else []
    if args.hechos:
        lista = [f for f in lista if f.resolve() != args.hechos.resolve()]
    if not lista:
        print(f"Nada que revisar en {args.ruta}", file=sys.stderr)
        return 2
    hallazgos, fuentes = [], []
    for f in lista:
        texto = f.read_text(encoding="utf-8", errors="ignore")
        ext = f.suffix.lower()
        if ext not in {".md", ".mdx"}:
            fuentes.append((str(f), sin_comentarios(texto)))
        for n, g, regla, nombre in revisar(texto, ext) + revisar_hechos(texto, ext, hechos):
            hallazgos.append((g, str(f), n, regla, nombre))
    for f, n, g, regla, nombre in revisiones.revisar_proyecto(fuentes):
        if not ignorado(Path(f).read_text(encoding="utf-8", errors="ignore").split("\n"), n, regla):
            hallazgos.append((g, f, n, regla, nombre))
    cuenta = {g: sum(h[0] == g for h in hallazgos) for g in ("P0", "P1", "P2")}
    plantillas = sorted(f for f in {h[1] for h in hallazgos}
                        if len({h[3] for h in hallazgos if h[1] == f and h[3] in DISENO}) >= 5)
    if args.json:
        claves = ("gravedad", "archivo", "linea", "regla", "mensaje")
        print(json.dumps({"archivos": len(lista), "cuenta": cuenta, "se_lee_como_plantilla": plantillas,
                          "hallazgos": [dict(zip(claves, h)) for h in sorted(hallazgos)]}, ensure_ascii=False, indent=2))
    else:
        for g, f, n, regla, nombre in sorted(hallazgos):
            print(f"{g}  {f}:{n}  {nombre}  [{regla}]")
        for f in plantillas:
            print(f"\n{f}: cinco o más señales de diseño distintas, se lee como plantilla.")
        print(f"\nArchivos: {len(lista)} · " + " · ".join(f"{g}: {n}" for g, n in cuenta.items()))
    return 1 if cuenta["P0"] or cuenta["P1"] else 0


if __name__ == "__main__":
    sys.exit(main())
