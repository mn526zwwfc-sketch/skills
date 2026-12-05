"""Pruebas sin red: series sintéticas que caen justo en cada umbral de las skills."""
import datetime as dt
import math
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "diagnostico-macro", "scripts"))
import tablero_fred as tf  # noqa: E402

CORTE = dt.date(2026, 11, 30)


def mensual(desde, hasta, valor):
    """[(primer día de cada mes, valor(i))] de `desde` a `hasta`."""
    out, i, d = [], 0, desde
    while d <= hasta:
        out.append((d, valor(i, d)))
        i += 1
        d = dt.date(d.year + d.month // 12, d.month % 12 + 1, 1)
    return out


def diaria(desde, hasta, valor):
    out, i, d = [], 0, desde
    while d <= hasta:
        if d.weekday() < 5:
            out.append((d, valor(i, d)))
            i += 1
        d += dt.timedelta(days=1)
    return out


def indice_con_inflacion(anual, ultimos=None):
    """Índice mensual con inflación `anual` %; los últimos meses crecen a `ultimos` % anual."""
    g = (1 + anual / 100) ** (1 / 12)
    g2 = (1 + (ultimos or anual) / 100) ** (1 / 12)
    fin = dt.date(2026, 10, 1)
    datos, v = [], 100.0
    for d, _ in mensual(dt.date(2019, 1, 1), fin, lambda i, d: 0):
        datos.append((d, v))
        v *= g2 if (ultimos and d >= dt.date(2026, 7, 1)) else g
    return datos


def trimestral(desde, hasta, valor):
    return [(d, v) for d, v in mensual(desde, hasta, valor) if d.month in (1, 4, 7, 10)]


BASE = {
    "DFF": diaria(dt.date(2024, 1, 1), CORTE, lambda i, d: 4.0),
    "DFEDTARU": diaria(dt.date(2023, 1, 1), CORTE, lambda i, d: 4.25),
    "PCEPI": indice_con_inflacion(2.5),
    "PCEPILFE": indice_con_inflacion(2.5),
    "CPIAUCSL": indice_con_inflacion(2.9),
    "CPILFESL": indice_con_inflacion(3.0),
    "GDPC1": trimestral(dt.date(2019, 1, 1), dt.date(2026, 7, 1), lambda i, d: 20000 * 1.005 ** i),
    # proyecciones hasta 2036, como la serie real de la CBO
    "GDPPOT": trimestral(dt.date(2019, 1, 1), dt.date(2036, 10, 1),
                         lambda i, d: 20000 * (1.0045 ** i if d <= dt.date(2026, 7, 1) else 1.02 ** i)),
    "UNRATE": mensual(dt.date(2024, 1, 1), dt.date(2026, 10, 1), lambda i, d: 4.2),
    "SAHMREALTIME": mensual(dt.date(2024, 1, 1), dt.date(2026, 10, 1), lambda i, d: 0.2),
    "T10Y2Y": diaria(dt.date(2024, 1, 1), CORTE, lambda i, d: 0.5),
    "T10Y3M": diaria(dt.date(2024, 1, 1), CORTE, lambda i, d: 0.4),
    "BAMLH0A0HYM2": diaria(dt.date(2024, 1, 1), CORTE, lambda i, d: 3.0),
    "NFCI": diaria(dt.date(2024, 1, 1), CORTE, lambda i, d: -0.5),
    "VIXCLS": diaria(dt.date(2024, 1, 1), CORTE, lambda i, d: 18.0),
    "DTWEXBGS": diaria(dt.date(2024, 1, 1), CORTE, lambda i, d: 120.0),
    "WALCL": diaria(dt.date(2024, 1, 1), CORTE, lambda i, d: 6.6e6),
}


class Caso(unittest.TestCase):
    def correr(self, cambios=None, faltan=(), modo="macro", **kw):
        series = dict(BASE, **(cambios or {}))
        with tempfile.TemporaryDirectory() as tmp:
            for sid, obs in series.items():
                if sid in faltan:
                    continue
                with open(os.path.join(tmp, sid + ".csv"), "w", encoding="utf-8") as f:
                    f.write(f"observation_date,{sid}\n")
                    f.writelines(f"{d.isoformat()},{v}\n" for d, v in obs)
            fuente = tf.Fuente(kw.pop("corte", CORTE), tmp)
            fn = {"macro": tf.macro, "divisas": tf.divisas, "materias": tf.materias}[modo]
            return fn(fuente, fuente.corte, **kw)

    def estado(self, res, etiqueta):
        return res.etiquetas[etiqueta][0]


class Utilidades(unittest.TestCase):
    def test_csv_salta_valores_faltantes(self):
        obs = tf.leer_csv("observation_date,X\n2026-01-01,1.5\n2026-01-02,.\n2026-01-03,2\n", "X")
        self.assertEqual(obs, [(dt.date(2026, 1, 1), 1.5), (dt.date(2026, 1, 3), 2.0)])

    def test_meses_atras_recorta_fin_de_mes(self):
        self.assertEqual(tf.meses_atras(dt.date(2026, 3, 31), 1), dt.date(2026, 2, 28))
        self.assertEqual(tf.meses_atras(dt.date(2024, 3, 31), 1), dt.date(2024, 2, 29))
        self.assertEqual(tf.meses_atras(dt.date(2026, 1, 15), 13), dt.date(2024, 12, 15))

    def test_reglas_o_y(self):
        self.assertEqual(tf.regla_o({"a": True, "b": None}), tf.ASIGNADA)
        self.assertEqual(tf.regla_o({"a": False, "b": None}), tf.FALTANTE)
        self.assertEqual(tf.regla_o({"a": False, "b": False}), tf.NO)
        self.assertEqual(tf.regla_y({"a": False, "b": None}), tf.NO)
        self.assertEqual(tf.regla_y({"a": True, "b": None}), tf.FALTANTE)
        self.assertEqual(tf.regla_y({"a": True, "b": True}), tf.ASIGNADA)

    def test_vol_realizada(self):
        precios = [100 * math.exp(0.01 * (-1) ** i) for i in range(30)]
        self.assertAlmostEqual(tf.vol_realizada(precios), 0.02 * 1.0174 * math.sqrt(252) * 100, delta=1)


class Macro(Caso):
    def test_base_sin_etiquetas_falsas(self):
        r = self.correr(r_estrella=0.8, pmi=[49.0, 49.5, 50.2], balance="neutral")
        self.assertEqual(r.por_estado(tf.ASIGNADA), {})
        for e in ("tasas_altas", "tasas_bajas", "inflacion_alta", "inflacion_baja", "crisis_credito",
                  "volatilidad_alta", "volatilidad_baja", "crecimiento_economico_alto", "crecimiento_economico_bajo"):
            self.assertEqual(self.estado(r, e), tf.NO, e)

    def test_tasa_real_contra_r_estrella_es_estricta(self):
        # DFF 4.0 − subyacente 2.5 = 1.5 de tasa real
        self.assertEqual(self.estado(self.correr(r_estrella=0.4), "tasas_altas"), tf.ASIGNADA)
        self.assertEqual(self.estado(self.correr(r_estrella=0.5), "tasas_altas"), tf.NO)  # 1.5 > 1.5 es falso
        self.assertEqual(self.estado(self.correr(r_estrella=2.6), "tasas_bajas"), tf.ASIGNADA)
        self.assertEqual(self.estado(self.correr(), "tasas_altas"), tf.FALTANTE)  # sin r*

    def test_inflacion_general_y_subyacente_que_sube(self):
        r = self.correr({"PCEPI": indice_con_inflacion(3.2)})
        self.assertEqual(self.estado(r, "inflacion_alta"), tf.ASIGNADA)
        # subyacente sobre la meta y subiendo 3 meses seguidos, con la general bajo meta + 1
        r = self.correr({"PCEPILFE": indice_con_inflacion(2.3, ultimos=4.0)})
        self.assertEqual(self.estado(r, "inflacion_alta"), tf.ASIGNADA)
        r = self.correr({"PCEPI": indice_con_inflacion(0.8)})
        self.assertEqual(self.estado(r, "inflacion_baja"), tf.ASIGNADA)

    def test_potencial_del_mismo_trimestre_no_proyecciones(self):
        # PIB 2.0% a/a vs potencial 1.8%: no llega a potencial + 1. Las proyecciones de 2036 se ignoran.
        r = self.correr(pmi=[55])
        self.assertEqual(self.estado(r, "crecimiento_economico_alto"), tf.NO)
        self.assertIn("2026-07-01", r.etiquetas["crecimiento_economico_alto"][1])
        rapido = trimestral(dt.date(2019, 1, 1), dt.date(2026, 7, 1), lambda i, d: 20000 * 1.008 ** i)
        self.assertEqual(self.estado(self.correr({"GDPC1": rapido}, pmi=[55]), "crecimiento_economico_alto"), tf.ASIGNADA)
        self.assertEqual(self.estado(self.correr({"GDPC1": rapido}), "crecimiento_economico_alto"), tf.FALTANTE)
        self.assertEqual(self.estado(self.correr({"GDPC1": rapido}, pmi=[50]), "crecimiento_economico_alto"), tf.NO)

    def test_crecimiento_bajo_por_sahm_pib_o_pmi(self):
        sahm = mensual(dt.date(2024, 1, 1), dt.date(2026, 10, 1), lambda i, d: 0.5)
        self.assertEqual(self.estado(self.correr({"SAHMREALTIME": sahm}), "crecimiento_economico_bajo"), tf.ASIGNADA)
        cae = trimestral(dt.date(2019, 1, 1), dt.date(2026, 7, 1),
                         lambda i, d: 20000 * 1.005 ** min(i, 28) * 0.99 ** max(0, i - 28))
        self.assertEqual(self.estado(self.correr({"GDPC1": cae}), "crecimiento_economico_bajo"), tf.ASIGNADA)
        self.assertEqual(self.estado(self.correr(pmi=[47.9, 47.0, 47.5]), "crecimiento_economico_bajo"), tf.ASIGNADA)
        self.assertEqual(self.estado(self.correr(pmi=[48.0, 47.0, 47.5]), "crecimiento_economico_bajo"), tf.NO)
        self.assertEqual(self.estado(self.correr(), "crecimiento_economico_bajo"), tf.FALTANTE)

    def test_giro_de_la_fed_en_3_meses(self):
        def tasa(giro):
            return lambda i, d: 4.5 if d < dt.date(2025, 6, 1) else (4.75 if d < giro else 4.5)
        r = self.correr({"DFEDTARU": diaria(dt.date(2023, 1, 1), CORTE, tasa(dt.date(2026, 10, 1)))})
        self.assertEqual(self.estado(r, "cambio_politica_monetaria"), tf.ASIGNADA)
        r = self.correr({"DFEDTARU": diaria(dt.date(2023, 1, 1), CORTE, tasa(dt.date(2026, 7, 1)))})
        self.assertEqual(self.estado(r, "cambio_politica_monetaria"), tf.FALTANTE)

    def test_credito_por_nivel_o_por_alza(self):
        hy = lambda x: {"BAMLH0A0HYM2": diaria(dt.date(2024, 1, 1), CORTE, lambda i, d: x(d))}
        self.assertEqual(self.estado(self.correr(hy(lambda d: 6.0)), "crisis_credito"), tf.NO)
        self.assertEqual(self.estado(self.correr(hy(lambda d: 6.01)), "crisis_credito"), tf.ASIGNADA)
        alza = hy(lambda d: 3.0 if d < dt.date(2026, 9, 1) else 4.6)
        self.assertEqual(self.estado(self.correr(alza), "crisis_credito"), tf.ASIGNADA)

    def test_liquidez(self):
        recorte = {"DFEDTARU": diaria(dt.date(2023, 1, 1), CORTE,
                                      lambda i, d: 4.5 if d < dt.date(2026, 9, 18) else 4.25)}
        self.assertEqual(self.estado(self.correr(recorte), "liquidez_abundante"), tf.ASIGNADA)
        self.assertEqual(self.estado(self.correr(), "liquidez_abundante"), tf.FALTANTE)  # en pausa, QE sin saber
        self.assertEqual(self.estado(self.correr(balance="qe"), "liquidez_abundante"), tf.ASIGNADA)
        apretado = {"NFCI": diaria(dt.date(2024, 1, 1), CORTE, lambda i, d: -0.5 if d < dt.date(2026, 9, 1) else -0.2)}
        self.assertEqual(self.estado(self.correr(apretado, balance="qt"), "liquidez_escasa"), tf.ASIGNADA)
        self.assertEqual(self.estado(self.correr(balance="qt"), "liquidez_escasa"), tf.NO)

    def test_vix(self):
        vix = lambda x: {"VIXCLS": diaria(dt.date(2024, 1, 1), CORTE, lambda i, d: x)}
        self.assertEqual(self.estado(self.correr(vix(25.0)), "volatilidad_alta"), tf.NO)
        self.assertEqual(self.estado(self.correr(vix(25.1)), "volatilidad_alta"), tf.ASIGNADA)
        self.assertEqual(self.estado(self.correr(vix(14.9)), "volatilidad_baja"), tf.ASIGNADA)

    def test_pais_de_ventas_distinto(self):
        r = self.correr(r_estrella=0.4, pais_ventas="otro")
        self.assertEqual(self.estado(r, "tasas_altas"), tf.NO_APLICA)
        self.assertNotEqual(self.estado(r, "crisis_credito"), tf.NO_APLICA)  # global: sí aplica

    def test_fecha_de_corte_ignora_datos_posteriores(self):
        hy = {"BAMLH0A0HYM2": diaria(dt.date(2024, 1, 1), CORTE,
                                     lambda i, d: 3.0 if d <= dt.date(2026, 6, 30) else 9.0)}
        r = self.correr(hy, corte=dt.date(2026, 6, 30))
        self.assertEqual(self.estado(r, "crisis_credito"), tf.NO)
        self.assertIn("2026-06-30", r.etiquetas["crisis_credito"][1])

    def test_mes_sin_publicar_hace_12_meses(self):
        # El IPC de octubre de 2025 no se publicó: octubre de 2026 no tiene variación anual
        ipc = [(d, v) for d, v in indice_con_inflacion(2.9) if d != dt.date(2025, 10, 1)]
        r = self.correr({"CPIAUCSL": ipc})
        fila = next(f for f in r.tablero if f[0].startswith("Inflación general IPC"))
        self.assertEqual(fila[1], "2.90%")
        self.assertIn("2026-09-01", fila[4])
        self.assertIn("2026-10-01 no tiene dato de 12 meses antes (2025-10-01)", fila[4])
        self.assertTrue(any("2026-10-01 no tiene dato" in n for n in r.notas))

    def test_serie_faltante_no_inventa(self):
        r = self.correr(faltan=("BAMLH0A0HYM2", "VIXCLS"))
        self.assertEqual(self.estado(r, "crisis_credito"), tf.FALTANTE)
        self.assertEqual(self.estado(r, "volatilidad_alta"), tf.FALTANTE)

    def test_fuera_de_fred_siempre_faltante(self):
        r = self.correr()
        for e in ("mercado_euforico", "mercado_pesimista", "desequilibrio_macro", "mercado_emergente_crecimiento"):
            self.assertEqual(self.estado(r, e), tf.FALTANTE)

    def test_markdown_y_fragmento(self):
        r = self.correr({"VIXCLS": diaria(dt.date(2024, 1, 1), CORTE, lambda i, d: 30.0)})
        md = r.markdown()
        self.assertIn("### Etiquetas asignadas", md)
        self.assertIn("`volatilidad_alta`: VIX 30.00 — FRED VIXCLS — 2026-11-30", md)
        self.assertEqual(list(r.a_dict()["etiquetas"]), ["volatilidad_alta"])


class Divisas(Caso):
    def peso(self, salto):
        # ruido pequeño de 0.3% diario por 6 años y un salto final de `salto` % en el último mes
        def v(i, d):
            amp = 0.004 if d < dt.date(2025, 6, 1) else 0.002  # el último año, más tranquilo
            base = 17 * math.exp(amp * (-1) ** i)
            return base * (1 + salto / 100) if d > dt.date(2026, 10, 30) else base
        return {"DEXMXUS": diaria(dt.date(2020, 1, 1), CORTE, v)}

    def test_depreciacion_de_un_mes(self):
        r = self.correr(self.peso(6), modo="divisas")
        self.assertEqual(self.estado(r, "divisa_volatil"), tf.ASIGNADA)

    def test_calma_necesita_saber_de_intervencion(self):
        self.assertEqual(self.estado(self.correr(self.peso(0), modo="divisas"), "divisa_volatil"), tf.FALTANTE)
        r = self.correr(self.peso(0), modo="divisas", intervencion=False)
        self.assertEqual(self.estado(r, "divisa_volatil"), tf.NO)

    def test_par_en_dolares_por_moneda_local(self):
        # euro que pierde 6%: en DEXUSEU eso es una baja
        eur = {"DEXUSEU": diaria(dt.date(2020, 1, 1), CORTE,
                                 lambda i, d: 1.1 * math.exp(0.003 * (-1) ** i) * (0.94 if d > dt.date(2026, 10, 30) else 1))}
        r = self.correr(eur, modo="divisas", par="DEXUSEU", intervencion=False)
        self.assertEqual(self.estado(r, "divisa_volatil"), tf.ASIGNADA)


class Materias(Caso):
    def wti(self, amp_final):
        return {"DCOILWTICO": diaria(dt.date(2025, 1, 1), CORTE, lambda i, d: 70 * math.exp(
            (amp_final if d > dt.date(2026, 10, 31) else 0.01) * (-1) ** i))}

    def test_volatilidad_alta_y_baja(self):
        self.assertEqual(self.estado(self.correr(self.wti(0.02), modo="materias"), "volatilidad_alta"), tf.ASIGNADA)
        self.assertEqual(self.estado(self.correr(self.wti(0.005), modo="materias"), "volatilidad_baja"), tf.ASIGNADA)
        r = self.correr(self.wti(0.01), modo="materias")
        self.assertEqual(self.estado(r, "volatilidad_alta"), tf.NO)
        self.assertEqual(self.estado(r, "volatilidad_baja"), tf.NO)

    def test_precio_negativo_no_rompe(self):
        s = self.wti(0.01)
        s["DCOILWTICO"][300] = (s["DCOILWTICO"][300][0], -37.63)
        r = self.correr(s, modo="materias")
        self.assertTrue(any("≤ 0" in n for n in r.notas))
        s = self.wti(0.01)
        s["DCOILWTICO"][5] = (s["DCOILWTICO"][5][0], -37.63)  # fuera del último año: sin nota
        self.assertFalse(any("≤ 0" in n for n in self.correr(s, modo="materias").notas))


if __name__ == "__main__":
    unittest.main()
