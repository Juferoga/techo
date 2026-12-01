import hashlib
import io
import re
import tokenize
import unittest

from tests import repository

SPANISH_CHARACTERS = frozenset("áéíóúÁÉÍÓÚñÑüÜ¿¡")
MACHINE_PATH = re.compile(r"(?<![\w.])/(?:Users|home|private|Volumes|var/folders)/\w|\b[A-Za-z]:\\Users\b|file:/{2}"
                          r"|(?<![\w])~/[\w.]")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PRIVATE_KEY = re.compile(r"BEGIN [A-Z ]*PRIVATE KEY|\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{30,}")
DOCKER_CONTEXT = re.compile(r"--context[ =]+([^\s`]+)")
LITERAL_SSH_TARGET = re.compile(r"ssh:/{2}(?!<)")
MARKDOWN_LINK = re.compile(r"\]\(([^)\s]+)\)")
HASH_COMMENT_NAMES = frozenset({"Dockerfile", ".gitignore", ".dockerignore", ".gitmodules", ".env.example"})
HASH_COMMENT_SUFFIXES = frozenset({".yml", ".yaml"})
REQUIRED_FILES = ("README.md", ".gitignore", ".env.example", "PATRONES.md", "Dockerfile",
                  ".github/workflows/ci.yml", "LICENSE", ".gitmodules", ".dockerignore")
PROJECT_OUTPUT = (".env", ".env.*", "!.env.example", "__pycache__/", "*.pyc")
SYSTEM_AND_EDITOR = (".DS_Store", "._*", ".AppleDouble", ".LSOverride", ".Spotlight-V100", ".Trashes", ".idea/",
                     ".vscode/")
GPL_2_SHA256 = "8177f97513213526df2cf6184d8ff986c675afb514d4e68a404010521b880643"


def allows(entry: str, relative: str) -> bool:
    pieces = re.split(r"(\*\*/|\*)", entry)
    wildcards = {"**/": "(?:.*/)?", "*": "[^/]*"}
    return re.fullmatch("".join(wildcards.get(piece, re.escape(piece)) for piece in pieces), relative) is not None


def authored_texts() -> list:
    return [(repository.relative_name(path), path.read_text(encoding="utf-8"))
            for path in repository.authored_files()]


class TextRulesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = authored_texts()

    def assert_absent(self, pattern: re.Pattern, texts: list):
        for name, text in texts:
            with self.subTest(file=name):
                self.assertIsNone(pattern.search(text))

    def test_only_plain_text_and_spanish_characters(self):
        for name, text in self.texts:
            with self.subTest(file=name):
                found = {f"U+{ord(char):04X}" for char in text if ord(char) > 127 and char not in SPANISH_CHARACTERS}
                self.assertEqual(set(), found)

    def test_no_machine_paths(self):
        self.assert_absent(MACHINE_PATH, self.texts)

    def test_no_keys_or_tokens(self):
        self.assert_absent(PRIVATE_KEY, self.texts)

    def test_only_fake_email_addresses(self):
        for name, text in self.texts:
            with self.subTest(file=name):
                self.assertEqual([], [found for found in EMAIL.findall(text) if not found.endswith("@techo.test")])

    def test_root_documents_never_name_a_machine(self):
        own = [(name, text) for name, text in self.texts if not name.startswith(("contratos/", "tests/"))]
        self.assert_absent(LITERAL_SSH_TARGET, own)
        for name, text in own:
            with self.subTest(file=name):
                literal = [value for value in DOCKER_CONTEXT.findall(text) if not value.startswith(("<", "$"))]
                self.assertEqual([], literal)

    def test_no_comments_in_configuration(self):
        for path in repository.authored_files():
            if path.name not in HASH_COMMENT_NAMES and path.suffix not in HASH_COMMENT_SUFFIXES:
                continue
            with self.subTest(file=repository.relative_name(path)):
                lines = path.read_text(encoding="utf-8").splitlines()
                self.assertEqual([], [line for line in lines if re.search(r"(^|\s)#", line)])

    def test_no_comments_in_python(self):
        for path in repository.authored_files():
            if path.suffix != ".py":
                continue
            tokens = tokenize.generate_tokens(io.StringIO(path.read_text(encoding="utf-8")).readline)
            with self.subTest(file=repository.relative_name(path)):
                self.assertEqual([], [token.string for token in tokens if token.type == tokenize.COMMENT
                                      and not (token.start[0] == 1 and token.string.startswith("#!"))])

    def test_no_hidden_comments_in_markdown(self):
        markdown = [(name, text) for name, text in self.texts if name.endswith(".md")]
        self.assert_absent(re.compile(r"<!-{2}|(?m:^\s*%{2})"), markdown)

    def test_relative_markdown_links_resolve(self):
        for path in repository.authored_files():
            if path.suffix != ".md":
                continue
            for target in MARKDOWN_LINK.findall(path.read_text(encoding="utf-8")):
                relative = target.split("#")[0]
                if not relative or "://" in relative:
                    continue
                with self.subTest(file=repository.relative_name(path), link=target):
                    self.assertTrue((path.parent / relative).exists())


class RootDeliverablesTest(unittest.TestCase):
    def test_required_files_exist(self):
        for name in REQUIRED_FILES:
            with self.subTest(file=name):
                self.assertTrue((repository.ROOT / name).is_file())

    def test_git_ignores_only_the_project_output_and_common_system_files(self):
        folders = {repo["path"].split("/")[0] for repo in repository.contract_repos().values() if repo["path"] != "."}
        self.assertEqual(repository.SIBLING_REPO_FOLDERS, folders)
        expected = [*(f"/{folder}/" for folder in folders), *PROJECT_OUTPUT, *SYSTEM_AND_EDITOR]
        self.assertEqual(sorted(expected), sorted(repository.read(".gitignore").splitlines()))

    def test_docker_context_is_an_allow_list(self):
        first, *entries = repository.read(".dockerignore").splitlines()
        self.assertEqual("*", first)
        self.assertEqual([], [entry for entry in entries if not entry.startswith("!")])

    def test_docker_context_receives_every_file_the_tests_read(self):
        entries = [line.removeprefix("!") for line in repository.read(".dockerignore").splitlines()[1:]]
        files = [repository.relative_name(path) for path in repository.authored_files()]
        for name in files:
            with self.subTest(file=name):
                self.assertTrue(any(allows(entry, name) for entry in entries))
        for entry in entries:
            with self.subTest(entry=entry):
                self.assertTrue(any(allows(entry, name) for name in files))

    def test_environment_example_keeps_machine_settings_empty(self):
        self.assertEqual(["TECHO_DOCKER_CONTEXT=", "TECHO_SSH_HOST="],
                         repository.read(".env.example").splitlines())

    def test_license_is_the_full_gpl_version_two(self):
        content = (repository.ROOT / "LICENSE").read_bytes()
        self.assertEqual(GPL_2_SHA256, hashlib.sha256(content).hexdigest())

    def test_readme_states_the_license_and_what_it_leaves_out(self):
        section = repository.sections_of(repository.read("README.md"))["Licencia"]
        for expected in ("(LICENSE)", "GPL-2.0-only", "Universidad Distrital", "kit calcado", "SIL Open Font License",
                         "OFL-*.txt"):
            with self.subTest(expected=expected):
                self.assertIn(expected, section)

    def test_brand_is_a_shallow_submodule(self):
        modules = repository.read(".gitmodules")
        section = modules.split('[submodule ".ud-manual-marca"]', 1)[1].split("[submodule", 1)[0]
        for line in ("path = .ud-manual-marca", "url = https://github.com/Juferoga/ud-manual-marca.git",
                     "shallow = true"):
            self.assertIn(line, section)

    def test_container_images_use_contract_versions(self):
        versions = (repository.CONTRACTS / "versiones.md").read_text(encoding="utf-8")
        stages = []
        for line in repository.read("Dockerfile").splitlines():
            if not line.startswith("FROM "):
                continue
            image = line.split()[1]
            if image not in stages:
                self.assertIn(f"`{image}`", versions)
            stages.append(line.split()[-1])
        self.assertIn("test", stages)

    def test_pipeline_calls_the_reusable_python_workflow(self):
        workflow = repository.read(".github/workflows/ci.yml")
        for expected in ("uses: Juferoga/techo-ci/.github/workflows/python.yml@main", "build-runtime: false",
                         "permissions:\n  contents: read\n"):
            self.assertIn(expected, workflow)
        self.assertNotIn("secrets", workflow)

    def test_pipeline_uses_the_trunk_triggers_of_the_contract(self):
        line = next(line for line in repository.contract("ci.md").splitlines() if "Disparadores del repo" in line)
        names = [name for name in re.findall(r"`([^`]+)`", line) if name not in ("push", "pull_request")]
        branch, *tags = names
        expected = "on:\n  push:\n    branches:\n      - " + branch + "\n    tags:\n"
        expected += "".join(f'      - "{tag}"\n' for tag in tags) + "  pull_request:\n\npermissions:"
        self.assertEqual(["main", "dev-v*", "staging-v*", "v*"], names)
        self.assertIn(expected, repository.read(".github/workflows/ci.yml"))

    def test_readme_lists_every_repository_with_path_and_link(self):
        rows = {cells[0]: cells[1] for cells in repository.table_rows(repository.read("README.md"))}
        contract = repository.contract_repos()
        self.assertEqual(18, len(contract))
        for name, repo in contract.items():
            with self.subTest(repo=name):
                self.assertEqual(f"`{repo['path']}`", rows.get(f"[{name}](https://github.com/Juferoga/{name})"))

    def test_academic_notice_is_visible(self):
        for name in ("README.md", "arquitectura/c4-contexto.md", "brain/inicio/Identidad-Visual.md"):
            with self.subTest(file=name):
                self.assertIn(repository.NOTICE, repository.read(name))


if __name__ == "__main__":
    unittest.main()
