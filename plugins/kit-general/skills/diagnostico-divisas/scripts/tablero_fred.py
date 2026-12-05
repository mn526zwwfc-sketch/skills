#!/usr/bin/env python3
"""Tablero FRED para las skills diagnostico-macro, -divisas y -materias-primas.

Descarga series públicas de FRED (sin clave) y aplica los umbrales de las skills tal
como están escritos. No los cambia: durante la prueba A/B del selector-estrategia los
umbrales son fijos. Lo que FRED no tiene (r*, PMI, FedWatch, QE/QT, AAII, CNN, BIS,
FMI, intervenciones cambiarias) entra por argumentos o queda en "Faltantes".

Solo biblioteca estándar. Material de estudio: describe el estado, no recomienda
operaciones.

Cómo mide lo que la skill no precisa (los umbrales no cambian):
- Inflación general y subyacente: PCE (la meta de la Fed se define sobre él); el IPC va
  al tablero como segunda fuente.
- "Subyacente subiendo 3 meses seguidos": la variación anual subió en cada uno de los
  últimos 3 meses.
- Tasa real: DFF menos PCE subyacente a/a. Las cifras derivadas se redondean a 2
  decimales antes de compararse, como publica FRED.
- Crecimiento potencial: variación anual de GDPPOT (CBO) en el mismo trimestre del
  último PIB publicado; nunca sus proyecciones.
- "Recortando" o "subiendo": sentido del último cambio de la tasa objetivo (DFEDTARU)
  en los últimos 6 meses (regla 5). QE o QT no se deduce: entra con --balance.
- cambio_politica_monetaria: solo se detecta el giro de la tasa objetivo; el resto de
  sus vías (QT, FedWatch) queda en Faltantes si no hubo giro.
- Divisas: volatilidad a 1 mes = 21 días hábiles; "depreciación > 5% en un mes" = el
  último mes.
- Materias primas: volatilidad a 30 días = datos de los últimos 30 días naturales;
  su promedio de 1 año = media de esa volatilidad, día a día, en los últimos 365 días.
- Una etiqueta con condiciones en O se asigna con una sola verdadera; si las demás no
  se pueden medir y ninguna es verdadera, queda en Faltantes, nunca en "no".

    python tablero_fred.py macro --r-estrella 0.8 --pmi 52.1,51.4,50.9
    python tablero_fred.py divisas --par DEXMXUS
    python tablero_fred.py materias --serie DCOILWTICO
    python tablero_fred.py macro --fecha 2024-06-30 --json
"""
import argparse
import bisect
import csv
import datetime as dt
import io
import json
import math
import os
import statistics
import sys
import urllib.request

FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}"
META_INFLACION_EEUU = 2.0  # meta de la Fed, definida sobre el PCE

ASIGNADA, NO, FALTANTE, NO_APLICA = "asignada", "no", "faltante", "no aplica"


# ---------------------------------------------------------------- datos

class Serie:
    """Observaciones (fecha, valor) ordenadas, cortadas en la fecha de corte."""

    def __init__(self, sid, obs):
        self.id = sid
        self.obs = sorted(obs)
        self.fechas = [d for d, _ in self.obs]

    def en(self, fecha):
        """Última observación en o antes de `fecha`, o None."""
        i = bisect.bisect_right(self.fechas, fecha)
        return self.obs[i - 1] if i else None

    def ultimo(self):
        return self.obs[-1] if self.obs else None

    def desde(self, fecha):
        return [(d, v) for d, v in self.obs if d >= fecha]


def leer_csv(texto, sid):
    filas = csv.reader(io.StringIO(texto))
    next(filas, None)  # observation_date,SERIE
    obs = []
    for fila in filas:
        if len(fila) < 2 or fila[1] in ("", "."):
            continue
        obs.append((dt.date.fromisoformat(fila[0]), float(fila[1])))
    return obs


class Fuente:
    """Lee de FRED o, si se da `carpeta`, de <carpeta>/<SERIE>.csv (pruebas y caché)."""

    def __init__(self, corte, carpeta=None, guardar=None):
        self.corte, self.carpeta, self.guardar = corte, carpeta, guardar
        self.errores = {}

    def serie(self, sid):
        try:
            if self.carpeta:
                with open(os.path.join(self.carpeta, sid + ".csv"), encoding="utf-8") as f:
                    texto = f.read()
            else:
                with urllib.request.urlopen(FRED_CSV.format(sid), timeout=30) as r:
                    texto = r.read().decode("utf-8")
                if self.guardar:
                    os.makedirs(self.guardar, exist_ok=True)
                    with open(os.path.join(self.guardar, sid + ".csv"), "w", encoding="utf-8") as f:
                        f.write(texto)
            obs = [(d, v) for d, v in leer_csv(texto, sid) if d <= self.corte]
            if not obs:
                raise ValueError("sin datos hasta la fecha de corte")
            return Serie(sid, obs)
        except Exception as e:  # la serie queda como faltante, no se inventa
            self.errores[sid] = str(e)
            return None


# ---------------------------------------------------------------- utilidades

def meses_atras(fecha, n):
    y, m = divmod(fecha.year * 12 + fecha.month - 1 - n, 12)
    m += 1
    ultimo_dia = (dt.date(y + m // 12, m % 12 + 1, 1) - dt.timedelta(days=1)).day
    return dt.date(y, m, min(fecha.day, ultimo_dia))


def mismo_mes(a, b):
    return (a.year, a.month) == (b.year, b.month)


def variacion_anual(s, fecha):
    """% contra el dato del mismo mes un año antes (series mensuales o trimestrales)."""
    if s is None:
        return None
    a = s.en(fecha)
    if a is None:
        return None
    objetivo = meses_atras(a[0], 12)
    b = s.en(objetivo)
    if b is None or not mismo_mes(b[0], objetivo):
        return None
    return round((a[1] / b[1] - 1) * 100, 2), a[0]


def nivel(s, fecha):
    o = s.en(fecha) if s else None
    return (o[1], o[0]) if o else None


def vol_realizada(precios):
    """Desviación estándar anualizada de los rendimientos logarítmicos, en %."""
    r = [math.log(b / a) for a, b in zip(precios, precios[1:]) if a > 0 and b > 0]
    return statistics.stdev(r) * math.sqrt(252) * 100 if len(r) >= 2 else None


def fmt(x, dec=2):
    return "—" if x is None else f"{x:.{dec}f}"


def evidencia(cifra, fuente, fecha):
    return f"{cifra} — FRED {fuente} — {fecha.isoformat()}"


# ---------------------------------------------------------------- reglas

def regla_o(partes):
    """Etiqueta con condiciones en O: basta una verdadera; un faltante impide decir no."""
    if any(v is True for v in partes.values()):
        return ASIGNADA
    if any(v is None for v in partes.values()):
        return FALTANTE
    return NO


def regla_y(partes):
    """Etiqueta con condiciones en Y: basta una falsa para decir no."""
    if any(v is False for v in partes.values()):
        return NO
    if any(v is None for v in partes.values()):
        return FALTANTE
    return ASIGNADA


class Resultado:
    def __init__(self, titulo, corte):
        self.titulo, self.corte = titulo, corte
        self.tablero = []   # (dato, último, 3 m, 12 m, fuente y fecha)
        self.etiquetas = {}  # nombre -> (estado, evidencia o motivo)
        self.notas = []

    def etiqueta(self, nombre, estado, texto):
        self.etiquetas[nombre] = (estado, texto)

    def por_estado(self, estado):
        return {k: t for k, (e, t) in self.etiquetas.items() if e == estado}

    def a_dict(self):
        return {"etiquetas": self.por_estado(ASIGNADA), "faltantes": self.por_estado(FALTANTE),
                "no_cumplen": self.por_estado(NO), "no_aplican": self.por_estado(NO_APLICA),
                "tablero": [dict(zip(("dato", "ultimo", "hace_3m", "hace_12m", "fuente"), f))
                            for f in self.tablero],
                "notas": self.notas, "fecha_corte": self.corte.isoformat()}

    def markdown(self):
        out = [f"## {self.titulo} — corte {self.corte.isoformat()}", "",
               "### Tablero", "| Dato | Último | Hace 3 m | Hace 12 m | Fuente y fecha |",
               "|---|---|---|---|---|"]
        out += ["| " + " | ".join(f) + " |" for f in self.tablero]
        for titulo, estado in (("Etiquetas asignadas", ASIGNADA), ("Faltantes (el script no las puede decidir)", FALTANTE),
                               ("No se cumplen", NO), ("No aplican a este caso", NO_APLICA)):
            items = self.por_estado(estado)
            if items:
                out += ["", f"### {titulo}"] + [f"- `{k}`: {t}" for k, t in items.items()]
        if self.notas:
            out += ["", "### Notas"] + [f"- {n}" for n in self.notas]
        return "\n".join(out)


def fila_nivel(res, nombre, s, unidad=""):
    if s is None:
        res.tablero.append((nombre, "—", "—", "—", "falta"))
        return
    d, v = s.ultimo()
    v3, v12 = nivel(s, meses_atras(d, 3)), nivel(s, meses_atras(d, 12))
    res.tablero.append((nombre, fmt(v) + unidad, fmt(v3 and v3[0]) + unidad,
                        fmt(v12 and v12[0]) + unidad, f"FRED {s.id}, {d.isoformat()}"))


def ultima_anual(s, fecha, intentos=3):
    """Variación anual más reciente que se puede calcular, sin ir más de `intentos` datos atrás.

    Devuelve (valor, fecha, motivo): motivo explica por qué no es el último dato (por ejemplo,
    el IPC de octubre de 2025 no se publicó por el cierre del gobierno federal)."""
    if s is None:
        return None
    recientes = [d for d in s.fechas if d <= fecha][-intentos:]
    for d in reversed(recientes):
        a = variacion_anual(s, d)
        if a:
            motivo = None if d == recientes[-1] else (
                f"{recientes[-1]} no tiene dato de 12 meses antes ({meses_atras(recientes[-1], 12)})")
            return a[0], a[1], motivo
    return None


def fila_anual(res, nombre, s):
    a = ultima_anual(s, s.ultimo()[0]) if s else None
    if a is None:
        res.tablero.append((nombre, "—", "—", "—", "falta"))
        return
    v, d, motivo = a
    v3, v12 = variacion_anual(s, meses_atras(d, 3)), variacion_anual(s, meses_atras(d, 12))
    res.tablero.append((nombre, fmt(v) + "%", fmt(v3 and v3[0]) + "%", fmt(v12 and v12[0]) + "%",
                        f"FRED {s.id} (a/a), {d.isoformat()}" + (f"; {motivo}" if motivo else "")))


def cambios_tasa(s):
    """Fechas y sentido (+1 / −1) de cada cambio del límite superior de la tasa objetivo."""
    out = []
    for (_, a), (d, b) in zip(s.obs, s.obs[1:]):
        if b != a:
            out.append((d, 1 if b > a else -1))
    return out


# ---------------------------------------------------------------- macro

SERIES_MACRO = ("DFF", "DFEDTARU", "PCEPI", "PCEPILFE", "CPIAUCSL", "CPILFESL", "GDPC1",
                "GDPPOT", "UNRATE", "SAHMREALTIME", "T10Y2Y", "T10Y3M", "BAMLH0A0HYM2",
                "NFCI", "VIXCLS", "DTWEXBGS", "WALCL")


def macro(fuente, corte, r_estrella=None, pmi=None, balance=None, pais_ventas="us"):
    s = {sid: fuente.serie(sid) for sid in SERIES_MACRO}
    res = Resultado("Tablero macro EE. UU. (FRED)", corte)
    meta = META_INFLACION_EEUU

    fila_nivel(res, "Tasa de fondos federales efectiva", s["DFF"], "%")
    fila_anual(res, "Inflación general PCE", s["PCEPI"])
    fila_anual(res, "Inflación subyacente PCE", s["PCEPILFE"])
    fila_anual(res, "Inflación general IPC (2.ª fuente)", s["CPIAUCSL"])
    fila_anual(res, "Inflación subyacente IPC (2.ª fuente)", s["CPILFESL"])
    fila_anual(res, "PIB real", s["GDPC1"])
    fila_nivel(res, "Desempleo", s["UNRATE"], "%")
    fila_nivel(res, "Regla de Sahm (tiempo real)", s["SAHMREALTIME"])
    fila_nivel(res, "Curva 10 años − 2 años", s["T10Y2Y"], " pp")
    fila_nivel(res, "Curva 10 años − 3 meses", s["T10Y3M"], " pp")
    fila_nivel(res, "Diferencial high yield", s["BAMLH0A0HYM2"], " pp")
    fila_nivel(res, "NFCI (Chicago Fed)", s["NFCI"])
    fila_nivel(res, "VIX", s["VIXCLS"])
    fila_nivel(res, "Dólar amplio", s["DTWEXBGS"])
    fila_nivel(res, "Balance de la Fed (millones USD)", s["WALCL"])

    # Datos derivados
    dff = nivel(s["DFF"], corte)
    sub = variacion_anual(s["PCEPILFE"], corte) if s["PCEPILFE"] else None
    gen = variacion_anual(s["PCEPI"], corte) if s["PCEPI"] else None

    # --- etiquetas que salen del país de ventas
    del_pais = ("tasas_altas", "tasas_bajas", "inflacion_alta", "inflacion_baja",
                "crecimiento_economico_alto", "crecimiento_economico_bajo", "cambio_politica_monetaria")
    if pais_ventas != "us":
        for e in del_pais:
            res.etiqueta(e, NO_APLICA, "sale del país de ventas; usa su banco central e instituto "
                                      "de estadística (México: Banxico e INEGI). EE. UU. queda en el tablero.")
    else:
        # tasas_altas / tasas_bajas: tasa real = DFF − PCE subyacente a/a, contra r* ± 1 pp
        if dff and sub:
            real = round(dff[0] - sub[0], 2)  # 2 decimales, como publica FRED: sin ruido de punto flotante
            ev = (f"tasa real {real:.2f} pp (DFF {dff[0]:.2f} − PCE subyacente {sub[0]:.2f}) — "
                  f"FRED DFF {dff[1]} y PCEPILFE {sub[1]}")
            if r_estrella is None:
                for e in ("tasas_altas", "tasas_bajas"):
                    res.etiqueta(e, FALTANTE, ev + "; falta r* (Fed de Nueva York): pásalo con --r-estrella")
            else:
                ev += f"; r* {r_estrella:.2f} (dado por el usuario)"
                res.etiqueta("tasas_altas", ASIGNADA if real > r_estrella + 1 else NO, ev)
                res.etiqueta("tasas_bajas", ASIGNADA if real < r_estrella - 1 else NO, ev)
        else:
            for e in ("tasas_altas", "tasas_bajas"):
                res.etiqueta(e, FALTANTE, "falta DFF o PCEPILFE")

        # inflacion_alta: general > meta + 1, o subyacente > meta y subiendo 3 meses seguidos
        if gen and sub:
            d = sub[1]
            serie = [variacion_anual(s["PCEPILFE"], meses_atras(d, k)) for k in range(4)]
            subiendo = None if None in serie else all(serie[k][0] > serie[k + 1][0] for k in range(3))
            partes = {"general": gen[0] > meta + 1,
                      "subyacente": None if subiendo is None else (sub[0] > meta and subiendo)}
            ev = (f"PCE general {gen[0]:.2f}%, subyacente {sub[0]:.2f}% "
                  f"({'sube' if subiendo else 'no sube'} 3 meses seguidos), meta {meta:.0f}% — "
                  f"FRED PCEPI y PCEPILFE — {gen[1]}")
            res.etiqueta("inflacion_alta", regla_o(partes), ev)
            res.etiqueta("inflacion_baja", ASIGNADA if gen[0] < meta - 1 else NO, ev)
            ipc = ultima_anual(s["CPIAUCSL"], corte)
            if ipc:
                res.notas.append(f"Segunda fuente: IPC general {ipc[0]:.2f}% ({ipc[1]}"
                                 + (f"; {ipc[2]}" if ipc[2] else "") + "). Las etiquetas usan el "
                                 "PCE porque la meta de la Fed está definida sobre él; si el IPC cae del otro lado "
                                 "de un umbral, valora 'Señales mixtas'.")
        else:
            for e in ("inflacion_alta", "inflacion_baja"):
                res.etiqueta(e, FALTANTE, "falta PCEPI o PCEPILFE")

        # crecimiento: PIB real a/a contra potencial a/a (CBO, mismo trimestre) y PMI
        pib = variacion_anual(s["GDPC1"], corte) if s["GDPC1"] else None
        pot = variacion_anual(s["GDPPOT"], pib[1]) if (pib and s["GDPPOT"]) else None
        pmi_ult = pmi[0] if pmi else None
        if pib and pot:
            ev = (f"PIB real a/a {pib[0]:.2f}% vs potencial {pot[0]:.2f}% (CBO) — FRED GDPC1 y GDPPOT — "
                  f"{pib[1]}" + (f"; PMI {pmi_ult} (dado por el usuario)" if pmi else ""))
            partes = {"pib": pib[0] >= pot[0] + 1, "pmi": None if pmi is None else pmi_ult > 50}
            estado = regla_y(partes)
            res.etiqueta("crecimiento_economico_alto", estado,
                         ev + ("; falta el PMI: pásalo con --pmi" if estado == FALTANTE else ""))
        else:
            res.etiqueta("crecimiento_economico_alto", FALTANTE, "falta GDPC1 o GDPPOT")

        g = s["GDPC1"]
        dos_negativos = None
        if g and len(g.obs) >= 3:
            v = [x for _, x in g.obs[-3:]]
            dos_negativos = v[2] < v[1] < v[0]
        sahm = nivel(s["SAHMREALTIME"], corte)
        partes = {"pib": dos_negativos, "sahm": None if sahm is None else sahm[0] >= 0.5,
                  "pmi": None if (pmi is None or len(pmi) < 3) else all(x < 48 for x in pmi[:3])}
        ev = (f"dos trimestres de PIB negativo: {'sí' if dos_negativos else 'no'}; Sahm "
              f"{fmt(sahm and sahm[0])} (FRED SAHMREALTIME {sahm and sahm[1]})"
              + (f"; PMI últimos 3: {pmi[:3]}" if pmi and len(pmi) >= 3 else ""))
        estado = regla_o(partes)
        res.etiqueta("crecimiento_economico_bajo", estado,
                     ev + ("; falta el PMI de 3 meses para descartarla: --pmi" if estado == FALTANTE else ""))

        # cambio_politica_monetaria: giro de la tasa objetivo en los últimos 3 meses
        cambios = cambios_tasa(s["DFEDTARU"]) if s["DFEDTARU"] else []
        giro = None
        if len(cambios) >= 2:
            (d1, s1), (_, s0) = cambios[-1], cambios[-2]
            giro = s1 != s0 and d1 >= meses_atras(corte, 3)
        if giro:
            res.etiqueta("cambio_politica_monetaria", ASIGNADA,
                         f"la tasa objetivo cambió de sentido el {cambios[-1][0]} — FRED DFEDTARU")
        else:
            res.etiqueta("cambio_politica_monetaria", FALTANTE,
                         "la tasa objetivo no giró en 3 meses (FRED DFEDTARU); faltan las otras vías: inicio o "
                         "fin de QT, reanudar tras anunciar el fin del ciclo, CME FedWatch ≥ 60%")

    # --- etiquetas globales (EE. UU.)
    cambios = cambios_tasa(s["DFEDTARU"]) if s["DFEDTARU"] else []
    reciente = [c for c in cambios if c[0] >= meses_atras(corte, 6)]  # regla 5: dirección de 3 a 6 meses
    sentido = reciente[-1][1] if reciente else 0
    texto_tasa = ({1: "subiendo", -1: "recortando", 0: "sin cambios en 6 meses"}[sentido]
                  + (f" (último cambio {cambios[-1][0]})" if cambios else ""))
    nfci = nivel(s["NFCI"], corte)
    nfci3 = nivel(s["NFCI"], meses_atras(nfci[1], 3)) if nfci else None
    walcl = nivel(s["WALCL"], corte)
    walcl3 = nivel(s["WALCL"], meses_atras(walcl[1], 3)) if walcl else None
    bal_txt = (f"; balance de la Fed {((walcl[0] / walcl3[0]) - 1) * 100:+.1f}% en 3 meses (FRED WALCL)"
               if walcl and walcl3 else "")
    ev_liq = (f"Fed {texto_tasa}; NFCI {fmt(nfci and nfci[0])} (hace 3 m {fmt(nfci3 and nfci3[0])}) — "
              f"FRED DFEDTARU y NFCI — {nfci and nfci[1]}" + bal_txt
              + (f"; balance: {balance} (dado por el usuario)" if balance else
                 "; QE/QT: confírmalo en el H.4.1 o el comunicado y pásalo con --balance"))
    qe = None if balance is None else balance == "qe"
    qt = None if balance is None else balance == "qt"
    afloja = True if sentido == -1 else qe
    aprieta = True if sentido == 1 else qt
    partes_abund = {"politica": afloja, "nfci": None if nfci is None else nfci[0] < 0}
    partes_esc = {"politica": aprieta,
                  "nfci": None if nfci is None else (nfci[0] > 0 or (nfci3 is not None and round(nfci[0] - nfci3[0], 2) >= 0.3))}
    res.etiqueta("liquidez_abundante", regla_y(partes_abund), ev_liq)
    res.etiqueta("liquidez_escasa", regla_y(partes_esc), ev_liq)

    hy = nivel(s["BAMLH0A0HYM2"], corte)
    if hy:
        hy3 = nivel(s["BAMLH0A0HYM2"], meses_atras(hy[1], 3))
        sube = None if hy3 is None else round(hy[0] - hy3[0], 2)
        partes = {"nivel": hy[0] > 6, "alza": None if sube is None else sube > 1.5}
        res.etiqueta("crisis_credito", regla_o(partes),
                     evidencia(f"HY {hy[0]:.2f} pp ({'+' if (sube or 0) >= 0 else ''}{fmt(sube)} en 3 m)",
                               "BAMLH0A0HYM2", hy[1]))
    else:
        res.etiqueta("crisis_credito", FALTANTE, "falta BAMLH0A0HYM2")

    vix = nivel(s["VIXCLS"], corte)
    if vix:
        ev = evidencia(f"VIX {vix[0]:.2f}", "VIXCLS", vix[1])
        res.etiqueta("volatilidad_alta", ASIGNADA if vix[0] > 25 else NO, ev)
        res.etiqueta("volatilidad_baja", ASIGNADA if vix[0] < 15 else NO, ev)
        res.notas.append("Si el selector ya midió la volatilidad del activo, esa decide volatilidad_alta/baja y "
                         "el VIX queda como evidencia; si chocan, va a 'Señales mixtas'.")
    else:
        for e in ("volatilidad_alta", "volatilidad_baja"):
            res.etiqueta(e, FALTANTE, "falta VIXCLS")

    for e, falta in (("mercado_euforico", "CAPE de Shiller, AAII y CNN Fear & Greed"),
                     ("mercado_pesimista", "AAII y CNN Fear & Greed (y la caída del índice)"),
                     ("desequilibrio_macro", "BIS y FMI"),
                     ("mercado_emergente_crecimiento", "clasificación MSCI y WEO del FMI")):
        res.etiqueta(e, FALTANTE, f"fuera de FRED: {falta}")

    # Curva: evidencia para Tetlock, no etiqueta
    c = s["T10Y3M"]
    if c:
        u = c.ultimo()
        ventana = c.desde(meses_atras(u[0], 3))
        if ventana and all(v < 0 for _, v in ventana):
            res.notas.append(f"Curva 10a−3m invertida los últimos 3 meses ({u[1]:.2f} pp, {u[0]}): ha precedido "
                             "recesiones con rezago de 6 a 24 meses. Evidencia para el escenario, no etiqueta.")
        else:
            inicio = meses_atras(u[0], 24)
            hubo = [v for d, v in c.desde(inicio) if v < 0]
            if hubo and u[1] >= 0:
                res.notas.append(f"La curva 10a−3m estuvo invertida en los últimos 24 meses y hoy está en "
                                 f"{u[1]:.2f} pp ({u[0]}): el reempinamiento tras la inversión suele ser el "
                                 "momento de mayor riesgo.")
    res.notas.append("Regla 2: confirma tasa, inflación, PIB y diferencial con una segunda fuente oficial "
                     "antes de entregar.")
    res.notas.append("FRED da la última revisión de cada dato. Para reconstruir lo que se sabía en una fecha "
                     "pasada, usa ALFRED (vintages).")
    return res


# ---------------------------------------------------------------- divisas

USD_POR_LOCAL = {"DEXUSEU", "DEXUSUK", "DEXUSAL", "DEXUSNZ"}


def divisas(fuente, corte, par="DEXMXUS", intervencion=None):
    s = fuente.serie(par)
    res = Resultado(f"Tablero cambiario {par} (FRED)", corte)
    if s is None:
        res.etiqueta("divisa_volatil", FALTANTE, f"falta {par}")
        return res
    local_por_usd = par not in USD_POR_LOCAL
    res.notas.append(f"Sentido: {par} = " + ("moneda local por dólar; sube = la moneda local se deprecia."
                                            if local_por_usd else
                                            "dólares por unidad de moneda local; baja = la moneda local se deprecia."))
    fila_nivel(res, f"Tipo de cambio {par}", s)
    d, v = s.ultimo()
    v1, v3 = s.en(meses_atras(d, 1)), s.en(meses_atras(d, 3))
    cambio = lambda a: round((v / a[1] - 1) * 100, 2) if a else None
    c1, c3 = cambio(v1), cambio(v3)
    deprec1 = None if c1 is None else (c1 if local_por_usd else -c1)

    precios = [x for _, x in s.obs]
    ventana = 21  # un mes de días hábiles
    hist = [(s.obs[i][0], vol_realizada(precios[i - ventana:i + 1]))
            for i in range(ventana, len(precios))]
    hist5 = [x for f, x in hist if f >= meses_atras(d, 60) and x is not None]
    vol, pct = (hist5[-1], sum(x <= hist5[-1] for x in hist5) / len(hist5) * 100) if len(hist5) > 250 else (None, None)

    partes = {"volatilidad": None if pct is None else pct >= 80,
              "movimiento_3m": None if c3 is None else abs(c3) > 10,
              "depreciacion_1m": None if deprec1 is None else deprec1 > 5,
              "intervencion": intervencion}
    ev = (f"vol. 1 m {fmt(vol)}% (percentil {fmt(pct, 0)} de 5 años); cambio 1 m {fmt(c1)}%, 3 m {fmt(c3)}% "
          f"— FRED {par} — {d}")
    estado = regla_o(partes)
    if estado == FALTANTE:
        ev += "; falta saber si hubo intervención o controles de capital en 3 meses: --intervencion si|no"
    res.etiqueta("divisa_volatil", estado, ev)
    res.tablero.append(("Volatilidad realizada 1 m", fmt(vol) + "%", "—", "—", f"percentil {fmt(pct, 0)} en 5 años"))
    res.notas.append("El aporte cambiario a desequilibrio_macro (REER del BIS, cuenta corriente, reservas del FMI) "
                     "no está en FRED: se decide en diagnostico-macro.")
    return res


# ---------------------------------------------------------------- materias primas

def materias(fuente, corte, serie="DCOILWTICO"):
    s = fuente.serie(serie)
    res = Resultado(f"Tablero de materia prima {serie} (FRED)", corte)
    if s is None:
        for e in ("volatilidad_alta", "volatilidad_baja"):
            res.etiqueta(e, FALTANTE, f"falta {serie}")
        return res
    fila_nivel(res, f"Precio {serie}", s)

    def vol30(fin):
        return vol_realizada([v for f, v in s.obs if fin - dt.timedelta(days=30) < f <= fin])

    d = s.ultimo()[0]
    actual = vol30(d)
    anio = [vol30(f) for f in s.fechas if d - dt.timedelta(days=365) < f <= d]
    anio = [x for x in anio if x is not None]
    if actual is None or len(anio) < 150:
        for e in ("volatilidad_alta", "volatilidad_baja"):
            res.etiqueta(e, FALTANTE, f"menos de un año de datos diarios en {serie}")
        return res
    prom = statistics.mean(anio)
    razon = round(actual / prom, 2)
    ev = evidencia(f"vol. 30 días {actual:.1f}% = {razon:.2f} × su promedio de 1 año ({prom:.1f}%)", serie, d)
    res.etiqueta("volatilidad_alta", ASIGNADA if razon > 1.5 else NO, ev)
    res.etiqueta("volatilidad_baja", ASIGNADA if razon < 0.7 else NO, ev)
    res.tablero.append(("Volatilidad realizada 30 días", f"{actual:.1f}%", "—", "—", f"promedio 1 año {prom:.1f}%"))
    res.notas.append("ciclico, evento_catalizador_corto y el aporte a desequilibrio_macro necesitan el informe "
                     "anual, el calendario (OPEP+, WASDE) e inventarios: no salen de FRED.")
    if any(v <= 0 for f, v in s.obs if f > d - dt.timedelta(days=400)):
        res.notas.append("La serie tiene precios ≤ 0 (como el WTI en abril de 2020); esos días se omiten "
                         "del cálculo de volatilidad.")
    return res


# ---------------------------------------------------------------- CLI

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("modo", choices=("macro", "divisas", "materias"))
    p.add_argument("--fecha", type=dt.date.fromisoformat, default=dt.date.today(),
                   help="fecha de corte AAAA-MM-DD (por defecto hoy)")
    p.add_argument("--r-estrella", type=float, help="tasa neutral real estimada, en %% (Fed de Nueva York)")
    p.add_argument("--pmi", help="PMI de EE. UU., del más reciente al más antiguo: 52.1,51.4,50.9")
    p.add_argument("--balance", choices=("qe", "qt", "neutral"), help="lo que hace hoy el balance de la Fed")
    p.add_argument("--pais-ventas", choices=("us", "otro"), default="us",
                   help="'otro' deja tasas, inflación y crecimiento de EE. UU. solo en el tablero")
    p.add_argument("--par", default="DEXMXUS", help="serie FRED del tipo de cambio (divisas)")
    p.add_argument("--intervencion", choices=("si", "no"), help="intervención o controles de capital en 3 meses")
    p.add_argument("--serie", default="DCOILWTICO", help="serie FRED diaria de la materia prima")
    p.add_argument("--datos", help="carpeta con <SERIE>.csv en lugar de descargar de FRED")
    p.add_argument("--guardar", help="carpeta donde guardar los CSV descargados")
    p.add_argument("--json", action="store_true", help="salida completa en JSON")
    p.add_argument("--fragmento", action="store_true", help="solo el fragmento para diagnostico.json")
    a = p.parse_args(argv)

    fuente = Fuente(a.fecha, a.datos, a.guardar)
    if a.modo == "macro":
        pmi = [float(x) for x in a.pmi.split(",")] if a.pmi else None
        res = macro(fuente, a.fecha, a.r_estrella, pmi, a.balance, a.pais_ventas)
    elif a.modo == "divisas":
        res = divisas(fuente, a.fecha, a.par, None if a.intervencion is None else a.intervencion == "si")
    else:
        res = materias(fuente, a.fecha, a.serie)
    for sid, err in fuente.errores.items():
        res.notas.append(f"No se pudo leer {sid}: {err}")

    if a.fragmento:
        print(json.dumps({"etiquetas": res.por_estado(ASIGNADA)}, ensure_ascii=False, indent=2))
    elif a.json:
        print(json.dumps(res.a_dict(), ensure_ascii=False, indent=2))
    else:
        print(res.markdown())
    return 0


if __name__ == "__main__":
    sys.exit(main())
