---
name: "diagnostico-divisas"
description: "Diagnóstico de divisas del comité: asigna divisa_volatil y señales cambiarias de desequilibrio_macro con evidencia, mide la exposición de la empresa al tipo de cambio y el efecto peso-dólar."
---

# Diagnóstico de divisas del comité

Complementa a `diagnostico-macro` en el paso 3 del `selector-estrategia`. Entrega etiquetas del vocabulario de `conocimiento/estrategias/00_indice.md` con evidencia y alimenta los filtros de Taleb y Swensen. Es material de estudio: nunca escribas "compra" ni "vende", ni sugieras operaciones, coberturas con derivados o apalancamiento.

## Cuándo usarla
- La empresa vende, compra o se endeuda en otra moneda (exportadoras, importadoras, emisoras con deuda en dólares, empresas de mercados emergentes).
- El activo estudiado es una divisa, un ETF de otro país o un activo cotizado en moneda distinta al dólar.
- El selector considera a Stuhlberger (`divisa_volatil`) o a Soros (desequilibrios cambiarios).
- Siempre que el caso se compare contra su índice en otra moneda: el criterio A/B mide el retorno en la misma moneda.

## Reglas fijas (no cambiarlas durante la prueba A/B)
1. Solo etiquetas del vocabulario; lo demás va en "Notas".
2. Evidencia = cifra + fuente + fecha del dato. El tipo de cambio y las reservas se confirman con dos fuentes.
3. Umbral o nada. Si falta el dato, va a "Faltantes". Si las señales chocan, va a "Señales mixtas" sin etiqueta.
4. Cotización explícita: escribe siempre el par en el mismo sentido (por ejemplo USD/MXN = pesos por dólar) y di si "sube" significa que el peso se deprecia.
5. Los tipos forward no son pronósticos: la diferencia entre forward y spot refleja el diferencial de tasas, no lo que el mercado espera.

## Modos de trabajo
- **Domingo:** solo WebSearch y WebFetch. Sin código y sin la SEC.
- **Tiempo real:** puedes descargar series (FRED `DEXMXUS`, Banxico SIE) y calcular la volatilidad realizada y los percentiles con Python.
  - **Script:** `scripts/tablero_fred.py` (solo biblioteca estándar) descarga de FRED y aplica los umbrales de esta skill sin cambiarlos. Uso: `python scripts/tablero_fred.py divisas --par DEXMXUS --intervencion si|no` (otros pares: `DEXUSEU`, `DEXJPUS`, `DEXCAUS`…; el script conoce el sentido de cotización de cada uno). Lo que FRED no tiene queda en "Faltantes" o entra por argumentos; nunca se adivina. Sale en el formato de Entrega (`--fragmento` da el JSON para `diagnostico.json`; `--fecha AAAA-MM-DD` reconstruye otra fecha de corte). Cómo mide lo que la tabla no precisa está al inicio del script. Revisa la evidencia y confirma los datos clave con una segunda fuente (regla 2) antes de entregar.
  - Si el entorno no deja salir a `fred.stlouisfed.org` (en claude.ai depende de la configuración de red de la ejecución de código), baja cada CSV con WebFetch, guárdalo como `<carpeta>/<SERIE>.csv` y corre el script con `--datos <carpeta>`.

## Umbrales por etiqueta

| Etiqueta | Se pone si… | Datos y fuente sugerida |
|---|---|---|
| `divisa_volatil` | Al menos 1 de: volatilidad realizada a 1 mes del tipo de cambio contra el dólar en el percentil 80 o más de los últimos 5 años; movimiento > 10% en 3 meses; depreciación > 5% en un mes; intervención del banco central o anuncio de controles de capital en los últimos 3 meses | Banxico (FIX, SIE), FRED, bancos centrales, FMI |
| `desequilibrio_macro` (aporte cambiario) | Cuenta como **una** de las señales que pide `diagnostico-macro` si se cumple al menos 2 de: tipo de cambio real efectivo > 20% sobre su promedio de 10 años; déficit de cuenta corriente > 4% del PIB; reservas < 100% de la deuda externa de corto plazo (regla de Guidotti-Greenspan) o bajo el rango adecuado del FMI (métrica ARA); régimen de tipo de cambio fijo o administrado bajo presión (reservas cayendo 3 meses seguidos) | BIS (REER), FMI (ARA, Artículo IV), bancos centrales |

La etiqueta `desequilibrio_macro` se decide una sola vez, en `diagnostico-macro`, sumando este aporte a las demás señales.

## Proceso

1. **Divisas relevantes.** Lista las monedas en que la empresa vende, compra insumos y tiene deuda (informe anual, nota de riesgos de mercado). Agrega la moneda en que se mide el resultado (la del índice de referencia) y, aparte, el peso mexicano si el usuario invierte desde pesos.
2. **Estado del tipo de cambio.** Nivel actual, cambio a 1, 3 y 12 meses, volatilidad a 1 mes y su percentil a 5 años.
3. **Fundamentos** (cada uno con su horizonte; no mezcles horizontes):

   | Marco | Horizonte | Qué mirar |
   |---|---|---|
   | Paridad de poder de compra / tipo de cambio real | 3 a 10 años | REER del BIS frente a su promedio de 10 años; diferencial de inflación |
   | Diferencial de tasas y carry | 3 a 12 meses | Tasa real de cada banco central; diferencial en pp. Las monedas de carry (como el peso) suelen apreciarse en calma y caer de golpe en episodios de aversión al riesgo |
   | Balanza de pagos | 1 a 3 años | Cuenta corriente, inversión extranjera directa (estable) frente a flujos de cartera (volátiles), remesas, reservas |
   | Ciclo del dólar | 6 a 24 meses | Índice amplio del dólar (FRED `DTWEXBGS`): un dólar fuerte y al alza presiona a las monedas emergentes |
   | Posicionamiento | Semanas | CFTC COT del par (por ejemplo, futuros del peso en el CME): posiciones especulativas extremas aumentan el riesgo de reversa |

4. **Riesgos de evento.** Elecciones, reformas, revisiones comerciales (por ejemplo, del T-MEC), aranceles, calificación soberana y reuniones de los bancos centrales en los próximos 90 días. Van a "Notas" y al filtro de Taleb.
5. **Exposición de la empresa.**
   - % de ventas y de costos en moneda extranjera; deuda en moneda extranjera y si está cubierta.
   - Sensibilidad aproximada: si la moneda local se deprecia 10%, ¿suben o bajan las utilidades? Estímalo solo con datos del informe; si la empresa publica su propia sensibilidad, usa esa.
   - Deuda en dólares sin cobertura con ingresos en moneda local = riesgo de cola. Va a Taleb y, si el balance ya es débil, a la evidencia de `deuda_alta` en el diagnóstico interno.
6. **Efecto en la medición (peso-dólar).** El criterio A/B compara la empresa y su índice en la misma moneda, así que el tipo de cambio no altera ese resultado. Pero si el usuario mide su capital en pesos, el rendimiento en pesos = (1 + rendimiento en dólares) × (1 + variación de USD/MXN) − 1. Anótalo en "Notas" cuando la variación del tipo de cambio en el periodo sea mayor a 5%.
7. **Filtros.**
   - Taleb: ¿una devaluación brusca o controles de capital romperían la tesis? ¿Hay riesgo de ruina por deuda en otra moneda?
   - Swensen: ¿cuánto del portafolio queda expuesto a una sola moneda? ¿La exposición diversifica o concentra el riesgo?

## Entrega

```markdown
## Diagnóstico de divisas — <caso> — <fecha>
Par(es) y sentido de cotización: …

### Estado del tipo de cambio
| Par | Nivel | 1 m | 3 m | 12 m | Vol. 1 m (percentil 5 años) | Fuente y fecha |

### Fundamentos por horizonte
…

### Exposición de la empresa
Ventas / costos / deuda en moneda extranjera: … · Sensibilidad: …

### Etiquetas asignadas
- `divisa_volatil`: cifra — fuente — fecha

### Aporte a desequilibrio_macro (para diagnostico-macro)
Señales cambiarias cumplidas: … de 4

### Filtros (Taleb, Swensen)
…

### Señales mixtas, Faltantes y Notas
…
```

## Fuentes confiables
- Banxico (FIX, SIE, reservas, encuesta de expectativas), FRED (`DEXMXUS`, `DTWEXBGS`), Reserva Federal.
- BIS (tipo de cambio real efectivo), FMI (Artículo IV, métrica ARA, WEO), Banco Mundial.
- CFTC (Commitments of Traders), CME (futuros de divisas).
- Informe anual y reportes trimestrales de la empresa (nota de riesgos de mercado e instrumentos financieros).
- Prensa financiera solo como contexto o segunda fuente.

## Errores a evitar
- Confundir el sentido de la cotización (USD/MXN frente a MXN/USD).
- Leer el forward como pronóstico.
- Juzgar con el marco de un horizonte (PPP a varios años) una pregunta de otro (las próximas semanas).
- Olvidar que el carry acumula ganancias lentas y pérdidas repentinas.
- Inventar una sensibilidad cambiaria que la empresa no publica sin decir que es estimación.

---
Adaptado para el proyecto Quant Finance Research a partir de skills con licencia MIT: currencies-and-fx (joellewis/finance_skills), fx-fundamentals (brainbytes-dev/everything-claude-trading) y global-macro (HKUDS/Vibe-Trading).