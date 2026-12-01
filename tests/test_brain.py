import datetime
import re
import unittest

from tests import repository

BRAIN = repository.ROOT / "brain"
DIATAXIS = ("tutorial", "how-to", "reference", "explanation")
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
WIKILINK = re.compile(r"\[\[([^\]|#]+)")
CODE = re.compile(r"```.*?```|`[^`\n]*`", re.S)
MAX_BODY_LINES = 60
INDEX = "Indice"


def notes() -> dict:
    return {path.stem: path.read_text(encoding="utf-8") for path in sorted(BRAIN.rglob("*.md"))}


def links_of(text: str) -> set[str]:
    return {target.strip() for target in WIKILINK.findall(CODE.sub("", text))}


class BrainTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notes = notes()

    def test_note_names_are_unique(self):
        names = [path.stem for path in BRAIN.rglob("*.md")]
        self.assertEqual(len(names), len(set(names)))

    def test_every_note_declares_only_diataxis_and_verification_date(self):
        for name, text in self.notes.items():
            with self.subTest(note=name):
                match = FRONTMATTER.match(text)
                self.assertIsNotNone(match)
                fields = dict(line.split(": ", 1) for line in match.group(1).splitlines())
                self.assertEqual({"diataxis", "verificado"}, set(fields))
                self.assertIn(fields["diataxis"], DIATAXIS)
                self.assertRegex(fields["verificado"], r"\A\d{4}-\d{2}-\d{2}\Z")
                datetime.date.fromisoformat(fields["verificado"])

    def test_every_note_starts_with_title_and_summary_and_stays_short(self):
        for name, text in self.notes.items():
            body = FRONTMATTER.sub("", text, count=1)
            lines = [line for line in body.splitlines() if line.strip()]
            with self.subTest(note=name):
                self.assertTrue(lines[0].startswith("# "))
                self.assertNotRegex(lines[1], r"\A(#|>|\||[-*+] |\d+\. |```)")
                self.assertLessEqual(len(body.strip("\n").splitlines()), MAX_BODY_LINES)

    def test_wikilinks_resolve(self):
        for name, text in self.notes.items():
            with self.subTest(note=name):
                self.assertEqual(set(), links_of(text) - set(self.notes))

    def test_index_links_every_note(self):
        self.assertEqual(set(self.notes) - {INDEX}, links_of(self.notes[INDEX]))

    def test_exactly_the_built_repositories_have_a_note(self):
        components = {path.stem for path in (BRAIN / "componentes").glob("*.md")}
        self.assertEqual(set(repository.contract_repos()) - repository.PENDING_REPOS, components)

    def test_component_notes_state_their_known_limits(self):
        for path in (BRAIN / "componentes").glob("*.md"):
            with self.subTest(note=path.stem):
                body = repository.sections_of(self.notes[path.stem]).get("Límites conocidos", "")
                self.assertTrue(body)

    def test_index_states_what_has_not_been_tried(self):
        for expected in ("AWS", "GitHub", "navegador real"):
            self.assertIn(expected, self.notes[INDEX])

    def test_index_shows_the_academic_notice(self):
        self.assertIn(repository.NOTICE, self.notes[INDEX])


if __name__ == "__main__":
    unittest.main()
