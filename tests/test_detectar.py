import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "anti-ai-slop" / "scripts"))
import detectar  # noqa: E402


def ids(texto, ext=".html"):
    return {h[2] for h in detectar.revisar(texto, ext)}


class Detector(unittest.TestCase):
    def test_cursiva_en_titular_de_varias_lineas(self):
        self.assertIn("cursiva-titular", ids('<h1 class="a">\n  Diseño <em>web</em>\n</h1>'))

    def test_cursiva_fuera_de_titular_no_cuenta(self):
        self.assertNotIn("cursiva-titular", ids("<h1>Hola</h1>\n<p><em>nota</em></p>"))

    def test_antetitulo_en_cualquier_orden(self):
        self.assertIn("antetitulo", ids('<p class="tracking-widest uppercase">Servicios</p>'))

    def test_css_comentado_no_cuenta(self):
        self.assertEqual(ids("<!-- border-left: 4px solid red -->\n/* backdrop-filter */"), set())

    def test_frases_en_espanol(self):
        r = ids("<p>Transforma tu negocio. No es una web, es tu vitrina.</p>\n<button>Saber más</button>")
        self.assertLessEqual({"marketing", "no-es-x", "boton-vago"}, r)

    def test_texto_no_se_busca_en_atributos(self):
        self.assertNotIn("marketing", ids('<img alt="" data-x="impulsa tu" src="a.png">'))

    def test_jsx_lee_texto_y_no_codigo(self):
        self.assertIn("marketing", ids('const A = () => <h2>Impulsa tu marca</h2>', ".jsx"))

    def test_slop_ok_en_linea_anterior(self):
        self.assertNotIn("blur", ids("/* slop-ok: blur */\n.a { backdrop-filter: blur(4px) }", ".css"))

    def test_carpeta_vacia_no_es_limpia(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(detectar.main([d]), 2)


HECHOS = """# Hechos
- Clientes atendidos: 120 clientes (lista propia)
- Sesión individual: $800 MXN
- Testimonio de Ana R.: "Me ayudó a ordenar mi semana."
<!-- ejemplo: 500 clientes -->
"""


def sin_respaldo(html, hechos=HECHOS):
    return [h[3] for h in detectar.revisar_hechos(html, ".html", hechos)]


class Hechos(unittest.TestCase):
    def test_cifra_inventada(self):
        self.assertEqual(len(sin_respaldo("<p>Más de 500 clientes</p>")), 1)

    def test_cifra_confirmada(self):
        self.assertEqual(sin_respaldo("<p>+120 clientes. Sesión: $800</p>"), [])

    def test_mismo_numero_con_otro_significado(self):
        self.assertEqual(len(sin_respaldo("<p>800 proyectos entregados</p>")), 1)

    def test_miles_equivalentes(self):
        self.assertEqual(sin_respaldo("<p>10 mil usuarios</p>", "usuarios: 10,000"), [])

    def test_testimonio(self):
        self.assertEqual(sin_respaldo("<blockquote><p>Me ayudó a ordenar mi semana.</p><cite>Ana R.</cite></blockquote>"), [])
        self.assertEqual(len(sin_respaldo("<blockquote>Cambió mi vida por completo</blockquote>")), 1)

    def test_css_en_linea_no_es_cifra(self):
        self.assertEqual(sin_respaldo('<div style="width:100%">Hola</div><style>a{width:50%}</style>'), [])

    def test_sin_hechos_solo_pide_verificar(self):
        self.assertEqual(detectar.revisar_hechos("<p>99% de satisfacción</p>", ".html")[0][1], "P1")


PAGINA = """<!doctype html><html lang="es"><head><title>Estudio Ruiz</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Clases"><meta property="og:image" content="a.png">
<link rel="icon" href="a.png"></head><body><h1>Clases de piano</h1>
<label for="n">Nombre</label><input id="n"><img src="a.png" alt="Piano" width="4" height="3"></body></html>"""


class Calidad(unittest.TestCase):
    def test_pagina_correcta_sin_avisos(self):
        self.assertEqual(ids(PAGINA), set())

    def test_documento_incompleto(self):
        r = ids("<html><head></head><body></body></html>")
        self.assertLessEqual({"sin-idioma", "sin-titulo", "sin-viewport", "h1"}, r)

    def test_formulario_e_imagen(self):
        r = ids('<input type="email" placeholder="Correo"><img src="a.png">')
        self.assertLessEqual({"campo-sin-etiqueta", "img-sin-alt", "img-sin-medidas"}, r)

    def test_label_que_envuelve(self):
        self.assertNotIn("campo-sin-etiqueta", ids("<label>Correo <input type='email'></label>"))

    def test_contraste(self):
        self.assertIn("contraste", ids("a { color: #999999; background: #ffffff; }", ".css"))
        self.assertNotIn("contraste", ids("a { color: #111; background-color: #fff }", ".css"))
        self.assertAlmostEqual(detectar.revisiones.contraste("#000", "#fff"), 21, places=1)

    def test_borde_no_es_color_de_texto(self):
        self.assertNotIn("contraste", ids("a { border-color: #eee; background: #fff; }", ".css"))

    def test_restos_de_plantilla(self):
        r = ids('<link href="/vite.svg"><img src="https://i.pravatar.cc/80" alt="">')
        self.assertLessEqual({"plantilla-inicial", "avatar-relleno"}, r)

    def test_emoji_como_icono(self):
        self.assertIn("emoji-icono", ids("<h3>🚀 Rápido</h3>"))

    def test_signo_de_apertura(self):
        self.assertIn("sin-signo-apertura", ids("<p>Listo para la clase de piano?</p>"))
        self.assertNotIn("sin-signo-apertura", ids("<p>¿Listo para la clase de piano?</p>"))

    def test_mayusculas_a_la_inglesa(self):
        self.assertIn("mayusculas", ids("<h2>Nuestros Servicios Principales</h2><p>para la casa de tu familia</p>"))

    def test_proyecto_mira_todos_los_archivos(self):
        anim = ("a.css", ".a{animation: x 1s}")
        self.assertEqual([h[3] for h in detectar.revisiones.revisar_proyecto([anim])], ["movimiento"])
        ok = ("b.css", "@media (prefers-reduced-motion: reduce){.a{animation:none}}")
        self.assertEqual(list(detectar.revisiones.revisar_proyecto([anim, ok])), [])

    def test_anio_y_estrellas_sin_respaldo(self):
        self.assertEqual(len(sin_respaldo("<p>Desde 2009</p><span>★★★★★</span>")), 2)

    def test_salida_json(self):
        import contextlib, io, json
        with tempfile.TemporaryDirectory() as d:
            Path(d, "index.html").write_text(PAGINA, encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(detectar.main([d, "--json"]), 0)
            self.assertEqual(json.loads(out.getvalue())["hallazgos"], [])


if __name__ == "__main__":
    unittest.main()
