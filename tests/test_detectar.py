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


if __name__ == "__main__":
    unittest.main()
