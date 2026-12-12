---
name: anti-ai-slop
description: Evita y corrige las señales que delatan que una web fue diseñada por una IA (AI slop). Úsalo siempre que vayas a crear, rediseñar o revisar una landing, sitio, dashboard, componente, HTML/CSS/React o texto de interfaz, aunque no se mencione "slop"; también cuando digan que algo "se ve genérico", "parece hecho con IA" o "vibe coded".
---

# Anti AI Slop

Una señal aislada no es un error. El problema es la **decisión por defecto**: algo que aparecería igual aunque el proyecto fuera otro. Cada elemento visual y cada frase deben poder justificarse con el contenido real de este proyecto.

Si el usuario o su marca piden explícitamente algo de la lista, hazlo: el brief gana.

## Flujo

### 1. Antes de escribir código
- Define en pocas líneas: qué es el producto, quién lo usa y qué debe hacer esa persona en la página.
- Reúne el material real: textos, cifras, capturas, fotos, logo. Lo que falte, márcalo como `[PENDIENTE: ...]` o pídelo. Nunca lo inventes.
- Elige paleta, tipografía y estructura a partir del tema. Prueba mental: si el mismo plan sirve para una app de finanzas y para una panadería, todavía es genérico.

### 2. Mientras construyes: las 14 reglas base

| # | No hagas | Haz |
|---|----------|-----|
| 1 | Una palabra del titular en cursiva (o en otro color) | El titular entero con un solo tratamiento; la jerarquía sale del tamaño y el peso |
| 2 | Todo dentro de tarjetas | Agrupa con espacio y alineación; tarjeta solo si es un objeto independiente |
| 3 | Secciones numeradas 01 / 02 / 03 | Numera solo secuencias reales (pasos, cronología) |
| 4 | Puntos verdes parpadeando | Indicador de estado solo si refleja un dato en vivo |
| 5 | Instrument Serif por inercia | Una fuente elegida por el tema, con motivo |
| 6 | Borde izquierdo de color | Destaca con jerarquía, fondo o posición |
| 7 | 3 tarjetas con icono | Tantos elementos como haya de verdad, en el formato que pida el contenido |
| 8 | Píldora arriba del título | Empieza por el título |
| 9 | "real" / "de verdad" como relleno ("resultados reales") | Di el hecho concreto |
| 10 | Estadísticas inventadas | Cifra con fuente, o ninguna |
| 11 | Flechas en botones | Un verbo claro: "Crear cuenta" |
| 12 | Puntos medios entre palabras (A · B · C) | Una frase, o una lista si son varios datos |
| 13 | Antetítulos en cada sección | El título se explica solo |
| 14 | Fondo crema por defecto | Color derivado de la marca o del tema |

### 3. No cambies un cliché por otro
Al quitar uno suele aparecer su sustituto: crema → casi negro con verde ácido; Instrument Serif → otra serif "editorial" de moda; tarjetas → líneas finas tipo periódico; píldora → antetítulo en mayúsculas. Si el reemplazo también te salió sin pensarlo, vuelve al paso 1.

### 4. Antes de entregar
1. Lee `references/catalogo.md` y revisa las señales adicionales (color, movimiento, texto, contenido falso, funcionamiento).
2. Ejecuta `python scripts/detectar.py <archivo_o_carpeta>` si puedes correr código. Revisa cada aviso; puede haber falsos positivos.
3. Mira la página en móvil y escritorio, o pide capturas.
4. Informa qué dejaste pendiente y qué señal mantuviste a propósito, y por qué.

## Al auditar un sitio existente
Entrega una lista ordenada por impacto: primero contenido falso y cosas rotas, después estructura, al final detalles visuales. Para cada hallazgo: dónde está, por qué delata y el cambio concreto. No rediseñes todo si no lo pidieron.
