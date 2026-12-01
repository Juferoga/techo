import functools
import re
import unittest
from pathlib import Path

from tests import repository

COMPONENTS = repository.ROOT / "arquitectura" / "c4"
FOLDERS = "|".join(sorted(repository.SIBLING_REPO_FOLDERS))
CITED_PATH = re.compile(rf"`((?:{FOLDERS})/techo-[a-z-]+(?:/[^`\s<>*{{}}]+)?)`")
MERMAID = re.compile(r"^```mermaid\n(.*?)^```$", re.S | re.M)
CODE_NODE = re.compile(r'^\s*(\w+)\["([^"]*)"\]\s*$', re.M)
ARROW = re.compile(r"-->|-\.->|==>")
EDGE = re.compile(r'^\s*(\w+)\s*(<?-->|-\.->|==>)(?:\|"[^"]*"\|)?\s*(\w+)\s*$')
DECLARATIONS = {
    ".java": re.compile(r"\b(?:class|interface|record|enum|@interface)\s+(\w+)"),
    ".ts": re.compile(r"(?m)^export (?:abstract |async )?(?:class|interface|function|const|type) (\w+)"),
}
BOOTSTRAP = "==>"


def repository_folder(name: str) -> Path:
    return repository.ROOT / repository.contract_repos()[name]["path"]


def is_present(folder: Path) -> bool:
    return folder.is_dir() and any(folder.iterdir())


def any_sibling_present() -> bool:
    return any(is_present(repository_folder(name))
               for name, repo in repository.contract_repos().items() if repo["path"] != ".")


def mentions(text: str, symbol: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(symbol)}(?!\w)", text) is not None


@functools.cache
def sources(name: str) -> tuple:
    folder = repository_folder(name)
    base = folder / "src" / "main" / "java"
    if not base.is_dir():
        base = folder / "src"
    return tuple((path.suffix, path.read_text(encoding="utf-8"))
                 for path in sorted(base.rglob("*")) if path.suffix in DECLARATIONS)


def declared_symbols(name: str) -> dict:
    symbols = {}
    for suffix, text in sources(name):
        for symbol in DECLARATIONS[suffix].findall(text):
            symbols.setdefault(symbol, []).append(text)
    return symbols


def component_diagrams() -> list:
    return sorted(path for path in COMPONENTS.glob("*.md") if path.stem != "README")


def code_nodes(block: str) -> dict:
    return {node: label.split("<br/>")[0].split(", ") for node, label in CODE_NODE.findall(block)}


class CitedPathsTest(unittest.TestCase):
    def setUp(self):
        if not any_sibling_present():
            self.skipTest("las carpetas de los otros repos no están")

    def require(self, name: str) -> Path:
        folder = repository_folder(name)
        if not is_present(folder):
            self.skipTest(f"no está la carpeta de {name}")
        return folder

    def test_every_pattern_location_exists_and_names_its_symbols(self):
        for pattern, name, file, symbols in repository.pattern_locations():
            with self.subTest(pattern=pattern, repo=name, file=file):
                path = self.require(name) / file.strip("`")
                self.assertTrue(path.is_file(), "no existe el archivo")
                text = path.read_text(encoding="utf-8")
                self.assertEqual([], [symbol for symbol in re.findall(r"`([^`]+)`", symbols)
                                      if not mentions(text, symbol)])

    def test_every_repository_path_quoted_in_the_documents_exists(self):
        by_path = {repo["path"]: name for name, repo in repository.contract_repos().items()}
        for document in repository.authored_files():
            relative = repository.relative_name(document)
            if document.suffix != ".md" or relative.startswith("contratos/"):
                continue
            for cited in CITED_PATH.findall(document.read_text(encoding="utf-8")):
                with self.subTest(file=relative, path=cited):
                    self.require(by_path["/".join(cited.split("/")[:2])])
                    self.assertTrue((repository.ROOT / cited).exists())


class ComponentDiagramsMatchTheCodeTest(unittest.TestCase):
    def setUp(self):
        if not any_sibling_present():
            self.skipTest("las carpetas de los otros repos no están")

    def blocks(self, diagram: Path) -> list:
        name = f"techo-{diagram.stem}"
        if not is_present(repository_folder(name)):
            self.skipTest(f"no está la carpeta de {name}")
        return MERMAID.findall(diagram.read_text(encoding="utf-8"))

    def test_every_class_in_a_diagram_is_declared_in_its_repository(self):
        for diagram in component_diagrams():
            with self.subTest(diagram=diagram.name):
                blocks = self.blocks(diagram)
                symbols = declared_symbols(f"techo-{diagram.stem}")
                drawn = {name for block in blocks for names in code_nodes(block).values() for name in names}
                self.assertTrue(drawn)
                self.assertEqual(set(), drawn - set(symbols))

    def test_every_arrow_between_classes_is_backed_by_the_code(self):
        for diagram in component_diagrams():
            with self.subTest(diagram=diagram.name):
                blocks = self.blocks(diagram)
                name = f"techo-{diagram.stem}"
                symbols = declared_symbols(name)
                for block in blocks:
                    nodes = code_nodes(block)
                    for line in block.splitlines():
                        if not ARROW.search(line):
                            continue
                        edge = EDGE.match(line)
                        self.assertIsNotNone(edge, line)
                        origin, arrow, target = edge.groups()
                        if origin not in nodes or target not in nodes:
                            continue
                        with self.subTest(diagram=diagram.name, edge=line.strip()):
                            self.assertTrue(self.backed(name, symbols, nodes[origin], arrow, nodes[target]))

    def backed(self, name: str, symbols: dict, origins: list, arrow: str, targets: list) -> bool:
        if arrow == BOOTSTRAP:
            texts = [(origin, text) for _, text in sources(name) for origin in origins if mentions(text, origin)]
        else:
            texts = [(origin, text) for origin in origins for text in symbols.get(origin, [])]
        return any(mentions(text, target) for origin, text in texts for target in targets if target != origin)


if __name__ == "__main__":
    unittest.main()
