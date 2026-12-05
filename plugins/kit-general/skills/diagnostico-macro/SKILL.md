---
name: "diagnostico-macro"
description: "Diagnóstico macro del comité (ciclo, bancos centrales, tasas, crédito, liquidez, sentimiento): asigna etiquetas externas del selector con evidencia y responde los filtros de Dalio y Marks."
---

# Diagnóstico macro del comité

Sirve al paso 3 del `selector-estrategia` (diagnóstico externo). No elige estrategia: entrega etiquetas del vocabulario de `conocimiento/estrategias/00_indice.md`, cada una con evidencia, y responde los filtros de Dalio y Marks. Es material de estudio: nunca escribas "compra" ni "vende", ni sugieras operaciones, apalancamiento o stops.

## Cuándo usarla
- Antes de asignar etiquetas externas a cualquier caso (empresa, índice, ETF, materia prima).
- Cuando el caso dependa de Soros, Druckenmiller, Tudor Jones, Stuhlberger, Klarman (`mercado_pesimista`) o Jhunjhunwala (`crecimiento_economico_alto`).
- Para divisas usa además `diagnostico-divisas`; para materias primas, `diagnostico-materias-primas`.

## Reglas fijas (no cambiarlas durante la prueba A/B)
1. **Solo etiquetas del vocabulario.** Si algo importante no cabe, va en "Notas", nunca como etiqueta nueva.
2. **Evidencia = cifra + fuente + fecha del dato.** Los datos clave (tasa, inflación, PIB, diferenciales de crédito) se confirman con dos fuentes.
3. **Umbral o nada.** Una etiqueta se pone solo si cumple el umbral de abajo. Si el dato falta, va a "Faltantes". Si las señales chocan, va a "Señales mixtas" y no se pone etiqueta.
4. **Qué economía.** Evalúa la economía donde la empresa genera la mayor parte de sus ventas y, siempre, EE. UU. Si la empresa es mexicana o vende sobre todo en México, usa Banxico e INEGI. De qué economía sale cada etiqueta:
   - **País de ventas:** `tasas_*`, `inflacion_*`, `crecimiento_economico_*`, `cambio_politica_monetaria`, `desequilibrio_macro`, `mercado_emergente_crecimiento`.
   - **Mercado donde cotiza el índice de referencia:** `mercado_euforico`, `mercado_pesimista`, `volatilidad_*` (mercado).
   - **Global (EE. UU.):** `liquidez_*` y `crisis_credito`, salvo que el país de ventas tenga su propio dato y este choque con el de EE. UU.; en ese caso, va a "Señales mixtas".
   - Los datos de EE. UU. que no generen etiqueta para el caso van en el tablero y en los filtros (Dalio, Marks).
5. **Dirección más que nivel.** Para la estación de Dalio importa hacia dónde va el dato (últimos 3 a 6 meses), no solo su nivel.
6. **Sin adivinar el futuro.** Describe el estado y las probabilidades, sin fechas ni niveles exactos de lo que vendrá.

## Modos de trabajo
- **Domingo (tarea programada):** solo WebSearch y WebFetch sobre las fuentes de abajo. Sin código y sin la SEC.
- **Tiempo real (cuando el usuario lo pide):** puedes además descargar series como CSV de FRED (`https://fred.stlouisfed.org/graph/fredgraph.csv?id=SERIE`) y calcular promedios o percentiles con Python. Los umbrales son los mismos.
  - **Script:** `scripts/tablero_fred.py` (solo biblioteca estándar) descarga de FRED y aplica los umbrales de esta skill sin cambiarlos. Uso: `python scripts/tablero_fred.py macro --r-estrella <r* de la Fed de Nueva York> --pmi <últimos 3, del más reciente al más antiguo> --balance qe|qt|neutral`; con `--pais-ventas otro`, tasas, inflación y crecimiento de EE. UU. solo van al tablero. Lo que FRED no tiene queda en "Faltantes" o entra por argumentos; nunca se adivina. Sale en el formato de Entrega (`--fragmento` da el JSON para `diagnostico.json`; `--fecha AAAA-MM-DD` reconstruye otra fecha de corte). Cómo mide lo que la tabla no precisa está al inicio del script. Revisa la evidencia y confirma los datos clave con una segunda fuente (regla 2) antes de entregar.
  - Si el entorno no deja salir a `fred.stlouisfed.org` (en claude.ai depende de la configuración de red de la ejecución de código), baja cada CSV con WebFetch, guárdalo como `<carpeta>/<SERIE>.csv` y corre el script con `--datos <carpeta>`.

## Umbrales por etiqueta

| Etiqueta | Se pone si… | Datos y fuente sugerida |
|---|---|---|
| `tasas_altas` | Tasa real de política (tasa objetivo − inflación subyacente anual) > tasa neutral real estimada + 1 pp | Fed (FRED `DFF`, `PCEPILFE`); r* de la Fed de Nueva York; Banxico publica su rango de tasa neutral |
| `tasas_bajas` | Tasa real de política < tasa neutral real − 1 pp | Igual |
| `inflacion_alta` | Inflación general anual > meta + 1 pp, **o** subyacente arriba de la meta y subiendo 3 meses seguidos | BLS/BEA (EE. UU., meta 2%); INEGI INPC (México, meta 3% ± 1) |
| `inflacion_baja` | Inflación general anual < meta − 1 pp, o deflación | Igual |
| `crecimiento_economico_alto` | Variación anual del PIB real (último trimestre contra el mismo de un año antes; no la tasa trimestral anualizada) ≥ crecimiento potencial + 1 pp **y** PMI compuesto o manufacturero > 50 | BEA, GDPNow (Fed de Atlanta), ISM/S&P Global; INEGI e IMEF |
| `crecimiento_economico_bajo` | Dos trimestres de PIB negativo, **o** regla de Sahm activada (FRED `SAHMREALTIME` ≥ 0.5), **o** PMI < 48 por 3 meses | BEA, FRED, INEGI (IGAE) |
| `cambio_politica_monetaria` | El banco central cambió de dirección en los últimos 3 meses (primer recorte tras alzas o al revés, fin o inicio de QT, **o** reanudó movimientos después de haber anunciado el fin de su ciclo), **o** el mercado asigna ≥ 60% a un cambio de dirección en las próximas 2 reuniones | Comunicados de la Fed y Banxico; CME FedWatch |
| `liquidez_abundante` | Banco central recortando o haciendo QE **y** índice de condiciones financieras holgado (Chicago Fed NFCI < 0) | Fed (H.4.1 para el balance), FRED `NFCI` |
| `liquidez_escasa` | Banco central subiendo o haciendo QT **y** condiciones apretadas (NFCI > 0, o subiendo 0.3 en 3 meses) | Igual |
| `crisis_credito` | Diferencial high yield de EE. UU. > 6 pp, **o** sube > 1.5 pp en 3 meses | FRED `BAMLH0A0HYM2` (ICE BofA HY OAS); para emergentes, EMBI o CDS soberanos |
| `volatilidad_alta` (mercado) | VIX > 25 (o VSTOXX > 25 para Europa) | FRED `VIXCLS`, Cboe |
| `volatilidad_baja` (mercado) | VIX < 15 | Igual |
| `mercado_euforico` | Al menos 2 de 3: CAPE de Shiller en el percentil 90 o más de su historia; diferencial alcistas − bajistas de AAII > +20; Fear & Greed de CNN > 75 | Datos de Shiller (Yale), AAII, CNN |
| `mercado_pesimista` | Al menos 2 de 3: AAII < −20; Fear & Greed < 25; caída del índice > 20% desde su máximo con diferencial HY > 5 pp | Igual, más FRED |
| `mercado_euforico` / `mercado_pesimista` fuera de EE. UU. (por ejemplo, el S&P/BMV IPC) | Eufórico, al menos 2 de 3: P/U a 12 meses del índice local en el percentil 90 o más de 10 años; índice local > 25% arriba de su promedio de 200 días; VIX < 13. Pesimista, al menos 2 de 3: P/U en el percentil 10 o menos de 10 años; caída del índice local > 20% desde su máximo; VIX > 25 | Bolsa local (BMV), proveedores del P/U (S&P Dow Jones Indices, Bloomberg, Refinitiv vía prensa), Cboe |
| `desequilibrio_macro` | Al menos 2 de: brecha crédito/PIB del BIS > 10 pp; déficit de cuenta corriente > 4% del PIB financiado con flujos de corto plazo; tipo de cambio real > 20% sobre su promedio de 10 años; deuda pública en trayectoria creciente con diferenciales soberanos ampliándose > 1 pp en 6 meses; un activo en el percentil 95 o más de valuación con crédito acelerándose | BIS (credit-to-GDP gaps, REER), FMI (WEO, Artículo IV), bancos centrales |
| `mercado_emergente_crecimiento` | País clasificado como emergente por MSCI **y** crecimiento potencial ≥ 4% según la proyección a 5 años del FMI (WEO) | MSCI, FMI |

**Fuera de esta skill:** `tendencia_alcista`, `tendencia_bajista`, `mercado_lateral`, `ruptura_precio`, `sobreventa_extrema`, la volatilidad del activo individual y `evento_catalizador_corto` se miden sobre el precio o las noticias del activo, en el resto del diagnóstico del selector. Si el selector ya midió la volatilidad del activo (o `diagnostico-materias-primas` la de una materia prima), esa decide `volatilidad_alta` o `volatilidad_baja` y el VIX queda como evidencia adicional; si chocan, va a "Señales mixtas". Sí anota en "Notas" el calendario macro de los próximos 30 días (reuniones de la Fed y Banxico, IPC, empleo), porque puede ser el catalizador.

## Proceso

1. **Tablero de datos.** Para cada economía relevante, junta el último dato y el de hace 3 y 12 meses: tasa de política, inflación general y subyacente, PIB o GDPNow, PMI, desempleo, curva 10 años − 2 años y 10 años − 3 meses (FRED `T10Y2Y`, `T10Y3M`), diferencial HY, NFCI, VIX y el índice del dólar (FRED `DTWEXBGS`).
2. **Estación de Dalio.** Clasifica la dirección del crecimiento (sube o baja frente a lo esperado) y de la inflación (sube o baja). Eso da uno de 4 cuadrantes:

   | Cuadrante | Suele favorecer | Suele castigar |
   |---|---|---|
   | Crecimiento ↑, inflación ↓ | Acciones, crédito corporativo | Oro, efectivo |
   | Crecimiento ↑, inflación ↑ | Materias primas, acciones cíclicas y de valor, emergentes | Bonos nominales largos |
   | Crecimiento ↓, inflación ↑ (estanflación) | Efectivo, bonos ligados a inflación, oro | Acciones, bonos largos |
   | Crecimiento ↓, inflación ↓ | Bonos nominales largos, acciones defensivas | Materias primas, cíclicas |

   Después responde cómo le va a **esta** empresa en ese cuadrante: ¿es cíclica o defensiva? ¿Tiene poder de fijar precios? ¿Su deuda es a tasa fija o variable?
3. **Ciclo de deuda.** Corto plazo: ¿el banco central está apretando o aflojando? Largo plazo: deuda total/PIB, tasas cerca de cero o no, margen fiscal. Una frase con evidencia.
4. **Curva de rendimientos.** Una inversión de 10 años − 3 meses sostenida 3 meses o más ha precedido a las recesiones de EE. UU. con un rezago de 6 a 24 meses. Úsala como evidencia para el escenario de Tetlock, no como etiqueta. El momento de mayor riesgo suele ser cuando la curva vuelve a empinarse después de la inversión.
5. **Transmisión.** Tasa de política → curva → diferenciales de crédito → costo de financiamiento → utilidades → valuación. Señala en qué eslabón está la presión hoy y cuánto tarda en llegar a la empresa (la política monetaria suele tardar de 6 a 18 meses).
6. **Péndulo de Marks.** Con los datos de sentimiento y crédito, ubica el mercado entre miedo y euforia, y di qué piensa el consenso y dónde podría estar equivocado.
7. **Lectura para las estrategias macro** (solo si el selector las considera):
   - Druckenmiller: ¿cuál es el factor dominante? ¿Liquidez, política y precio apuntan al mismo lado? Si no coinciden, dilo.
   - Soros: ¿cuál es la creencia que domina y cuál la realidad? ¿Hay un ciclo que se refuerza a sí mismo (precio → fundamentales → más precio) y qué lo rompería?
   - Tudor Jones y Seykota: el macro solo confirma o contradice la tendencia que mide el selector.
8. **Etiquetas.** Recorre la tabla de umbrales y pon solo las que se cumplen.

## Entrega

```markdown
## Diagnóstico macro — <caso> — <fecha>
Economías evaluadas: <EE. UU. + país de ventas>

### Tablero
| Dato | Último | Hace 3 m | Hace 12 m | Fuente y fecha |

### Estación de Dalio
Cuadrante: … · Evidencia: … · Qué implica para esta empresa: …

### Ciclo de deuda y curva
…

### Péndulo de Marks
…

### Lectura para estrategias macro (si aplica)
…

### Etiquetas asignadas
- `etiqueta`: cifra — fuente — fecha

### Señales mixtas (sin etiqueta)
- …

### Faltantes
- …

### Notas (calendario de 30 días, lo que no cabe en el vocabulario)
- …
```

Y el fragmento para el `diagnostico.json` del selector (se combina con las etiquetas internas):

```json
{"etiquetas": {"tasas_altas": "Tasa real 2.1 pp vs r* 0.8 — FRED DFF y PCEPILFE, NY Fed — oct 2026"}}
```

(La cifra del ejemplo es ilustrativa, no un dato.)

## Fuentes confiables
- **EE. UU.:** FRED, Federal Reserve (comunicados, minutas, H.4.1), BLS, BEA, GDPNow (Fed de Atlanta), r* (Fed de Nueva York), Chicago Fed (NFCI), CME FedWatch, ISM.
- **México:** Banxico (tasa objetivo, tipo de cambio FIX, encuesta de expectativas, informe trimestral), INEGI (PIB, IGAE, INPC), IMEF (PMI), SHCP.
- **Global:** FMI (WEO, Artículo IV), BIS (crédito/PIB, tipo de cambio real), Banco Mundial, BCE, Banco de Japón, OCDE.
- **Sentimiento:** datos de Robert Shiller (Yale), AAII, CNN Fear & Greed.
- Prensa financiera (Reuters, Bloomberg, FT, El Economista, El Financiero) sirve para contexto y como segunda fuente; la cifra sale de la fuente oficial.

## Errores a evitar
- Poner `tasas_altas` solo porque la tasa nominal "se ve alta": cuenta la tasa real frente a la neutral.
- Usar el dato de un país distinto al de las ventas de la empresa.
- Tomar el pronóstico de un analista como dato.
- Llenar la etiqueta con un dato de hace más de 3 meses cuando ya hay uno nuevo.
- Tomar el comunicado de una empresa ("consumo débil") como evidencia macro: la cifra sale del instituto de estadística o del banco central.
- Leer el PIB trimestral anualizado de EE. UU. como si fuera la variación anual.
- Convertir una señal mixta en etiqueta para que alguna estrategia "encaje".

---
Adaptado para el proyecto Quant Finance Research a partir de skills con licencia MIT: macro-analysis y global-macro (HKUDS/Vibe-Trading), central-bank-analysis, yield-curve-analysis y economic-indicators (brainbytes-dev/everything-claude-trading), macro-regime-detector (tradermonty/claude-trading-skills) y las skills de Druckenmiller, Soros y Dalio (questflowai/investorskills).