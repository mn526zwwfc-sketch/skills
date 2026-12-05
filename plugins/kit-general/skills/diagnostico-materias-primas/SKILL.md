---
name: "diagnostico-materias-primas"
description: "Diagnóstico de materias primas del comité (petróleo, gas, oro, cobre, granos): exposición de la empresa, oferta-demanda, inventarios y curva de futuros, con etiquetas del selector y evidencia."
---

# Diagnóstico de materias primas del comité

Complementa a `diagnostico-macro` en el paso 3 del `selector-estrategia`. Entrega etiquetas del vocabulario de `conocimiento/estrategias/00_indice.md` con evidencia y aporta contexto a la estación de Dalio y al filtro de Taleb. Es material de estudio: nunca escribas "compra" ni "vende", ni sugieras operaciones con futuros, apalancamiento o stops.

## Cuándo usarla
- La empresa produce o consume una materia prima de forma importante: petroleras, mineras, gas, agroindustria, aerolíneas, químicas, cementeras, alimentos y bebidas, transporte.
- El activo estudiado es una materia prima o un ETF o fondo que la sigue (oro, petróleo, cobre, granos).
- La estación de Dalio depende de energía o alimentos (inflación por oferta).

## Reglas fijas (no cambiarlas durante la prueba A/B)
1. Solo etiquetas del vocabulario; lo demás va en "Notas".
2. Evidencia = cifra + fuente + fecha del dato. Los precios y los inventarios se confirman con dos fuentes.
3. Umbral o nada. Si falta el dato, va a "Faltantes". Si las señales chocan, va a "Señales mixtas" sin etiqueta.
4. La estacionalidad es contexto, nunca evidencia suficiente para una etiqueta: un año de fundamentos fuertes la borra.
5. Distingue precio spot, precio del futuro y rendimiento de un ETF: no son lo mismo (ver paso 5).

## Modos de trabajo
- **Domingo:** solo WebSearch y WebFetch. Sin código y sin la SEC.
- **Tiempo real:** puedes descargar series (EIA, FRED `DCOILWTICO`, oro del World Gold Council o la LBMA, Banco Mundial Pink Sheet) y calcular volatilidades y promedios con Python.
  - **Script:** `scripts/tablero_fred.py` (solo biblioteca estándar) descarga de FRED y aplica los umbrales de esta skill sin cambiarlos. Uso: `python scripts/tablero_fred.py materias --serie DCOILWTICO` (o `DCOILBRENTEU`, `DHHNGSP`, cualquier serie diaria de precio). Mide `volatilidad_alta` y `volatilidad_baja`; `ciclico`, `evento_catalizador_corto` y el aporte a `desequilibrio_macro` siguen saliendo del informe anual, el calendario y los inventarios. Lo que FRED no tiene queda en "Faltantes" o entra por argumentos; nunca se adivina. Sale en el formato de Entrega (`--fragmento` da el JSON para `diagnostico.json`; `--fecha AAAA-MM-DD` reconstruye otra fecha de corte). Cómo mide lo que la tabla no precisa está al inicio del script. Revisa la evidencia y confirma los datos clave con una segunda fuente (regla 2) antes de entregar.
  - Si el entorno no deja salir a `fred.stlouisfed.org` (en claude.ai depende de la configuración de red de la ejecución de código), baja cada CSV con WebFetch, guárdalo como `<carpeta>/<SERIE>.csv` y corre el script con `--datos <carpeta>`.

## Etiquetas que esta skill puede aportar

| Etiqueta | Se pone si… |
|---|---|
| `ciclico` (interna, empresa) | Más del 30% de las ventas o de los costos depende directamente del precio de una materia prima sin cobertura que lo amortigüe, **o** el margen operativo de la empresa se movió más de 10 pp en los últimos 5 años siguiendo ese precio. Cita el informe anual. |
| `volatilidad_alta` (activo = la materia prima) | Volatilidad realizada a 30 días > 1.5 veces su promedio de 1 año |
| `volatilidad_baja` (activo = la materia prima) | Volatilidad realizada a 30 días < 0.7 veces su promedio de 1 año |
| `evento_catalizador_corto` | En los próximos 30 días hay un evento fechado capaz de mover el precio: reunión de la OPEP+, informe WASDE del USDA, decisión de sanciones o aranceles, temporada de huracanes con producción expuesta en el Golfo de México |
| `desequilibrio_macro` (aporte) | Cuenta como **una** señal para `diagnostico-macro` si el precio real (ajustado por inflación) está en el percentil 95 o más de 20 años **y** los inventarios están más de 15% fuera de su promedio de 5 años, en cualquier dirección |

Como referencia de lo "normal", la volatilidad anual típica es de alrededor de 30% en el petróleo, 50% en el gas natural, 25% en los granos y 15% en el oro. Úsala para el filtro de Van Tharp (riesgo por posición), no como etiqueta.

## Proceso

1. **Mapa de exposición** (si el caso es una empresa).
   - ¿Es productora (sus ingresos suben con el precio), consumidora (sus costos suben) o ambas?
   - % de ventas o de costos ligados al precio; coberturas que reporta (instrumentos, plazo, % cubierto).
   - Costo de producción de la empresa frente al precio actual. Si la empresa está en el cuartil más caro de su industria, un precio bajo la pone en riesgo.
2. **Balance de oferta y demanda.** ¿Hay excedente o déficit y hacia dónde se mueve en el margen?
   - Petróleo: producción y capacidad ociosa de la OPEP+, producción de EE. UU., número de pozos activos (Baker Hughes, adelanta la producción de 3 a 6 meses), demanda de la AIE y la EIA, punto de equilibrio del shale (Dallas Fed Energy Survey).
   - Gas natural: almacenamiento semanal de la EIA frente a su promedio de 5 años, clima, exportaciones de GNL.
   - Oro: tasa real a 10 años (FRED `DFII10`; una tasa real negativa abarata tenerlo y una mayor a 2% lo presiona), índice del dólar, demanda de refugio y compras de bancos centrales (World Gold Council). En el corto plazo pesan más la tasa real y el dólar que la oferta física.
   - Cobre: inventarios en LME y COMEX, demanda de China, oferta minera. El cociente cobre/oro tiende a moverse con la tasa a 10 años de EE. UU. y el precio del cobre suele adelantar a la producción industrial unos meses.
   - Granos: relación inventarios/uso del WASDE, clima en las zonas productoras, cosechas de EE. UU. y Sudamérica.
3. **Inventarios.** Compara el nivel con su promedio de 5 años para la misma época (así se corrige la estacionalidad). Ciclo de inventarios:

   | Fase | Inventario | Precio | Lectura |
   |---|---|---|---|
   | Desacumulación pasiva | ↓ | ↑ | La demanda sorprende; mercado apretándose |
   | Acumulación activa | ↑ | ↑ | Se repone con demanda firme |
   | Acumulación pasiva | ↑ | ↓ | La demanda se enfría; advertencia |
   | Desacumulación activa | ↓ | ↓ | Ajuste de oferta en mercado débil |

   Los inventarios ocultos (bodegas privadas, zonas francas) no se ven: confirma con el precio y la curva.
4. **Curva de futuros.**
   - Contango (futuros más caros que el spot): oferta holgada. Contango profundo (contrato lejano > 5% sobre el cercano) = exceso de oferta.
   - Backwardation (futuros más baratos que el spot): oferta apretada. Backwardation profunda (contrato cercano > 3% sobre el lejano) = escasez o apretón.
   - ¿La curva confirma o contradice el balance del paso 2? Si contradice, va a "Señales mixtas".
5. **Si el activo es un ETF o fondo de futuros.** Rendimiento total = cambio del spot + rendimiento por rolar contratos + rendimiento del colateral. En contango, rolar resta rendimiento cada mes y el ETF puede caer aunque el spot suba. Revisa qué contratos sostiene el fondo y su costo anual.
6. **Validación macro.** ¿El dólar, las tasas reales, los PMI y China apoyan o contradicen lo anterior? Usa los datos de `diagnostico-macro` y no los vuelvas a buscar.
7. **Posicionamiento.** CFTC COT (administradores de dinero): posiciones netas en extremos de 3 años elevan el riesgo de reversa. Va a "Notas" y a Kahneman (¿estamos siguiendo al consenso?).
8. **Filtros.**
   - Dalio: ¿la materia prima empuja la inflación (estanflación por oferta) o refleja demanda (sobrecalentamiento)?
   - Taleb: ¿qué choque raro rompería la tesis (guerra, sanción, huracán, sequía, precios negativos como el WTI en abril de 2020)?
   - Van Tharp: con la volatilidad típica del activo, ¿cuánto se movería una posición en un mes malo?

## Entrega

```markdown
## Diagnóstico de materias primas — <caso> — <fecha>
Materia(s) prima(s): …

### Exposición de la empresa (si aplica)
Productora / consumidora · % ventas o costos · coberturas · costo vs precio

### Balance, inventarios y curva
| Dato | Valor | Referencia (prom. 5 años o percentil) | Fuente y fecha |
Fase del ciclo de inventarios: … · Curva: contango / backwardation (x%) · ¿Coinciden?: …

### Etiquetas asignadas
- `etiqueta`: cifra — fuente — fecha

### Aporte a desequilibrio_macro (para diagnostico-macro)
…

### Filtros (Dalio, Taleb, Van Tharp, Kahneman)
…

### Señales mixtas, Faltantes y Notas (estacionalidad, calendario)
…
```

## Fuentes confiables
- **Energía:** EIA (Weekly Petroleum Status Report, almacenamiento de gas, STEO), OPEP (informe mensual MOMR), AIE (resúmenes públicos del Oil Market Report), Baker Hughes, Dallas Fed Energy Survey.
- **Metales:** World Gold Council, LME, CME/COMEX, Servicio Geológico de EE. UU. (USGS).
- **Agrícolas:** USDA (WASDE), FAO (índice de precios de alimentos).
- **Precios y series largas:** Banco Mundial (Pink Sheet mensual), FRED.
- **Posicionamiento:** CFTC (Commitments of Traders).
- **Empresa:** informe anual y trimestrales (riesgos de mercado, coberturas, costos por unidad).

## Errores a evitar
- Tratar el rendimiento de un ETF de futuros como si fuera el del spot.
- Usar la estacionalidad como si fuera una regla.
- Poner `ciclico` por intuición sin el % de ventas o costos expuesto.
- Mezclar el balance de un mercado regional con el global (WTI frente a Brent, gas de EE. UU. frente a Europa).
- Olvidar que la OPEP+ o una sanción pueden pesar más que los fundamentos.

---
Adaptado para el proyecto Quant Finance Research a partir de skills con licencia MIT: commodity-analysis (HKUDS/Vibe-Trading), commodities (joellewis/finance_skills) y commodities-fundamentals (brainbytes-dev/everything-claude-trading).