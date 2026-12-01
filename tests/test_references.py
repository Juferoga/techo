import re
import unittest

from tests import repository

BIBLIOGRAPHY = repository.ROOT / "arquitectura" / "referencias.md"
ENTRY = re.compile(r"(?m)^- \*\*\[([A-Z0-9-]+)\]\*\*.*?<(https?://[^>]+)>")
OWN_ROW = re.compile(r"(?m)^\| \[(DP-[A-Z0-9-]+)\] \|")
CITATION = re.compile(r"\[([A-Z0-9]+(?:-[A-Z0-9]+)+)\](?:\(((?:[^()\s]|\([^()\s]*\))*)\))?")
OWN_DECISION = "Decisión propia del proyecto"
PATTERN_TABLES = ("Patrones de la materia", "Otros patrones que sostienen el diseño")
WITH_CODE = ("Implementado", "Implementado en parte")
NOT_IMPLEMENTED = "No implementado"
COURSE_PATTERNS = ("Backend for Frontend", "API Gateway", "Facade", "Repository", "Unit of Work", "Strategy", "State",
                   "Observer", "Publish-Subscribe", "Adapter", "Template Method", "Builder", "Factory",
                   "Saga por coreografía", "Circuit Breaker", "Retry", "Transactional Outbox", "Database per Service",
                   "Strangler Fig", "Sidecar")


def bibliography() -> dict:
    return dict(ENTRY.findall(BIBLIOGRAPHY.read_text(encoding="utf-8")))


def own_decisions() -> set[str]:
    return set(OWN_ROW.findall(BIBLIOGRAPHY.read_text(encoding="utf-8")))


def citing_documents() -> list:
    return [path for path in repository.authored_files() if path.suffix == ".md" and path != BIBLIOGRAPHY]


def citations(text: str) -> list:
    return [(ident, target) for ident, target in CITATION.findall(text) if not target.startswith("#")]


def supported(text: str) -> bool:
    return bool(citations(text)) or OWN_DECISION in text


def tables_of(text: str) -> list:
    blocks = re.findall(r"(?m)(?:^\|.*\n?)+", text)
    return [repository.table_rows(block) for block in blocks]


class BibliographyTest(unittest.TestCase):
    def test_entries_and_own_decisions_are_unique(self):
        text = BIBLIOGRAPHY.read_text(encoding="utf-8")
        identifiers = [ident for ident, _ in ENTRY.findall(text)] + OWN_ROW.findall(text)
        self.assertGreater(len(identifiers), 100)
        self.assertEqual(sorted(set(identifiers)), sorted(identifiers))
        self.assertTrue(own_decisions())

    def test_every_identifier_used_inside_the_bibliography_exists(self):
        known = set(bibliography()) | own_decisions()
        used = set(re.findall(r"\[([A-Z0-9]+(?:-[A-Z0-9]+)+)\]", BIBLIOGRAPHY.read_text(encoding="utf-8")))
        self.assertEqual(set(), used - known)


class CitationsTest(unittest.TestCase):
    def test_every_cited_identifier_exists_and_its_link_matches(self):
        entries, own, found = bibliography(), own_decisions(), 0
        for path in citing_documents():
            for ident, target in citations(path.read_text(encoding="utf-8")):
                found += 1
                with self.subTest(file=repository.relative_name(path), identifier=ident):
                    if ident in own:
                        file, _, anchor = target.partition("#")
                        self.assertEqual(BIBLIOGRAPHY, (path.parent / file).resolve())
                        self.assertEqual("25-decisiones-propias-del-proyecto", anchor)
                    else:
                        self.assertIn(ident, entries)
                        self.assertEqual(entries[ident], target)
        self.assertGreater(found, 100)

    def test_every_external_link_of_the_architecture_comes_from_the_bibliography(self):
        known = set(re.findall(r"<(https?://[^>]+)>", BIBLIOGRAPHY.read_text(encoding="utf-8")))
        for path in citing_documents():
            if not repository.relative_name(path).startswith(("arquitectura/", "PATRONES.md")):
                continue
            for target in re.findall(r"\]\((https?://(?:[^()\s]|\([^()\s]*\))*)\)", path.read_text(encoding="utf-8")):
                with self.subTest(file=repository.relative_name(path), link=target):
                    self.assertIn(target, known)


class DecisionSupportTest(unittest.TestCase):
    def test_every_record_cites_sources_or_declares_an_own_decision(self):
        for path in repository.decision_files():
            body = repository.sections_of(path.read_text(encoding="utf-8")).get("Referencias", "")
            bullets = [line for line in body.splitlines() if line.strip()]
            with self.subTest(record=path.name):
                self.assertTrue(bullets)
                for line in bullets:
                    self.assertTrue(line.startswith("- "), line)
                    self.assertTrue(supported(line), line)

    def test_every_pattern_row_is_supported(self):
        sections = repository.sections_of(repository.read("PATRONES.md"))
        for title in (*PATTERN_TABLES, "Lo que no declaramos"):
            table = repository.table_rows(sections[title])
            self.assertGreater(len(table), 1)
            for row in table[1:]:
                with self.subTest(row=row[0]):
                    self.assertTrue(supported(row[-1]), row)

    def test_every_infrastructure_row_is_supported(self):
        tables = tables_of(repository.read("arquitectura/infraestructura.md"))
        self.assertGreaterEqual(len(tables), 4)
        for table in tables:
            for row in table[1:]:
                with self.subTest(row=row[0]):
                    self.assertTrue(supported(row[-1]), row)


class PatternsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sections = repository.sections_of(repository.read("PATRONES.md"))

    def rows(self, title: str) -> dict:
        return {row[0]: row for row in repository.table_rows(self.sections[title])[1:]}

    def test_the_root_declares_no_implemented_pattern(self):
        body = self.sections["Implementados en este repo"]
        self.assertTrue(body.startswith("Ninguno."))
        self.assertEqual([], repository.table_rows(body))

    def patterns(self) -> dict:
        return {name: row for title in PATTERN_TABLES for name, row in self.rows(title).items()}

    def test_every_course_pattern_is_listed(self):
        self.assertEqual(set(COURSE_PATTERNS), set(self.rows(PATTERN_TABLES[0])))

    def test_every_pattern_declares_a_known_status(self):
        for name, row in self.patterns().items():
            with self.subTest(pattern=name):
                self.assertIn(row[1], (*WITH_CODE, NOT_IMPLEMENTED))

    def test_patterns_with_code_say_where_and_the_others_do_not(self):
        located = {row[0] for row in repository.pattern_locations()}
        expected = {name for name, row in self.patterns().items() if row[1] in WITH_CODE}
        self.assertEqual(expected, located)

    def test_every_location_belongs_to_a_built_repository(self):
        built = set(repository.contract_repos()) - repository.PENDING_REPOS
        for row in repository.pattern_locations():
            with self.subTest(location=row[:3]):
                self.assertEqual(4, len(row))
                self.assertIn(row[1], built)

    def test_what_depends_on_missing_repositories_is_not_overstated(self):
        patterns = self.patterns()
        for name in ("Strangler Fig", "Sidecar"):
            self.assertEqual(NOT_IMPLEMENTED, patterns[name][1], name)
        for name in ("Template Method", "Saga por coreografía"):
            self.assertEqual("Implementado", patterns[name][1], name)

    def test_classification_caveats_are_stated(self):
        rows = self.rows("Lo que no declaramos")
        for name in ("Sidecar", "Strangler Fig"):
            self.assertIn("no está implementado", rows[name][1])
        for name in ("Repository", "Unit of Work", "Fábrica simple"):
            self.assertIn("no es un patrón GoF", rows[name][1])


class HonestyTest(unittest.TestCase):
    def record(self, topic: str) -> str:
        return next(path for path in repository.decision_files() if topic in path.name).read_text(encoding="utf-8")

    def assert_states(self, topic: str, *expected: str):
        text = self.record(topic)
        for fragment in expected:
            with self.subTest(record=topic, fragment=fragment):
                self.assertIn(fragment, text)

    def test_shared_instance_is_an_own_decision_with_reservations(self):
        self.assert_states("esquema-por-servicio", "con reservas", "antipatr", "[AWS-WA-ACOPLAMIENTO]",
                           "un usuario por servicio sin acceso cruzado", "[DP-ESQUEMA]", "Costos")

    def test_header_prefix_goes_against_the_standards(self):
        self.assert_states("cabeceras-y-errores", "[IETF-RFC6648]", "[HTTP-NOMBRES]", "Aun así usamos",
                           "`X-Client` es nuestra", "borrador de Internet")

    def test_aws_identity_cannot_be_verified(self):
        self.assert_states("adaptador-de-identidad", "no se puede probar sin AWS", "beta abierta", "[AUTHELIA-OIDC]",
                           "UUID opaco", "[AUTHELIA-CLAIMS]")

    def test_standard_queues_duplicate_and_reorder(self):
        self.assert_states("sqs", "más de una copia", "desordena", "[SQS-ESTANDAR]")


if __name__ == "__main__":
    unittest.main()
