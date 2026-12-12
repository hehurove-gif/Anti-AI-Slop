---
name: anti-ai-slop
description: Construye y revisa sitios en español para entregar a un cliente, sin cifras o testimonios inventados y sin el aspecto genérico de IA. Úsalo siempre que vayas a crear, rediseñar, auditar o entregar una landing, sitio, dashboard, componente, HTML/CSS/React o texto de interfaz, aunque no se mencione "slop"; también cuando digan que algo "se ve genérico", "parece hecho con IA" o "vibe coded".
---

# Anti AI Slop

Dos reglas mandan sobre el resto:

1. **Todo lo que la página afirma viene del cliente.** Cifras, precios, testimonios, logos, años de experiencia y resultados salen de material confirmado. Si falta, `[PENDIENTE: ...]` o se quita la sección.
2. **Cada decisión se justifica con este proyecto.** Una señal aislada no es un error; el problema es la decisión por defecto, la que saldría igual para cualquier otro proyecto.

El brief gana en **estilo**: si el usuario o su marca piden algo de la lista, hazlo y márcalo con `slop-ok: id-de-regla`. El brief no gana en **hechos**: no inventes testimonios ni cifras aunque te lo pidan; ofrece un espacio marcado como ejemplo o la forma de conseguir el dato real.

## Elige el modo
- **Construir:** sigue los pasos 1 a 4.
- **Auditar:** ejecuta el detector, revisa a mano y entrega la lista. No edites ni rediseñes si no lo pidieron.

## 1. Antes de escribir código
- En pocas líneas: qué es el producto, quién lo usa y qué debe hacer esa persona en la página.
- Crea `hechos.md` a partir de `plantillas/hechos.md` con lo que el cliente ya confirmó. Pregunta lo que falte.
- Si ya hay marca, `DESIGN.md`, tokens o páginas hermanas, ese es el diseño: respétalo.
- Si no, saca paleta, tipografía y estructura del tema (materiales, lugar, vocabulario). Prueba: si el mismo plan sirve para una app de finanzas y para una panadería, todavía es genérico.
- Si vas a partir de una plantilla, quita sus textos, cifras y colores de muestra antes de dar estilo.

## 2. Mientras construyes: las 14 reglas base

| # | No hagas | Haz |
|---|----------|-----|
| 1 | Una palabra del titular en cursiva o en otro color | El titular entero con un solo tratamiento |
| 2 | Todo dentro de tarjetas | Agrupa con espacio y alineación; tarjeta solo si es un objeto independiente |
| 3 | Secciones numeradas 01 / 02 / 03 | Numera solo secuencias reales |
| 4 | Puntos verdes parpadeando | Indicador de estado solo si refleja un dato en vivo |
| 5 | Instrument Serif por inercia | Una fuente elegida por el tema, con motivo |
| 6 | Borde izquierdo de color | Destaca con jerarquía, fondo o posición |
| 7 | 3 tarjetas con icono | Tantos elementos como haya de verdad |
| 8 | Píldora arriba del título | Empieza por el título |
| 9 | «Resultados reales», «de verdad» | Di el hecho concreto |
| 10 | Estadísticas inventadas | Cifra que esté en `hechos.md`, o ninguna |
| 11 | Flechas en botones | Un verbo claro: «Crear cuenta» |
| 12 | Puntos medios entre palabras | Una frase, o una lista si son varios datos |
| 13 | Antetítulos en cada sección | El título se explica solo |
| 14 | Fondo crema por defecto | Color derivado de la marca o del tema |

Para el texto visible lee `references/texto-es.md`.

## 3. No cambies un cliché por otro
Al quitar uno suele aparecer su sustituto: morado → esmeralda; crema → casi negro con verde ácido; Instrument Serif → otra serif de moda; píldora → antetítulo en mayúsculas. Si el reemplazo también te salió sin pensarlo, vuelve al paso 1.

## 4. Antes de entregar
1. Ejecuta el detector. La ruta `scripts/` es la de la carpeta de esta skill, no la del proyecto:
   `python <carpeta-de-la-skill>/scripts/detectar.py <sitio> --hechos hechos.md`
2. Corrige todo P0. Cada P1 se corrige o se justifica. P2 es criterio.
3. Lee `references/catalogo.md`: el detector no ve jerarquía, ritmo, contraste ni orden de secciones.
4. Mira la página en móvil y escritorio, prueba cada enlace y formulario. Si no puedes, dilo.
5. Informa: pendientes, señales mantenidas a propósito y por qué, y qué no pudiste comprobar.

Un detector limpio no prueba que el diseño sea bueno ni que las cifras sean ciertas: solo que coinciden con `hechos.md`.

## Formato de la auditoría
Ordenada por impacto: P0 (falso o roto), P1 (estructura y estilo por defecto), P2 (pulido). Por hallazgo: dónde está, por qué delata y el cambio concreto. Si la página ya está bien, dilo; no inventes problemas.
