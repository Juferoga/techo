import re
import unittest
from urllib.parse import urlsplit

from tests import repository

BIBLIOGRAPHY = "arquitectura/referencias.md"
NOT_DESIGN_DOCUMENTS = ("contratos/", "tests/", "LICENSE")
FLOW_DOCUMENTS = ("README.md", "brain/operacion/Ramas-y-Commits.md",
                  "arquitectura/adr/0009-flujo-trunk-y-promocion-de-la-misma-imagen.md")
HEADER_PLACEHOLDER = "x-palabras-con-guion"
THIRD_PARTY_HEADER_PREFIXES = ("x-amzn-oidc-", "x-forwarded-")
ENTRY_APIS = ("portal-api", "admin-api")
IDENTITY_NAMES = {"alb-portal", "alb-admin", "alb-oidc"}
SSH_PLACEHOLDER = "<usuario>@<equipo>"
LOOPBACK = "127.0.0.1"
LOCAL_DOMAIN = ".techo.localhost"
CODE_HOSTING = "github.com"
HEADER = re.compile(r"\b(?:X|Remote)-[A-Za-z][A-Za-z0-9-]*", re.I)
TAG = re.compile(r"(?<![\w.-])(?:[A-Za-z]+-)?v(?:X\.Y\.Z|\d+\.\d+\.\d+\b|\*)")
BRANCH = re.compile(r"\b(?:feature|hotfix)/[\w<>{}*.-]*[\w<>}*]")
BRANCH_FORMAT = re.compile(r"(?:feature|hotfix)/(?:<desc>|[a-z0-9]+(?:-[a-z0-9]+)*)-TECHO-(?:<n>|\d+)")
TASK_DEFINITION = re.compile(r"[\w./{},<>*-]*task-definition[\w./{},<>*-]*")
IDENTITY_NAME = re.compile(r"\balb-[a-z]+\b")
OPENAPI_FILE = re.compile(r"[\w-]+\.openapi\.json")
IPV4 = re.compile(r"(?<![\d.])(?<!section-)(?<!sección )(?:\d{1,3}\.){3}\d{1,3}(?![\d.]*\d)")
URL = re.compile(r"\b(?:https?|ssh)://[^\s`<>()\[\]\"]+")
SSH_TARGET = re.compile(r"[\w.<>-]+@[\w.<>-]+")
REMOTE_SETTING = re.compile(r"TECHO_(?:SSH_HOST|DOCKER_CONTEXT)=([^\s`]*)")


def design_documents(*excluded: str) -> list:
    skipped = NOT_DESIGN_DOCUMENTS + excluded
    return [(repository.relative_name(path), path.read_text(encoding="utf-8"))
            for path in repository.authored_files()
            if not repository.relative_name(path).startswith(skipped)]


def contract_line(name: str, start: str) -> str:
    return next(line for line in repository.contract(name).splitlines() if line.startswith(start))


def quoted(text: str) -> list:
    return re.findall(r"`([^`]+)`", text)


def contract_environments() -> list:
    return quoted(contract_line("repos.md", "- Ambientes ").split(".", 1)[0])


def contract_tags() -> list:
    sentence = contract_line("repos.md", "- Ambientes ").split("Los tags marcan", 1)[1]
    return [name for name in quoted(sentence) if name.endswith("X.Y.Z")]


def contract_task_definition() -> str:
    line = contract_line("repos.md", "La task definition")
    return next(name for name in quoted(line) if "task-definition" in name)


class DesignTestCase(unittest.TestCase):
    def assert_every_match(self, pattern: re.Pattern, accepts, documents: list):
        found = 0
        for name, text in documents:
            for match in pattern.finditer(text):
                value = match.group(match.lastindex or 0)
                found += 1
                with self.subTest(file=name, value=value):
                    self.assertTrue(accepts(value))
        self.assertGreater(found, 0)


class FlowTest(DesignTestCase):
    def test_the_contract_defines_three_environments_and_their_tags(self):
        self.assertEqual(["dev", "staging", "prod"], contract_environments())
        self.assertEqual(["dev-vX.Y.Z", "staging-vX.Y.Z", "vX.Y.Z"], contract_tags())

    def test_every_promotion_tag_follows_the_contract(self):
        tags = contract_tags()
        allowed = {*tags, *(tag.replace("X.Y.Z", "*") for tag in tags)}

        def follows_the_contract(tag: str) -> bool:
            return re.sub(r"\d+\.\d+\.\d+", "X.Y.Z", tag) in allowed

        self.assert_every_match(TAG, follows_the_contract, design_documents())

    def test_flow_documents_name_every_environment_and_tag(self):
        for name in FLOW_DOCUMENTS:
            text = repository.read(name)
            for expected in (*contract_environments(), *contract_tags()):
                with self.subTest(file=name, expected=expected):
                    self.assertIn(f"`{expected}`", text)

    def test_every_branch_name_follows_the_contract(self):
        line = contract_line("repos.md", "- Ramas cortas")
        for name in ("feature/<desc>-TECHO-<n>", "hotfix/<desc>-TECHO-<n>"):
            self.assertIn(f"`{name}`", line)
        self.assert_every_match(BRANCH, BRANCH_FORMAT.fullmatch, design_documents())


class HeadersTest(DesignTestCase):
    def test_documents_only_use_contract_headers(self):
        known = {name.lower() for name in repository.contract_headers()} | {HEADER_PLACEHOLDER}

        def is_known(header: str) -> bool:
            return header.lower() in known or header.lower().startswith(THIRD_PARTY_HEADER_PREFIXES)

        self.assert_every_match(HEADER, is_known, design_documents(BIBLIOGRAPHY))

    def test_the_header_record_lists_every_contract_header(self):
        record = repository.read("arquitectura/adr/0010-cabeceras-y-errores-http.md")
        rows = repository.table_rows(repository.sections_of(record)["Decisión"])[1:]
        listed = {name for row in rows for name in quoted(row[0])}
        self.assertEqual(repository.contract_headers(), listed)

    def test_own_headers_follow_the_naming_rule(self):
        own = {name for name in repository.contract_headers() if name.startswith("X-")}
        self.assertEqual({"X-Request-Id", "X-Client", "X-Api-Key"}, own)
        for name in own:
            self.assertRegex(name, r"\AX(-[A-Z][a-z0-9]*)+\Z")


class NamingTest(DesignTestCase):
    def test_task_definitions_are_a_single_template(self):
        expected = contract_task_definition()
        self.assertEqual("modules/servicio-ecs/task-definition.json.tftpl", expected)
        self.assert_every_match(TASK_DEFINITION, lambda found: found.rstrip(".,") == expected, design_documents())

    def test_identity_names_are_the_contract_ones(self):
        contract = repository.contract("identidad.md")
        for name in IDENTITY_NAMES:
            self.assertIn(f"`{name}`", contract)
        self.assert_every_match(IDENTITY_NAME, IDENTITY_NAMES.__contains__, design_documents())

    def test_entry_api_contracts_have_the_contract_names(self):
        expected = {f"{service}.openapi.json" for service in ENTRY_APIS}
        self.assert_every_match(OPENAPI_FILE, expected.__contains__, design_documents())

    def test_the_repository_categories_match_the_contract(self):
        contract = repository.contract_repos()
        categories = {repo["category"] for repo in contract.values()}
        self.assertLessEqual({"api", "servicio", "integracion"}, categories)
        rows = {cells[0]: cells[2] for cells in repository.table_rows(repository.read("README.md"))
                if len(cells) == 4}
        for name, repo in contract.items():
            with self.subTest(repo=name):
                shown = repo["category"].strip()
                self.assertEqual(shown, rows[f"[{name}](https://github.com/Juferoga/{name})"])

    def test_component_notes_state_the_contract_category(self):
        for name, repo in repository.contract_repos().items():
            note = repository.ROOT / "brain" / "componentes" / f"{name}.md"
            if repo["category"] and note.is_file():
                with self.subTest(note=name):
                    self.assertIn(f"categoría `{repo['category']}`", note.read_text(encoding="utf-8"))


class MachineNeutralityTest(DesignTestCase):
    def test_addresses_are_loopback(self):
        self.assert_every_match(IPV4, LOOPBACK.__eq__, design_documents())

    def test_urls_point_to_local_names_or_public_sources(self):
        cited = {urlsplit(url).hostname for url in URL.findall(repository.read(BIBLIOGRAPHY))}
        local = {LOOPBACK, *repository.contract_ports()}

        def is_expected(url: str) -> bool:
            host = urlsplit(url).hostname
            return host is None or host in local | cited | {CODE_HOSTING} or host.endswith(LOCAL_DOMAIN)

        self.assert_every_match(URL, is_expected, design_documents(BIBLIOGRAPHY))

    def test_ssh_targets_are_placeholders(self):
        lines = [(name, line) for name, text in design_documents()
                 for line in text.splitlines() if "ssh" in line.lower()]
        self.assert_every_match(SSH_TARGET, lambda found: found.rstrip(".") == SSH_PLACEHOLDER, lines)

    def test_remote_settings_are_empty_or_placeholders(self):
        self.assert_every_match(REMOTE_SETTING, lambda value: value == "" or value.startswith("<"),
                                design_documents())


class ContractDecisionsTest(unittest.TestCase):
    def assert_states(self, number: str, *expected: str):
        path = next(path for path in repository.decision_files() if path.name.startswith(number))
        text = path.read_text(encoding="utf-8")
        for fragment in expected:
            with self.subTest(record=path.name, fragment=fragment):
                self.assertIn(fragment, text)

    def test_aws_identity_is_decided(self):
        self.assert_states("0005", "`openid profile email groups`", "`iss`", "`client`", "`preferred_username`",
                           "un `uid` no se renombra ni se reutiliza", "`/api/bot/*`", "sin caché")

    def test_queue_retention_and_subscription_dead_letters(self):
        self.assert_states("0003", "retención de 14 días", "cada suscripción de SNS tiene además su DLQ")
        self.assert_states("0006", "Cada suscripción tiene además su propia DLQ")

    def test_migrations_keep_reversals_apart(self):
        self.assert_states("0004", "`db/migrations/<esquema>/`", "`db/rollback/<esquema>/`", "`_rollback`",
                           "su propia tabla de historial", "Flyway Community no ejecuta las reversas")

    def test_idempotency_key_behaviour(self):
        self.assert_states("0010", "devuelve la respuesta original", "con otro cuerpo, 422",
                           "se conserva con el pago")


if __name__ == "__main__":
    unittest.main()
