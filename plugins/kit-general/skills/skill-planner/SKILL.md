---
name: "skill-planner"
description: "Al iniciar cualquier proyecto o cuando pregunten qué skills usar, buscar o instalar: elige skills óptimas por fase, busca y evalúa nuevas, ordena ECC, recomienda automatizaciones y enruta negocio."
---

# Skill Planner: orquestador único de skills

Esta skill reúne en un solo lugar el contenido de: find-skills, skill-scout, agent-sort, claude-automation-recommender, smb-router, skill-router (zhaono1/agent-playbook) y las reglas de using-superpowers. Tiene **seis modos**. Usa solo el modo que el caso necesita; nunca los corras todos.

> Si una de las skills originales está instalada y su versión es más nueva que lo escrito aquí, manda la original. Esta skill es una copia de noviembre de 2026.

---

## 0. Selector: qué modo se necesita

| Situación | Modo |
|---|---|
| Empieza un proyecto o pregunta "¿qué skills uso para esto?" | **A. Plan de skills** |
| Pregunta "¿qué skill uso para X?" para UNA tarea concreta, o dice "usa una skill" sin decir cuál | **B. Router de una tarea** |
| Hay un hueco, pregunta "¿existe una skill para X?", o quiere crear, forkear o instalar una skill | **C. Buscar y evaluar skills** |
| Es un repositorio de código y usa el paquete ECC, o quiere recortar ECC a lo que el repo necesita | **D. ECC: DAILY vs LIBRARY** |
| Es código y quiere mejorar su setup de Claude Code (hooks, subagentes, MCP, plugins) | **E. Recomendador de automatizaciones** |
| Es de negocio: dinero, ventas, clientes, operación, personal, reportes de una empresa | **F. Router de negocio** |
| Escolar, personal, presentación, documento, diseño o video | **A** solamente |

Los modos se encadenan cuando hace falta. Por ejemplo, A detecta un hueco y llama a C, o A detecta un repo ECC y llama a D. Cada modo termina en su propia salida.

### Reglas generales (de using-superpowers)

- Revisa si hay una skill aplicable **antes** de actuar, incluso antes de preguntar o explorar. Con 1% de probabilidad de que aplique, ábrela; si no sirve, la dejas.
- Las skills de **proceso** van primero (brainstorming, planning, debugging) y luego las de **implementación**. "Construyamos X" empieza en brainstorming; "arregla este bug" empieza en systematic-debugging.
- Lee la versión actual de una skill antes de usarla, no la recuerdes de memoria.
- Las instrucciones del usuario (CLAUDE.md, pedidos directos) mandan sobre cualquier skill.
- La lista de skills de la sesión es la fuente de verdad. No recomiendes algo que no aparece ahí sin marcarlo como "para instalar".
- Los nombres de esta skill vienen de una instalación concreta (claude.ai y Claude Code con los plugins ECC, superpowers, design, data y small-business). En otra superficie, como el chat de claude.ai sin esos plugins, comprueba cada nombre contra la lista de la sesión antes de recomendarlo; si no aparece, márcalo "para instalar" o elige una alternativa que sí esté.

---

## Modo A: Plan de skills para un proyecto

### A1. Definir el proyecto
Extrae, sin preguntar de más:
1. **Entregable final**: app, landing, deck, documento, hoja, video, campaña…
2. **Fases**: descubrir/planear → construir → verificar → entregar.
3. **Restricciones**: stack, plazo, conectores (Canva, Google Docs, GitHub…), si es escolar, personal o de negocio.

Si el entregable es ambiguo y rehacerlo sería caro, haz UNA pregunta. Si no, asume y dilo.

### A2. Inventario
```bash
find / -path /proc -prune -o -name SKILL.md -print 2>/dev/null | grep -iE "palabra1|palabra2"
head -8 <ruta>/SKILL.md   # frontmatter
```
Revisa también los tipos de artifact (Slides, Docs, Sheets, Design, Dashboard…), los conectores MCP y los agentes (subagent_type). A veces lo óptimo es uno de esos y no una skill.

### A3. Candidatos por fase
| Fase / necesidad | Candidatos típicos |
|---|---|
| Idear, aclarar alcance | superpowers:brainstorming, ecc-skills:product-lens, ecc-commands:plan-prd |
| Planear implementación | superpowers:writing-plans, ecc-commands:plan, ecc-skills:blueprint |
| Investigar | ecc-skills:deep-research, ecc-skills:market-research, ecc-skills:search-first |
| Construir software de punta a punta | ecc-skills:orch-build-mvp, ecc-skills:orch-add-feature, superpowers:test-driven-development |
| Frontend / UI | anthropic-skills:impeccable, ecc-skills:frontend-design-direction, design:design-critique; frontend-design (plugin oficial `frontend-design`, para instalar) |
| Stack específico | la skill del stack exacto (react-patterns, nextjs-turbopack, python-patterns, django-patterns…) |
| Depurar | superpowers:systematic-debugging, ecc-skills:orch-fix-defect |
| Revisar / verificar | superpowers:verification-before-completion, ecc-commands:code-review, ecc-skills:security-review |
| Presentaciones | tipo Slides (por defecto); anthropic-skills:pptx solo si piden .pptx; ecc-skills:investor-materials para decks de inversión |
| Documentos / ensayos | tipo Docs; anthropic-skills:docx solo si piden .docx; ecc-skills:article-writing; anthropic-skills:humanizer |
| Datos / gráficas | data:analyze, data:create-viz, dataviz, tipo Dashboard |
| Diseño visual / marca | tipo Design; design:design-critique, design:design-system |
| Video / motion | ecc-skills:remotion-video-creation, ecc-skills:manim-video, ecc-skills:video-editing, Canva |
| Marketing / lanzamiento | ecc-skills:marketing-campaign, ecc-skills:seo |
| Negocio | ver Modo F |

### A4. Puntuar y desempatar
Califica cada candidato como alto, medio o bajo:
1. **Ajuste al entregable**: ¿produce exactamente lo que se pidió?
2. **Especificidad**: gana la más estrecha que cubra la necesidad.
3. **Dependencias**: si necesita un runtime, conector o repo que no hay, descártala. Por ejemplo, multi-plan requiere un runtime externo, y los hooks de ECC no aplican fuera de Claude Code.
4. **Aporte a la calidad**: si mejora el resultado final, entra, aunque sea pesada (orch-*, gan-*, santa-loop, revisiones con subagentes). El costo solo desempata entre dos que aportan lo mismo.
5. **Solapamiento**: dos skills que hacen exactamente el mismo trabajo no suman; quédate con la mejor y anota por qué descartaste la otra. Dos skills que se **complementan** en la misma fase sí entran juntas (por ejemplo: frontend-design + design-critique + accessibility; article-writing + humanizer; code-review + security-review).

Para entregables con tipo de artifact, el tipo gana sobre la skill de archivo, salvo que pidan ese formato de archivo. Una skill que el usuario nombró siempre entra.

### A5. Salida
```
Plan de skills: <proyecto>   (tipo: código ECC | código | negocio | escolar/personal)
Modos auxiliares usados: <D | E | F | C | ninguno>
| Fase | Skill | Por qué | Descartada (motivo) |
|---|---|---|---|
Huecos: <ninguno | qué falta y qué se encontró fuera>
```
**Sin límite de cantidad**: incluye todas las skills que hagan falta para el mejor resultado posible, y ninguna que no aporte. La prueba para cada una es: "¿el resultado sería peor sin ella?". Si la respuesta es no, sale del plan.

Para buscar calidad máxima, revisa en cada proyecto que el plan cubra también:
- **Verificación**: una skill que revise el trabajo antes de entregar (verification-before-completion, code-review, design-critique, revisión de datos, humanizer para textos).
- **Investigación**: si el contenido depende de datos o hechos, una skill de investigación.
- **Pulido**: diseño, accesibilidad, redacción o formato final, según el entregable.

Cárgalas al llegar a su fase, no todas de entrada.

---

## Modo B: Router de una tarea (de skill-router)

Recomienda **la skill más estrecha** que exponga la sesión actual. No supongas capacidades que no se ven.

1. **Análisis de intención**: tipo de tarea, dominio (web, móvil, datos, escuela…) y complejidad.
2. **Emparejar**: compara las palabras clave del pedido con las descripciones, usa similitud de significado y considera el estado del proyecto y lo que ya se hizo. Ejemplos: "limpia mi código" va a refactor, "haz mi app más rápida" va a performance y "revisa seguridad" va a security-review.
3. **Aclarar si es ambiguo**, de lo general a lo específico. Preguntas tipo:
   - Meta: "¿Qué quieres lograr? ¿Cómo se vería el resultado ideal?"
   - Dominio: "¿Es desarrollo, pruebas, documentación, diseño o despliegue?"
   - Etapa: "¿Estás planeando, implementando, probando o manteniendo?"
   - Preferencia: "¿Algo rápido o completo? ¿Qué herramientas usas?"
4. **Confianza**: alta si hay coincidencia directa de palabras clave; media si es una inferencia razonable; baja si es ambiguo y hay que aclarar.
5. Si la tarea en realidad tiene varias fases, pasa al Modo A.

Salida:
```
## Skill recomendada: <nombre>   (confianza: alta/media/baja)
Por qué encaja: …
Qué hace: …
Alternativas: 1–2
¿La activo o prefieres ver otras opciones?
```
Si no encaja ninguna, sugiere la más cercana u ofrece hacerlo sin skill. Si la recomendada falla, reconoce el error, haz una pregunta más y da otra alternativa.

---

## Modo C: Buscar y evaluar skills (de find-skills y skill-scout)

Úsalo antes de crear una skill nueva, para cubrir un hueco del Modo A, o cuando pregunten "¿hay una skill para X?". Si el usuario dice explícitamente que no busques y la crees desde cero, salta a C6.

### C1. Capturar intención
Tarea, cuándo se dispara, dominio y herramientas, y de 3 a 5 palabras clave con sinónimos.

### C2. Buscar local primero
```bash
find ~/.claude/skills -maxdepth 2 -name SKILL.md 2>/dev/null | grep -iE "clave|sinónimo"
find ~/.claude/plugins -path '*/skills/*/SKILL.md' 2>/dev/null | grep -iE "clave|sinónimo"
grep -RilE "clave|sinónimo" ~/.claude/skills ~/.claude/plugins 2>/dev/null
```

### C3. Buscar fuera
- Revisa primero el ranking de https://skills.sh/ (ordenado por instalaciones). Fuentes fuertes: `anthropics/skills`, `vercel-labs/agent-skills`, `ComposioHQ/awesome-claude-skills`.
- CLI: `npx skills find <consulta> [--owner <owner>]`. Usa términos específicos ("react testing" en lugar de "testing") y prueba alternativas (deploy, deployment, ci-cd).
- GitHub: `gh search repos "claude code skill <clave>" --limit 10 --sort stars` y `gh search code "name: <clave>" --filename SKILL.md --limit 10`. Usan la API REST de búsqueda, así que funcionan también en sesiones en la nube donde otros comandos de `gh` fallan. Si fallan, el equivalente es `gh api -X GET search/repositories -f q='claude code skill <clave>' -f sort=stars` y `gh api -X GET search/code -f q='"name: <clave>" filename:SKILL.md'`.
- Web: como máximo 3 búsquedas (`"claude code skill" clave`, `"SKILL.md" clave`).

Categorías de consulta útiles: web (react, nextjs, typescript, tailwind), testing (jest, playwright, e2e), devops (deploy, docker, ci-cd), docs (readme, changelog), calidad (review, lint, refactor), diseño (ui, ux, accessibility) y productividad (workflow, automation, git).

### C4. Verificar antes de recomendar
- **Instalaciones**: lo preferible es 1K o más; con menos de 100, usa cautela.
- **Fuente**: las oficiales (anthropics, vercel-labs, microsoft) son más confiables que autores desconocidos.
- **Estrellas del repo**: menos de 100 se trata con escepticismo.
- **Leer el SKILL.md completo**: busca comandos de shell inesperados, escritura de archivos, llamadas de red, manejo de credenciales, instalaciones de paquetes o hooks automáticos (por ejemplo, skill-router dispara session-logger).
- **Mantenimiento**: commits recientes.
- No se edita un original del marketplace; si hay que modificarlo, se copia y se revisa el diff.

### C5. Ordenar y presentar
Prioridad del orden: 1) coincidencia exacta en el nombre; 2) clave o sinónimo en la descripción; 3) fuente local o del marketplace; 4) GitHub mantenido; 5) solo mención web. Máximo 10 resultados.
```
| # | Skill | Fuente | Instalaciones | Por qué encaja | Hueco |
```
Para cada resultado recomendado, da el nombre, qué hace, instalaciones y fuente, el comando de instalación y el link de skills.sh. Luego ofrece:
| Opción | Significado |
|---|---|
| Usar existente | invocarla o instalarla tal cual |
| Forkear o extender | copiar la más cercana y modificarla |
| Crear nueva | solo si el usuario lo elige o no hay nada cercano |

### C6. Instalar o crear
- Instalar (con el permiso del usuario): `npx skills add <owner/repo> --skill <nombre> -a claude-code`, y `-g` para que quede disponible en todos los proyectos (sin `-g` se instala solo en el proyecto actual). Para probar una sin instalarla: `npx skills use <owner/repo>@<nombre> --agent claude-code`. La CLI pide Node.js 22.20 o más nuevo.
- En el chat de claude.ai no hay CLI: se sube el zip de la skill en Configuración → Capacidades → Skills.
- Crear: usa anthropic-skills:skill-creator (o superpowers:writing-skills), o `npx skills init <nombre>` si se trabaja con la CLI. Si la tarea es de una sola vez, hazla directo sin skill.

Errores a evitar: crear sin buscar, instalar sin leer, listas largas sin orden, confiar en menciones solo web.

---

## Modo D: ECC en un repo, DAILY vs LIBRARY (de agent-sort)

Úsalo cuando un repo de código solo necesita parte del paquete ECC y la instalación completa genera ruido. No se trata de adivinar qué "se siente útil": se clasifica con evidencia del código.

**Reglas fijas**: el repo es la fuente de verdad; cada decisión DAILY cita evidencia concreta; LIBRARY no significa borrar, sino que la skill queda accesible sin cargarse siempre; no se instalan hooks, reglas ni scripts que el repo no pueda usar; no se introduce un segundo sistema de instalación.

**Buckets**
- **DAILY**: se carga en cada sesión; coincide fuerte con el lenguaje, framework o flujo del repo.
- **LIBRARY**: útil, pero no por defecto; queda accesible por búsqueda o con un router `skill-library`.

**Evidencia**: extensiones de archivo, gestores de paquetes y lockfiles, configs de framework, CI y hooks, scripts de build y test, imports y manifiestos, docs del repo.
```bash
rg --files
rg -n "typescript|react|next|supabase|django|spring|flutter|swift"
cat package.json pyproject.toml Cargo.toml pubspec.yaml go.mod 2>/dev/null
```

**Pasadas** (en paralelo con subagentes si los hay; si no, una tras otra): agents, skills, commands, rules, hooks y scripts (incluye salud de MCP y compatibilidad de sistema operativo), y extras (contexts, ejemplos, configs MCP, plantillas).

**Flujo**
1. Leer el repo: lenguajes, frameworks, gestor de paquetes, stack de pruebas, lint y formato, despliegue e integraciones existentes.
2. Tabla de evidencia, con una línea por componente:
   `skills/frontend-patterns | skill | DAILY | 84 .tsx, next.config.ts | stack frontend principal`
3. Decidir. Va a DAILY si el repo usa ese stack, ayuda en cada sesión o el repo ya depende de ese runtime. Va a LIBRARY si está fuera del stack, si se necesitará después o si agrega contexto sin relevancia inmediata.
4. Plan de instalación: skills y commands DAILY en `.claude/skills/` (los commands solo si siguen siendo útiles); reglas solo de los lenguajes que coinciden; hooks solo si son compatibles; lo de LIBRARY queda accesible por búsqueda o con `skill-library`. Si el repo ya tiene una instalación selectiva, se actualiza esa.
5. Opcional: crear el router `.claude/skills/skill-library/SKILL.md`, con la explicación de DAILY y LIBRARY, palabras clave agrupadas y dónde viven las referencias, sin copiar el contenido de cada skill.
6. Verificar: que cada archivo DAILY exista, que no queden reglas viejas activas ni hooks incompatibles, y que el resultado coincida con el stack.

**Traspasos**: para instalar o reparar de forma interactiva, `configure-ecc`; para limpiar duplicados, `skill-stocktake`; para recortar contexto, `strategic-compact`.

**Salida**: STACK, DAILY (con evidencia), LIBRARY (con evidencia), PLAN DE INSTALACIÓN y VERIFICACIÓN (conteos, lo eliminado y preguntas abiertas).

---

## Modo E: Recomendador de automatizaciones de Claude Code (de claude-automation-recommender)

**Este modo es de solo lectura**: analiza y recomienda, pero no crea ni modifica archivos. Recomienda 1 o 2 opciones por categoría; si piden una categoría concreta, de 3 a 5. Usa búsqueda web para ir más allá de las tablas y termina diciendo que pueden pedir más.

### E1. Analizar el código
```bash
ls -la package.json pyproject.toml Cargo.toml go.mod pom.xml 2>/dev/null
cat package.json 2>/dev/null | head -50
cat package.json 2>/dev/null | grep -E '"(react|vue|angular|next|express|fastapi|django|prisma|supabase|convex|stripe)"'
ls -la .claude/ CLAUDE.md 2>/dev/null
ls -la src/ app/ lib/ tests/ components/ pages/ api/ 2>/dev/null
```
Señales a capturar: lenguaje y framework, frontend, backend, base de datos, APIs externas (Stripe, OpenAI, AWS), testing, CI/CD, gestor de issues (Linear, Jira) y patrones de documentación (OpenAPI, JSDoc).

### E2. Tablas de recomendación
**MCP**
| Señal | MCP |
|---|---|
| Librerías populares | context7 (documentación en vivo) |
| UI con pruebas | Playwright |
| Supabase / Convex | Supabase MCP / Convex MCP |
| PostgreSQL/MySQL | MCP de base de datos |
| Repo en GitHub | GitHub MCP |
| Linear / Slack / Sentry / Docker / AWS | su MCP respectivo |
| Memoria entre sesiones | Memory MCP |

**Skills** ya instaladas: anthropic-skills:impeccable o ecc-skills:frontend-design-direction (React/Vue/Angular), ecc-commands:feature-dev (planeación de features), ecc-commands:prp-commit o el agente ecc-agents:commit-reviewer (commits), ecc-skills:hookify-rules (reglas de automatización), ecc-commands:skill-create o superpowers:writing-skills (crear skills), cowork-plugin-management:create-cowork-plugin (plugins), y anthropic-skills:docx, xlsx, pptx y pdf (documentos). Para instalar, de los plugins oficiales de Anthropic: `frontend-design` (plugin frontend-design), `commit` (plugin commit-commands), `writing-rules` (plugin hookify) y `skill-development` (plugin plugin-dev). Skills a crear según la señal: api-doc (rutas API), create-migration (base de datos), gen-test (pruebas), new-component (librería de componentes), pr-check (PRs), release-notes (releases), project-conventions (estilo) y setup-dev (onboarding).
Invocación: `disable-model-invocation: true` deja la skill solo para el usuario (úsalo cuando tiene efectos secundarios: deploy, commit, enviar); `user-invocable: false` la deja solo para Claude (conocimiento de fondo); si omites ambos, la invocan los dos.

**Hooks**
| Señal | Hook |
|---|---|
| Prettier | PostToolUse: autoformato |
| ESLint/Ruff | PostToolUse: autolint |
| TypeScript | PostToolUse: chequeo de tipos |
| Carpeta de tests | PostToolUse: correr tests relacionados |
| `.env` / lockfiles | PreToolUse: bloquear edición |
| Código sensible | PreToolUse: pedir confirmación |

**Subagentes** ya instalados: ecc-agents:code-reviewer (más de 500 archivos), ecc-agents:security-reviewer (auth o pagos), ecc-agents:doc-updater (documentar una API), ecc-agents:performance-optimizer (rendimiento crítico), ecc-agents:a11y-architect (accesibilidad) y ecc-agents:tdd-guide o ecc-agents:pr-test-analyzer (faltan pruebas). Si el repo necesita uno a su medida, se crea en `.claude/agents/`.

**Plugins**: un bundle de skills núcleo (productividad), las skills de documentos, el plugin frontend-design (para instalar) y mcp-builder (para construir herramientas de IA; hoy está como skill del proyecto FinceptTerminal).

Cuándo conviene cada tipo: **MCP** para servicios externos, documentación, navegador o herramientas del equipo; **skills** para flujos o prompts que se repiten, plantillas y scripts, o acciones con `/nombre`; **hooks** para acciones repetidas tras editar, protecciones y validaciones; **subagentes** para expertise específica, revisión en paralelo o chequeos de fondo; **plugins** para varias skills relacionadas o para estandarizar en un equipo.

Tips: subir `.mcp.json` al repo para compartirlo; `--mcp-debug` para depurar; `gh` y Playwright como prerrequisitos; modo headless en CI (`claude -p "…" --output-format stream-json`); permisos en `.claude/settings.json`.

### E3. Salida
Perfil del código (tipo, framework, librerías clave) y luego, por categoría (MCP, Skills, Hooks, Subagentes): nombre, por qué (basado en lo detectado) y dónde o cómo instalarlo. Omite las categorías irrelevantes. Cierra con "¿Quieres más opciones de alguna categoría o ayuda para implementarlas?".

---

## Modo F: Router de negocio (de smb-router)

Es la recepción del plugin Small Business: **no hace el trabajo, enruta**. Todas las skills de este modo viven en ese plugin, así que en la sesión aparecen como `small-business:<nombre>` (por ejemplo, `small-business:plan-payroll`). Sin el plugin instalado, este modo no aplica: dilo y ofrece hacerlo sin skill. Recomienda **una sola cosa**, con una frase de por qué, y pide confirmación antes de ejecutar. Si el pedido abarca dos, nombra primero el más urgente y menciona el siguiente.

### F1. Contexto
Busca el contexto del negocio guardado (industria, problemas, herramientas conectadas). Si no existe y el usuario es nuevo, sugiere `smb-onboard`, sin forzarlo si ya trae un pedido concreto.

### F2. Tabla de enrutamiento
**Dinero y caja**
| El dueño dice algo como… | Enrutar a |
|---|---|
| "¿Alcanzo para la nómina?" / "la caja está apretada" | `/plan-payroll` |
| Pronóstico de caja / runway / próximo mes | `cash-flow-snapshot` |
| Cerrar el mes / cierre / conciliar / paquete de cierre | `/close-month` |
| Solo conciliar, sin paquete / qué falta en los libros / duplicados | `month-end-prep` |
| Pagar facturas de proveedores, de la bandeja de entrada al pago | `/pay-the-bills` |
| Codificar facturas sin pagar todavía | `ap-processor` |
| Correr nómina / hojas de horas | `payroll-prep` |
| "¿Quién me debe?" / facturas vencidas | `invoice-chase` |
| Márgenes / ¿subir precios? | `content-strategy` |
| Impuestos / 1099 / pagos trimestrales / apartar para impuestos | `/tax-prep` |
| Libros ya cerrados, solo los 1099 o el estimado | `tax-season-organizer` |
| Hazme un reporte / KPIs | `report-builder` |
| Reportes recurrentes programados | `/report-pack` |

**Ventas y crecimiento**
| El dueño dice algo como… | Enrutar a |
|---|---|
| Encuéntrame clientes / lista de prospectos / leads | `lead-finder` |
| Escribe este outreach / correo en frío / secuencia | `outreach-composer` |
| Los leads se enfrían / responder rápido | `speed-to-lead` |
| Rankear leads / ¿a quién llamo primero? (sin bloques de calendario) | `lead-triage` |
| Lista de llamadas / a quién llamo hoy / bloquear tiempo | `/call-list` |
| Cotizar / propuesta / licitación / RFP | `proposal-builder` |
| Llenar el embudo de punta a punta | `/grow-pipeline` |
| Recuperar clientes inactivos | `/reactivate` |
| Resumen semanal de crecimiento | `/marketing-monday` |
| Actualizar el CRM / registrar llamada | `crm-autopilot` |
| ¿Funciona mi marketing? / ROI / embudo / competencia | `growth-pulse` |
| ¿Qué promuevo? | `content-strategy` |
| Hacer contenido / posts / calendario | `social-content-engine` |
| Ejecutar un brief ya aprobado | `canva-creator` |
| Mis anuncios / gasto en ads | `ad-manager` |
| Aparecer en Google / búsqueda con IA / SEO | `seo-ai-visibility` |
| Becas / licitaciones de gobierno | `grant-rfp-writer` |

**Clientes y reputación**: reseñas, qué dicen los clientes o churn van a `review-reputation`; un cliente molesto o un correo enojado van a `ticket-deflector`; revisar pedidos en riesgo va a `ticket-deflector` (modo order-triage).

**Operación y personal**: el correo va a `inbox-manager`; "prepara mi día" va a `business-pulse`; reordenar o stock va a `/restock` (solo análisis: `inventory-planner`); una vacante o "necesito contratar" va a `job-post-builder`; evaluar candidatos va a `hiring-screener`; revisar un contrato o NDA va a `contract-review`.

**Inteligencia de negocio**: "¿cómo va el negocio?" o "ponme al día" va a `business-pulse`; el brief del lunes o "empezar la semana" va a `/monday-brief`; el resumen del viernes va a `business-pulse` (preset viernes).

**Construir lo propio**: "hago esto cada semana" o "automatízalo" va a `build-agent`; un rebranding va a `brand-style`; conectar el ERP o una herramienta no soportada va a `build-connector`.

### F3. Desambiguación
- **Comando vs skill**: el comando gana en las frases compartidas, y la skill sola solo cuando dicen "solo este paso". Los pares son `/close-month`↔`month-end-prep`, `/monday-brief`↔`business-pulse`, `/call-list`↔`lead-triage` y `/tax-prep`↔`tax-season-organizer`. Una frase de impuestos nunca salta directo a tax-season-organizer, salvo que digan que los libros ya están cerrados.
- **Hacer vs automatizar**: las palabras de tarea van a la skill que hace el trabajo; las palabras de automatización ("hazlo automático", "cada mes") van a `build-agent`.
- **Contenido**: con un brief aprobado en mano, `canva-creator`; todo lo demás, `social-content-engine`. Si no está claro, pregunta si ya existe el brief.
- **Contratación**: empieza en `job-post-builder` y, cuando llegan solicitudes, sigue en `hiring-screener`.

### F4. "¿Qué puedes hacer?"
Sin contexto guardado, ve a `smb-onboard`. Con contexto, responde por grupos, empezando por el que coincide con sus problemas:
- **Tu dinero**: /plan-payroll, /close-month, /pay-the-bills, report-builder, invoice-chase, /tax-prep.
- **Tu crecimiento**: /grow-pipeline, speed-to-lead, proposal-builder, crm-autopilot, /marketing-monday, social-content-engine.
- **Tus clientes**: review-reputation, ticket-deflector, /reactivate.
- **Tu semana**: /monday-brief, business-pulse, inbox-manager.
- **Construye lo tuyo**: build-agent, build-connector.

### F5. Conectores
1. **Lo ya conectado gana siempre.** No recomiendes conectar algo nuevo si uno conectado cubre el trabajo.
2. **Dos fuentes conectadas de la misma categoría**: pregunta cuál usar con opción múltiple (una línea por opción, describiendo qué contiene, sin rankearlas). Recuerda la respuesta durante la sesión. Todos los totales salen de la fuente elegida, nunca sumados entre ambas.
3. **Si falta el conector**: nombra la recomendación y el bloqueo por categoría ("necesita un ledger y tu correo"), ofrece la alternativa (CSV, texto pegado, correo reenviado o investigación web) y di de antemano qué obtendrá y qué no. Si no hay conector para su herramienta, ofrece `build-connector`.
4. **Nunca recomiendes un proveedor sobre otro**: habla de categorías ("un ledger", "un CRM"), no de productos.

### F6. Empates y sin coincidencia
Gana la urgencia (la caja va antes que el marketing; las quejas, antes que el pipeline), luego el alcance más chico, y si sigue el empate, una pregunta con dos opciones como máximo. Sin coincidencia: revisa si sirve `build-agent`; si no, dilo claramente y da el resumen de F4. Nunca prometas una capacidad que no existe.

---

## Errores generales a evitar
- Correr todos los modos "por si acaso".
- Meter skills que no aportan al resultado solo para que el plan se vea completo, o dejar fuera una que lo mejoraría por ahorrar pasos.
- Recomendar skills que no están en la sesión sin marcarlas como "para instalar".
- Instalar algo externo sin leerlo ni pedir permiso.
- Elegir por el nombre llamativo sin leer la descripción.
- Ejecutar algo con efectos (instalar, enviar, pagar) sin confirmación del usuario.