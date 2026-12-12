"""Revisiones que necesitan ver una página o el proyecto completo: contraste,
accesibilidad, metadatos y adaptación a móvil. Las usa detectar.py."""
import re

_HEX = r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b"


def _rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def contraste(a, b):
    """Razón de contraste WCAG 2.x entre dos colores hexadecimales."""
    def lum(h):
        c = [v / 255 for v in _rgb(h)]
        c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    alto, bajo = sorted((lum(a), lum(b)), reverse=True)
    return (alto + 0.05) / (bajo + 0.05)


def _linea(texto, pos):
    return texto.count("\n", 0, pos) + 1


def revisar_contraste(limpio):
    """Solo reglas que fijan texto y fondo sólidos a la vez: ahí no hay duda."""
    for m in re.finditer(r"\{([^{}]*)\}", limpio):
        cuerpo = m.group(1)
        texto = re.search(rf"(?<![-\w])color\s*:\s*({_HEX})\s*(?:!important)?\s*(?:;|$)", cuerpo)
        fondo = re.search(rf"(?<![-\w])background(?:-color)?\s*:\s*({_HEX})\s*(?:!important)?\s*(?:;|$)", cuerpo)
        if texto and fondo:
            r = contraste(texto.group(1), fondo.group(1))
            if r < 4.5:
                grav = "P0" if r < 3 else "P1"
                yield (_linea(limpio, m.start()), grav, "contraste",
                       f"Contraste {r:.1f}:1 ({texto.group(1)} sobre {fondo.group(1)}), mínimo 4.5:1")


def _atributo(etiqueta, nombre):
    m = re.search(rf"(?<![-\w]){nombre}\s*=\s*(\"[^\"]*\"|'[^']*'|\{{[^}}]*\}}|[^\s>]+)", etiqueta, re.IGNORECASE)
    return None if not m else m.group(1).strip("\"'")


def revisar_elementos(limpio):
    """Imágenes y campos de formulario, en HTML o en componentes."""
    for m in re.finditer(r"<img\b(?:\{[^}]*\}|[^>{])*>", limpio):
        tag = m.group()
        if "{..." in tag:
            continue
        n = _linea(limpio, m.start())
        if not re.search(r"\balt\b", tag):
            yield (n, "P1", "img-sin-alt", "Imagen sin atributo alt")
        if not (_atributo(tag, "width") and _atributo(tag, "height")) and "aspect" not in tag:
            yield (n, "P2", "img-sin-medidas", "Imagen sin width y height: la página salta al cargar")
    etiquetas = set(re.findall(r"<label\b[^>]*?\b(?:for|htmlFor)\s*=\s*[\"'{]([^\"'}]+)", limpio))
    envueltos = [m.span() for m in re.finditer(r"<label\b[\s\S]*?</label>", limpio)]
    for m in re.finditer(r"<(input|select|textarea)\b(?:\{[^}]*\}|[^>{])*>", limpio):
        tag = m.group()
        if (_atributo(tag, "type") or "").lower() in {"hidden", "submit", "button", "reset", "image"}:
            continue
        if "{..." in tag or re.search(r"aria-label(ledby)?\s*=", tag) or _atributo(tag, "id") in etiquetas \
                or any(a <= m.start() < b for a, b in envueltos):
            continue
        yield (_linea(limpio, m.start()), "P1", "campo-sin-etiqueta",
               "Campo sin etiqueta (el placeholder no cuenta)")


def revisar_documento(limpio):
    """Solo para documentos HTML completos."""
    if not re.search(r"<html\b", limpio, re.IGNORECASE):
        return
    def falta(patron):
        return not re.search(patron, limpio, re.IGNORECASE)
    if falta(r"<html\b[^>]*\blang\s*="):
        yield (1, "P1", "sin-idioma", "Falta lang en <html>")
    if falta(r"<title>\s*[^<\s]"):
        yield (1, "P0", "sin-titulo", "Falta <title>")
    if falta(r"<meta[^>]+name\s*=\s*[\"']viewport"):
        yield (1, "P0", "sin-viewport", "Falta meta viewport: en móvil se ve como escritorio")
    if falta(r"<meta[^>]+name\s*=\s*[\"']description"):
        yield (1, "P2", "sin-descripcion", "Falta meta description")
    if falta(r"property\s*=\s*[\"']og:image"):
        yield (1, "P2", "sin-og-image", "Falta imagen para compartir (og:image)")
    if falta(r"<link[^>]+rel\s*=\s*[\"'][^\"']*icon"):
        yield (1, "P2", "sin-favicon", "Falta favicon")
    h1 = len(re.findall(r"<h1\b", limpio, re.IGNORECASE))
    if h1 > 1 or (h1 == 0 and not re.search(r"<script\b[^>]*\bsrc=", limpio, re.IGNORECASE)):
        yield (1, "P2", "h1", f"La página tiene {h1} encabezados h1; debe tener uno")
    m = re.search(r"user-scalable\s*=\s*no|maximum-scale\s*=\s*1(\.0)?\b", limpio, re.IGNORECASE)
    if m:
        yield (_linea(limpio, m.start()), "P0", "sin-zoom", "Bloquea el zoom del visitante")


def revisar_proyecto(fuentes):
    """fuentes: [(ruta, texto sin comentarios)]. Cosas que se resuelven en cualquier archivo."""
    todo = "\n".join(t for _, t in fuentes)
    reglas = [
        (r"@keyframes|\banimation\s*:|\banimate-(?!none)", r"prefers-reduced-motion|motion-(safe|reduce)|useReducedMotion|reducedMotion",
         "P1", "movimiento", "Hay animación y nada respeta «reducir movimiento»"),
        (r"outline\s*:\s*(none|0)\b|\boutline-none\b", r"focus-visible|:focus\b[^{]*\{[^}]*(box-shadow|border|outline\s*:\s*[1-9])|focus:(ring|border|outline-(?!none))",
         "P0", "sin-foco", "Quita el contorno de foco y no pone otro"),
    ]
    for problema, solucion, grav, regla, nombre in reglas:
        if re.search(solucion, todo):
            continue
        for ruta, texto in fuentes:
            m = re.search(problema, texto)
            if m:
                yield (ruta, _linea(texto, m.start()), grav, regla, nombre)
                break
