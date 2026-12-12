#!/usr/bin/env python3
"""Captura la página en móvil y escritorio y revisa lo que solo se ve al renderizar.

Uso: python capturas.py <url_o_archivo.html> [--salida capturas]
Requiere (opcional): pip install playwright && playwright install chromium
Salida: 0 sin problemas · 1 hay problemas · 2 no se pudo ejecutar"""
import argparse
import sys
from pathlib import Path

VISTAS = {"movil": (390, 844), "escritorio": (1440, 900)}

# Se evalúa dentro de la página.
MEDIR = """(movil) => {
  const nombre = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') +
    (e.classList.length ? '.' + e.classList[0] : '');
  const out = [];
  const ancho = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > ancho + 1) {
    const culpables = [...document.querySelectorAll('body *')]
      .filter(e => e.getBoundingClientRect().right > ancho + 1).slice(0, 3).map(nombre);
    out.push('Scroll horizontal: ' + culpables.join(', '));
  }
  for (const i of document.images)
    if (i.complete && i.naturalWidth === 0) out.push('Imagen rota: ' + i.getAttribute('src'));
  if (movil) {
    const chicos = [...document.querySelectorAll('button, input, select, textarea, a[href]')]
      .filter(e => getComputedStyle(e).display !== 'inline')
      .filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.height < 44 || r.width < 44); });
    if (chicos.length) out.push('Controles menores de 44px: ' + chicos.slice(0, 5).map(nombre).join(', '));
    const letra = [...document.querySelectorAll('input, select, textarea')]
      .filter(e => parseFloat(getComputedStyle(e).fontSize) < 16);
    if (letra.length) out.push('Campos con letra menor de 16px (iOS hace zoom): ' + letra.map(nombre).join(', '));
  }
  return out;
}"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pagina")
    ap.add_argument("--salida", type=Path, default=Path("capturas"))
    args = ap.parse_args(argv)
    url = args.pagina
    if "://" not in url:
        if not Path(url).is_file():
            print(f"No existe: {url}", file=sys.stderr)
            return 2
        url = Path(url).resolve().as_uri()
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        print("Falta Playwright. Revisa la página a mano en 390px y 1440px.", file=sys.stderr)
        return 2
    args.salida.mkdir(parents=True, exist_ok=True)
    problemas = []
    try:
        with sync_playwright() as p:
            navegador = p.chromium.launch()
            for vista, (w, h) in VISTAS.items():
                pagina = navegador.new_page(viewport={"width": w, "height": h})
                errores = []
                pagina.on("pageerror", lambda e: errores.append(f"Error de JavaScript: {e}"))
                pagina.goto(url, wait_until="load")
                pagina.wait_for_timeout(800)
                problemas += [f"{vista}: {x}" for x in pagina.evaluate(MEDIR, vista == "movil") + errores]
                pagina.screenshot(path=str(args.salida / f"{vista}.png"), full_page=True)
                pagina.close()
            navegador.close()
    except Error as e:
        print(f"No se pudo renderizar: {str(e).splitlines()[0]}", file=sys.stderr)
        return 2
    print("\n".join(problemas) or "Sin problemas medibles.")
    print(f"Capturas en {args.salida}/. Míralas: jerarquía, ritmo y orden solo se juzgan viendo.")
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
