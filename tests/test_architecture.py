import re
import unittest

from tests import repository

ARCHITECTURE = repository.ROOT / "arquitectura"
DECISIONS = ARCHITECTURE / "adr"
SECTIONS = ("Contexto", "Decisión", "Alternativas", "Consecuencias", "Referencias")
TOPICS = ("microservicios", "authelia", "sqs", "esquema-por-servicio", "forward-auth", "adaptador-de-identidad",
          "publicacion-sns", "seaweedfs", "computo-en-una-sola-maquina", "flujo-trunk", "cabeceras-y-errores",
          "mora-por-tramos", "confirmacion-de-adjuntos")
SCENARIO_PARTS = ("Fuente", "Estímulo", "Ambiente", "Artefacto", "Respuesta", "Medida objetivo")
COMPONENT_DIAGRAMS = tuple(f"c4/{name}.md" for name in
                           ("portal-api", "admin-api", "contracts", "payments", "maintenance"))
DIAGRAMS = ("c4-contexto.md", "c4-contenedores.md", *COMPONENT_DIAGRAMS)
MERMAID = re.compile(r"^```mermaid\n(.*?)^```$", re.S | re.M)


class DecisionRecordsTest(unittest.TestCase):
    def test_records_are_numbered_in_sequence(self):
        numbers = [int(path.name[:4]) for path in repository.decision_files()]
        self.assertEqual(list(range(1, len(numbers) + 1)), numbers)

    def test_every_required_decision_has_a_record(self):
        names = [path.name for path in repository.decision_files()]
        for topic in TOPICS:
            with self.subTest(topic=topic):
                self.assertTrue(any(topic in name for name in names))

    def test_every_record_has_status_and_filled_sections(self):
        for path in repository.decision_files():
            text = path.read_text(encoding="utf-8")
            sections = repository.sections_of(text)
            with self.subTest(record=path.name):
                self.assertRegex(text, r"(?m)^Estado: \S")
                self.assertEqual(list(SECTIONS), list(sections))
                self.assertTrue(all(sections.values()))
                self.assertIn("Costos", sections["Consecuencias"])

    def test_every_record_separates_what_was_tried_from_what_was_not(self):
        for path in repository.decision_files():
            preamble = path.read_text(encoding="utf-8").split("\n## ", 1)[0]
            with self.subTest(record=path.name):
                self.assertRegex(preamble, r"(?m)^Verificación: .*local")

    def test_index_links_every_record(self):
        index = (DECISIONS / "README.md").read_text(encoding="utf-8")
        for path in repository.decision_files():
            self.assertIn(f"({path.name})", index)

    def test_strangler_is_only_an_evolution_option(self):
        mentions = [path for path in repository.decision_files() if "Strangler" in path.read_text(encoding="utf-8")]
        self.assertEqual(["0001-microservicios.md"], [path.name for path in mentions])
        paragraph = next(line for line in mentions[0].read_text(encoding="utf-8").splitlines() if "Strangler" in line)
        self.assertIn("Opción de evolución", paragraph)
        self.assertIn("no está implementado", paragraph)


class DiagramsTest(unittest.TestCase):
    def test_every_component_diagram_is_listed(self):
        index = (ARCHITECTURE / "c4" / "README.md").read_text(encoding="utf-8")
        drawn = sorted(f"c4/{path.name}" for path in (ARCHITECTURE / "c4").glob("*.md") if path.stem != "README")
        self.assertEqual(sorted(COMPONENT_DIAGRAMS), drawn)
        for name in COMPONENT_DIAGRAMS:
            self.assertIn(f"({name.removeprefix('c4/')})", index)

    def test_diagrams_use_mermaid(self):
        for name in DIAGRAMS:
            text = (ARCHITECTURE / name).read_text(encoding="utf-8")
            blocks = MERMAID.findall(text)
            with self.subTest(diagram=name):
                self.assertTrue(blocks)
                for block in blocks:
                    self.assertRegex(block, r"\Aflowchart (TB|LR)\n")
                    opened = len(re.findall(r"(?m)^\s*subgraph ", block))
                    self.assertEqual(opened, len(re.findall(r"(?m)^\s*end$", block)))

    def test_containers_describe_every_contract_service(self):
        text = (ARCHITECTURE / "c4-contenedores.md").read_text(encoding="utf-8")
        described_as = {"caddy": "Caddy", "s3": "API S3", "queue": "ElasticMQ", "mailpit": "Mailpit"}
        for service in repository.contract_ports():
            with self.subTest(service=service):
                self.assertIn(described_as.get(service, service), text)

    def test_containers_show_the_identity_and_data_design(self):
        text = (ARCHITECTURE / "c4-contenedores.md").read_text(encoding="utf-8")
        for expected in ("esquema notifications", "IDENTITY_PROVIDER", "gateway-headers", "alb-oidc", "alb-portal",
                         "alb-admin", "POST /link-codes", "POST /messages"):
            with self.subTest(expected=expected):
                self.assertIn(expected, text)


class QualityAttributesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (ARCHITECTURE / "calidad" / "atributos-de-calidad.md").read_text(encoding="utf-8")

    def test_scenarios_are_declared_as_targets(self):
        self.assertIn("Cada escenario es un objetivo de diseño", self.text)
        self.assertIn("Ninguna medida se ha tomado", self.text)

    def test_every_scenario_has_the_six_parts_and_a_numeric_measure(self):
        scenarios = repository.sections_of(self.text)
        self.assertGreaterEqual(len(scenarios), 8)
        for name, body in scenarios.items():
            rows = dict(row for row in repository.table_rows(body) if len(row) == 2)
            with self.subTest(scenario=name):
                for part in SCENARIO_PARTS:
                    self.assertTrue(rows.get(part), part)
                self.assertRegex(rows["Medida objetivo"], r"\d|cero")
                self.assertIn(f"(#{name.lower()})", self.text)


if __name__ == "__main__":
    unittest.main()
