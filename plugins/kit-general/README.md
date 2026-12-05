# kit-general

Un agente general y 12 skills revisadas. El agente elige la skill que toca para cada
tarea, la carga y aplica las reglas comunes: material de estudio (sin recomendaciones de
compra o venta ni órdenes), umbrales fijos durante la prueba A/B, evidencia con fuente y
fecha, y verificar ejecutando.

En el mismo marketplace está `day-trader-skill` 2.0.1, el plugin de Jake Schincariol con
el calendario de la bolsa de Nueva York calculado por reglas de 2022 a 2100.

## Instalar en Claude Code

```
/plugin marketplace add mn526zwwfc-sketch/skills
/plugin install kit-general@kit-mn526zwwfc
/plugin install day-trader-skill@kit-mn526zwwfc
```

Mientras el kit no esté en la rama principal, indica la rama al agregar el marketplace:
`/plugin marketplace add mn526zwwfc-sketch/skills#claude/day-trader-skill-plugin-updscs`.

Si ya tienes `day-trader-skill` del autor, quítalo antes para no tener las skills dos
veces: `/plugin uninstall day-trader-skill@day-trader-skill`. Tu presupuesto sigue en
`trader/config.json` de tu proyecto.

Para hablar con el agente: "usa el agente general para …", o `@agente-general`.

En el chat de claude.ai no hay agentes de plugin. Sube las skills como zips y pega el
cuerpo de `agents/agente-general.md` (todo lo que va después del segundo `---`) en las
instrucciones de un proyecto.

## Qué trae

| Skill | Qué cambió frente a la versión anterior |
|---|---|
| `diagnostico-macro`, `-divisas`, `-materias-primas` | Script `tablero_fred.py`: descarga de FRED y aplica los umbrales de la skill sin cambiarlos; lo que FRED no tiene queda en "Faltantes" |
| `gs-quant-overview` | Versión de gs-quant 2.2.1 con `errors.md`; ejemplo de `TREOD` fuera de la cita |
| `gs-quant-research-data-risk`, `-strategies`, `-valuation` | Aviso: instalan un fork que reemplaza gs-quant de PyPI; usar un entorno aparte |
| `skill-planner` | Las skills que no están instaladas van marcadas "para instalar"; comandos de instalación corregidos |
| `agent-reach` | Ya no se activa en cualquier búsqueda; si falta su CLI, usa la búsqueda integrada |
| `clean-user-facing-text` | Completa (con `references/` y `scripts/`) y acotada a caracteres invisibles |
| `anatomy` | Sin los HTML y PDF generados (de 27 MB a 2.5 MB); los ejemplos se reconstruyen desde su código |
| `humanizer` | Sin cambios |

El agente también sabe usar el plugin `fincept-fondo` (skill `comite-fincept` y 7
agentes) cuando está instalado y el repo FinceptTerminal está abierto. No se copia aquí:
es AGPL y depende de ese repo.

Con el repo `quant-finance-research` abierto, el agente deja el trabajo a los 15 agentes y
los comandos del proyecto (`/buscar`, `/investigar`, `/estrategia`, `/comite`, `/evaluar-ab`)
y aplica sus reglas: candado, SEC solo en tiempo real, prueba A/B y registro de intentos.

## Pruebas

```
python3 -m unittest discover -s plugins/kit-general/tests     # 29 pruebas, sin red
python3 -m unittest discover -s plugins/day-trader-skill/tests  # 320 pruebas
```

`test_kit.py` comprueba que cada skill tiene un frontmatter válido, que el agente solo
nombra skills que existen y que las tres copias de `tablero_fred.py` son idénticas.

## Licencias y origen

- `diagnostico-*`, `skill-planner`, `tablero_fred.py`, el agente y las pruebas: de
  mn526zwwfc-sketch. Las `diagnostico-*` adaptan skills con licencia MIT que nombran al
  final; `skill-planner` reúne contenido de las skills que nombra en su encabezado.
- `gs-quant-*`: Apache 2.0, Copyright 2018 Goldman Sachs (`licenses/gs-quant-LICENSE`,
  `licenses/gs-quant-NOTICE`). Las `gs-quant-research-*` vienen del fork
  mn526zwwfc-sketch/gs-quant.
- `agent-reach`: MIT, Copyright (c) 2025 Agent Eyes (`licenses/agent-reach-LICENSE`).
- `clean-user-facing-text`: MIT, Copyright (c) 2026 Guillaume Meyer and contributors
  (`licenses/clean-user-facing-text-LICENSE`).
- `anatomy`: MIT (`skills/anatomy/LICENSE`).
- `humanizer`: MIT, según su frontmatter.
- `day-trader-skill`: MIT, Copyright (c) 2026 Jake Schincariol
  (`plugins/day-trader-skill/LICENSE`).
