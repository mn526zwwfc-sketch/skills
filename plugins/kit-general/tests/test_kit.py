"""El kit está completo y coherente: skills válidas, agente que solo nombra lo que existe."""
import filecmp
import json
import os
import re
import unittest

import yaml

KIT = os.path.join(os.path.dirname(__file__), "..")
REPO = os.path.join(KIT, "..", "..")
DAY = os.path.join(REPO, "plugins", "day-trader-skill")
# Lo que el agente nombra y vive fuera de este repo, a propósito
EXTERNOS = {"comite-fincept", "fincept-fondo", "fincept-*", "fincept-lite/", "trader-broker",
            "quant-finance-research"}


def frontmatter(path):
    texto = open(path, encoding="utf-8").read()
    m = re.match(r"\A---\n(.*?)\n---\n", texto, re.S)
    assert m, path
    return yaml.safe_load(m.group(1)), texto[m.end():]


def skills(raiz):
    return sorted(d for d in os.listdir(raiz) if os.path.isfile(os.path.join(raiz, d, "SKILL.md")))


class Kit(unittest.TestCase):
    def test_cada_skill_tiene_frontmatter_valido(self):
        nombres = skills(os.path.join(KIT, "skills"))
        self.assertEqual(len(nombres), 12)
        for n in nombres:
            fm, _ = frontmatter(os.path.join(KIT, "skills", n, "SKILL.md"))
            self.assertEqual(fm["name"], n)
            self.assertTrue(1 <= len(fm["description"]) <= 1024, n)

    def test_el_agente_solo_nombra_skills_que_existen(self):
        fm, cuerpo = frontmatter(os.path.join(KIT, "agents", "agente-general.md"))
        self.assertEqual(fm["name"], "agente-general")
        self.assertIsInstance(fm["description"], str)
        conocidas = set(skills(os.path.join(KIT, "skills"))) | set(skills(DAY)) | EXTERNOS
        tabla = cuerpo[cuerpo.index("## Qué usar"):cuerpo.index("## Cómo trabajas")]
        citadas = {c for c in re.findall(r"`([a-z][a-z0-9*/-]+)`", tabla) if "/" not in c.rstrip("/")}
        faltan = citadas - conocidas
        self.assertEqual(faltan, set())

    def test_las_tres_copias_del_tablero_son_identicas(self):
        copias = [os.path.join(KIT, "skills", s, "scripts", "tablero_fred.py")
                  for s in ("diagnostico-macro", "diagnostico-divisas", "diagnostico-materias-primas")]
        self.assertTrue(all(filecmp.cmp(copias[0], c, shallow=False) for c in copias[1:]))

    def test_el_marketplace_apunta_a_plugins_reales(self):
        m = json.load(open(os.path.join(REPO, ".claude-plugin", "marketplace.json"), encoding="utf-8"))
        for p in m["plugins"]:
            raiz = os.path.normpath(os.path.join(REPO, p["source"]))
            manifiesto = json.load(open(os.path.join(raiz, ".claude-plugin", "plugin.json"), encoding="utf-8"))
            self.assertEqual(manifiesto["name"], p["name"])

    def test_day_trader_trae_el_calendario_por_reglas(self):
        for carpeta, script in (("trader-exit", "exit.py"), ("trader-scanner", "scan.py")):
            texto = open(os.path.join(DAY, carpeta, script), encoding="utf-8").read()
            self.assertIn("CALENDAR_YEARS = range(2022, 2101)", texto)


if __name__ == "__main__":
    unittest.main()
