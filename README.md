# anti-AI-Slop

Skill para que una IA que diseña webs no deje las huellas típicas de "esto lo hizo una IA": la palabra en cursiva, las tres tarjetas con icono, el punto verde parpadeando, las cifras inventadas y compañía.

## Contenido

    anti-ai-slop/
      SKILL.md                 reglas y flujo de trabajo
      references/catalogo.md   señales adicionales
      scripts/detectar.py      detector heurístico (Python 3, sin dependencias)

## Instalación

- **Claude Code:** copia la carpeta `anti-ai-slop` en `~/.claude/skills/` (global) o en `.claude/skills/` (solo un proyecto).
- **Claude.ai:** comprime la carpeta `anti-ai-slop` en un .zip y súbela en la sección de skills de tu configuración.
- **Otras IAs:** pega el contenido de `SKILL.md` en las instrucciones del proyecto.

## Detector

    python anti-ai-slop/scripts/detectar.py ./mi-sitio

Devuelve código 1 si hay avisos. Puede dar falsos positivos.

## Referencias consultadas

- https://www.77labs.in/learn/how-to-tell-if-a-website-is-vibe-coded
- https://mintlify.wiki/pbakaus/impeccable/concepts/anti-patterns
- https://github.com/miqdadbadjuber/anti-slop
- Guía `frontend-design` de Anthropic

---

Developed by [Hetor](https://hetor.dev)
