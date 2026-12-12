# Anti-AI-Slop

Skill para sitios **en español que vas a entregar a un cliente**: que la página no afirme nada que el cliente no confirmó y que no se vea como la que sale por defecto.

## En qué se distingue

Ya hay skills buenas contra el diseño genérico (con más reglas que esta) y humanizadores de texto en español. Esta cubre el cruce:

1. **Hechos verificables.** `detectar.py --hechos hechos.md` compara cada cifra, precio y testimonio citado con los datos del cliente. Lo que no está es P0.
2. **Español primero.** Las reglas de texto miran titulares, botones y frases en español de México, no solo en inglés.
3. **Ligera.** Python estándar, sin instalar nada, y pocas reglas que se pueden leer completas.

| Proyecto | Fuerte en | Cuándo usarlo |
|---|---|---|
| [impeccable](https://github.com/pbakaus/impeccable) | Comandos de diseño y detector amplio | Quieres una suite completa de diseño |
| [taste-skill](https://github.com/Leonxlnx/taste-skill) | Dirección visual al construir | Partes de cero y buscas estilo |
| [avoid-ai-design](https://github.com/funboy322/avoid-ai-design) | Auditoría de HTML y React con contraste | Sitio en inglés, más reglas visuales |
| [donutinit/humanizador](https://github.com/donutinit/humanizador) | Prosa en español | Artículos y textos largos |
| **Esta** | Entrega a cliente, en español | Landing o sitio con cifras, precios o testimonios |

Comparación hecha el 12 de diciembre de 2026 sobre una muestra de repos; no es un censo.

## Uso del detector

    python anti-ai-slop/scripts/detectar.py ./mi-sitio
    python anti-ai-slop/scripts/detectar.py ./mi-sitio --hechos ./hechos.md

Gravedad: P0 falso o roto, P1 decisión por defecto visible, P2 pulido. Sale con 1 si hay P0 o P1, con 2 si no hay nada que revisar.
Para conservar algo a propósito: comentario `slop-ok: id-de-regla` en la misma línea o la anterior.

### Límites
- No renderiza: no ve jerarquía, ritmo ni contraste.
- Las cifras se detectan por formato (dinero, porcentajes, cantidades, calificaciones). Las escritas con letra o armadas desde una base de datos se escapan.
- Los testimonios solo se reconocen dentro de `<blockquote>`.
- Que una cifra esté en `hechos.md` no la hace cierta.

## Instalación
- **Claude Code:** copia `anti-ai-slop/` en `~/.claude/skills/` o en `.claude/skills/`.
- **Claude.ai:** comprime la carpeta `anti-ai-slop` en .zip y súbela en la sección de skills.
- **Otras IAs:** pega `SKILL.md` y las referencias en las instrucciones del proyecto.

## Pruebas

    python -m unittest discover -s tests

## Créditos
Ideas y patrones adaptados de:
- [avoid-ai-design](https://github.com/funboy322/avoid-ai-design) (MIT): segundo default, gravedad y comentarios para ignorar.
- [donutinit/humanizador](https://github.com/donutinit/humanizador) y [juanpulag/Humanizador-de-ia](https://github.com/juanpulag/Humanizador-de-ia) (MIT): patrones en español.
- [impeccable](https://github.com/pbakaus/impeccable) (Apache 2.0), [miqdadbadjuber/anti-slop](https://github.com/miqdadbadjuber/anti-slop) (MIT) y `frontend-design` de Anthropic.
- [Cómo saber si una web es vibe coded](https://www.77labs.in/learn/how-to-tell-if-a-website-is-vibe-coded).
