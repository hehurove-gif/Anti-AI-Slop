#!/usr/bin/env python3
"""Busca señales de AI slop en HTML, CSS, JSX, TSX, Vue, Svelte y Astro.
Uso: python detectar.py <archivo_o_carpeta>
Es una heurística: cada aviso hay que revisarlo a mano."""
import re
import sys
from pathlib import Path

EXT = {".html", ".css", ".scss", ".jsx", ".tsx", ".js", ".ts", ".vue", ".svelte", ".astro"}
SKIP = {"node_modules", "dist", "build", ".git", ".next"}

REGLAS = [
    ("Instrument Serif", r"Instrument[ +_-]?Serif"),
    ("Borde izquierdo de color", r"border-left\s*:\s*[2-9]px|\bborder-l-[248]\b"),
    ("Punto parpadeante", r"animate-(ping|pulse)|@keyframes\s+(blink|pulse|ping)"),
    ("Puntos medios entre palabras", r"\w\s*(·|&middot;|•)\s*\w"),
    ("Posible antetítulo o píldora", r"eyebrow|kicker|overline|uppercase[^\"'\n]*tracking-"),
    ("Numeración de sección", r">\s*0[1-9]\s*[/.—-]?\s*<"),
    ("Fondo crema", r"#(F4F1EA|FAF7F2|FAF9F6|F5F0E8|FDFBF7|F5F5DC|FFFDD0)\b"),
    ("Relleno 'real'", r"\b(reales|de verdad|resultados real)\b"),
    ("Estadística por verificar", r"\b\d[\d.,]*\s?(k|K|M)?\+|\b99[.,]9+\s?%"),
    ("Degradado morado/azul", r"from-(purple|violet|indigo)-\d+|linear-gradient\([^)]*#(667eea|764ba2|8b5cf6|6366f1)"),
    ("Texto con degradado", r"bg-clip-text|background-clip\s*:\s*text"),
    ("Glassmorphism", r"backdrop-blur|backdrop-filter"),
    ("Tres columnas iguales", r"grid-cols-3|repeat\(\s*3\s*,\s*1fr\s*\)"),
    ("Frase de marketing genérica", r"\b(potencia tu|impulsa tu|revoluciona|desbloquea|sin fricciones|unleash|elevate|supercharge|seamless)\b"),
    ("Enlace vacío", r"href=[\"']#[\"']"),
    ("Placeholder sin reemplazar", r"lorem ipsum|your company|tu empresa"),
]

# Se buscan en todo el archivo: el elemento suele ocupar varias líneas.
BLOQUES = [
    ("Palabra en cursiva en titular", r"<(h[1-3])\b[^>]*>(?:(?!</\1>).)*?(<em\b|<i(?![^>]*(?:class|aria-hidden))\b|\bitalic\b)"),
    ("Flecha en botón o enlace", r"<(a|button)\b(?:(?!</\1>).)*?(→|&rarr;|ArrowRight)"),
]

def archivos(ruta):
    if ruta.is_file():
        return [ruta]
    return [p for p in sorted(ruta.rglob("*"))
            if p.is_file() and p.suffix in EXT and not SKIP & set(p.relative_to(ruta).parts)]

def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).exists():
        print(__doc__)
        return 2
    total = 0
    for f in archivos(Path(sys.argv[1])):
        texto = f.read_text(encoding="utf-8", errors="ignore")
        for nombre, patron in BLOQUES:
            for m in re.finditer(patron, texto, re.IGNORECASE | re.DOTALL):
                print(f"{f}:{texto.count(chr(10), 0, m.start()) + 1}  {nombre}")
                total += 1
        lineas = texto.splitlines()
        for n, linea in enumerate(lineas, 1):
            for nombre, patron in REGLAS:
                if re.search(patron, linea, re.IGNORECASE):
                    print(f"{f}:{n}  {nombre}")
                    total += 1
    print(f"\n{total} avisos")
    return 1 if total else 0

if __name__ == "__main__":
    sys.exit(main())
