"""Drive the installed format plugins through the public editor CLI."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
PLUGINS = ROOT / "plugins"
MANIFESTS = sorted(PLUGINS.glob("*/*.kplugin"))


class Formats(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="keditor formats ")
        self.addCleanup(folder.cleanup)
        self.cwd = Path(folder.name)

    def run_ke(self, *args, error=None):
        proc = subprocess.run([BINARY, "--headless", *args], cwd=self.cwd, capture_output=True,
                              stdin=subprocess.DEVNULL, timeout=15)
        if error is None:
            self.assertEqual((proc.returncode, proc.stderr), (0, b""), args)
            return proc.stdout.decode()
        self.assertEqual((proc.returncode, proc.stdout), (1, b""), args)
        self.assertIn(error, proc.stderr.decode())
        return proc.stderr.decode()

    def edit(self, name, text, *commands, error=None):
        path = self.cwd / name
        path.write_bytes(text.encode())
        args = ["--plugin-dir", PLUGINS, path]
        for cmd in commands:
            args.extend(("--keys", cmd[1:]) if cmd.startswith("@") else ("-c", cmd))
        result = self.run_ke(*args, error=error)
        self.assertEqual(path.read_bytes(), text.encode())
        return result

    def test_every_package_loads_individually_and_matches_an_example(self):
        names = set()
        for manifest in MANIFESTS:
            with self.subTest(manifest=manifest):
                spec = json.loads(manifest.read_text(encoding="utf-8"))
                name = spec["name"]
                names.add(name)
                self.assertEqual((manifest.parent.name, manifest.stem), (name, name))
                ft = spec["filetype"]
                if spec["commands"]:
                    sample, = manifest.parent.glob("example.*")
                    self.assertEqual(set(ft["actions"].values()), set(spec["commands"]))
                    original = sample.read_bytes().decode()
                    self.assertEqual(self.run_ke("--plugin", manifest, sample, "-c", "Check"), original)
                else:
                    # Outline requires a matching filetype even when there are no symbols.
                    filename = ft["patterns"][0].replace("*", "example")
                    self.run_ke("--plugin-dir", manifest.parent, filename, "-c", "Outline")
        self.assertTrue({"json", "yaml", "html", "xml", "conf", "env", "toml", "csv", "markdown"} <= names)

    def test_json_tokens_range_undo_and_eol(self):
        data = '{"b":1.2300,"a":9e+03,"a":"a \\" b", "nested":[{},true,null]}'
        expected = data.replace('", "nested"', '","nested"')
        self.assertEqual(self.edit("a.JSON", data, "Format", "Minify"), expected)
        self.assertEqual(self.edit("a.json", data, "Format", "undo"), data)
        self.assertEqual(self.edit("a.txt", "a\r\n" + data + "\r\nb", "2JsonMinify"),
                         "a\r\n" + expected + "\r\nb")
        self.assertEqual(self.edit("a.json", "{}", "Check", "q"), "{}")
        self.edit("a.json", '{"x":}', "Format", error="Plugin error: json")
        self.edit("a.json", '{"x":1}', "unload json", "Format", error="Unknown command")
        self.assertEqual(self.edit("a.json", "[ 1 ]", "reload json", "Minify"), "[1]")

    def test_jsonc_and_lines(self):
        data = '{/* comment */ "url":"https://example.org/a//b", // note\n "a":[1,],}'
        self.assertEqual(json.loads(self.edit("tsconfig.json", data, "ToJson")),
                         {"url": "https://example.org/a//b", "a": [1]})
        self.edit("a.jsonc", '{"x":1/*', "Check", error="Unclosed block")
        self.assertEqual(json.loads(self.edit("a.ndjson", '{"x":1}\n{"x":2}', "ToJson")),
                         [{"x": 1}, {"x": 2}])
        self.edit("a.jsonl", '1\n{"bad"', "Check", error="Record 2")

    def test_yaml_toml_conversion_and_comment_safety(self):
        self.assertEqual(json.loads(self.edit("a.yml", "route: [東京, 上野]\nok: true", "Format", "ToJson")),
                         {"route": ["東京", "上野"], "ok": True})
        self.assertEqual(json.loads(self.edit("a.yaml", "a: 1\n---\na: 2", "ToJson")), [{"a": 1}, {"a": 2}])
        self.assertIn("東京", self.edit("a.json", '{"place":"東京"}', "ToYaml"))
        self.edit("a.yaml", "a: 1 # keep", "Format", error="Preserving YAML")
        self.edit("a.yaml", "x: [a, b", "Check", error="Plugin error: yaml")
        toml = '[pkg]\nname="a=b" # keep'
        self.assertEqual(self.edit("a.toml", toml, "Format"), '[pkg]\nname = "a=b" # keep')
        self.assertEqual(json.loads(self.edit("a.toml", toml, "ToJson")), {"pkg": {"name": "a=b"}})

    def test_dotenv_secrets_and_config_dialects(self):
        text = '# comment\nexport KEY = "not_a_secret=#"\nEMPTY='
        self.assertEqual(self.edit(".env.local", text, "Format"), text.replace(" = ", "="))
        self.assertEqual(self.edit(".env", text, "Example"), "export KEY=\nEMPTY=")
        err = self.edit(".env", 'KEY=secret_value\nKEY=2', "Check", error="line 2")
        self.assertNotIn("secret_value", err)
        self.edit("prod.env", 'KEY="unclosed', "Check", error="Unclosed quote")
        self.edit(".env", 'bad-name=1', "Check", error="Invalid variable")
        self.assertEqual(self.run_ke("--plugin-dir", PLUGINS, ".env.production", "a.txt", "--keys",
                                     "iTOKEN=hiddenMarker<Esc>:bn<CR>ihidden<C-n><C-y><Esc>"), "hidden\n")
        self.assertEqual(self.edit(".conf", "[s]\nport=80 # note", "Format"), "[s]\nport = 80 # note")
        self.assertEqual(self.edit("a.conf", "server {\n listen 80;\n}", "Format"), "server {\n listen 80;\n}")
        self.edit("a.conf", "server {", "Check", error="Missing closing brace")
        server = 'server { # example\nlisten [::]:80;\nreturn 200 "#}";\nroot ${prefix}/www;\n}'
        self.assertEqual(self.edit("nginx.conf", server, "Format"),
                         server.replace("\n", "\n    ").replace("\n    }", "\n}"))
        self.edit("nginx.conf", "server {\nlisten 80\n}", "Check", error="Missing semicolon")
        self.assertEqual(self.edit("a.ini", "[a]\nx=1\n[b]\nx=2", "Format"), "[a]\nx = 1\n[b]\nx = 2")
        self.edit("a.ini", "a=1\na=2", "Check", error="Duplicate")
        self.assertEqual(self.edit("a.properties", r"key\:a = a=b", "Format"), r"key\:a=a=b")

    def test_markup_is_lossless_and_checks_nesting(self):
        xml = '<?xml version="1.0"?><r><!-- 日本 --><x a="a>b">Tom &amp; Sue</x><y><![CDATA[a < b]]></y></r>'
        result = self.edit("a.xml", xml, "Format")
        self.assertIn("\n  <!-- 日本 -->\n", result)
        self.assertEqual("".join(line.strip() for line in result.splitlines()), xml)
        self.assertEqual(self.edit("a.xml", result, "Format"), result)
        self.edit("a.xml", "<x></y>", "Check", error="Plugin error: xml")
        self.edit("a.svg", "<doc/>", "Check", error="svg root")
        html = '<DIV><p>A <b>x</b> word</p><script>if (a < b) x++;</script></DIV>'
        result = self.edit("a.htm", html, "Format")
        self.assertIn("<p>A <b>x</b> word</p>", result)
        self.assertIn("<script>if (a < b) x++;</script>", result)
        mixed = '<p>İstanbul</p><SCRIPT>const x = "</scriptable>";</SCRIPT>'
        self.assertEqual(self.edit("mixed.html", mixed, "Check"), mixed)
        self.assertEqual(self.edit("a.html", "<br><img src='a>b'>", "Check"), "<br><img src='a>b'>")
        self.edit("a.html", "<main><div></main>", "Check", error="Unexpected")
        self.assertEqual(self.edit("a.html", "<main><span>東京\n</main>", "CloseTag"),
                         "<main><span>東京</span>\n</main>")

    def test_tables_quotes_newlines_and_shape(self):
        data = 'a,b,c\n1,"two, 2","He said ""yes"""\n2,"line\nbreak",'
        self.assertEqual(self.edit("a.csv", data, "ToTsv", "TsvToCsv"), data)
        self.assertEqual(json.loads(self.edit("a.csv", data, "ToJson"))[1],
                         {"a": "2", "b": "line\nbreak", "c": ""})
        self.assertEqual(self.edit("a.tsv", 'name\tx\n日本\t"a,b"', "ToCsv"), 'name,x\n日本,"a,b"')
        self.edit("a.csv", "one,two\n1", "Check", error="Record 2")
        self.edit("a.csv", 'a,b\n1,"two', "Check", error="Unclosed quote")
        self.edit("a.csv", "a,a\n1,2", "ToJson", error="unique")

    def test_context_on_switch_and_selection(self):
        self.assertEqual(self.run_ke("--plugin-dir", PLUGINS, "x.py", "y.js", "--keys",
                                     "ialpha<Esc>:Comment<CR>:bn<CR>ibeta<Esc>:Comment<CR>"), "// beta\n")
        self.assertEqual(self.edit("x.html", "  body\naside", "@ggVj:Comment<CR>"),
                         "  <!-- body -->\n<!-- aside -->")
        self.assertEqual(self.edit("x.css", "  color: blue;", "Comment", "Comment"), "  color: blue;")
        self.assertEqual(self.edit("x.py", "def a():\n  pass\ndef b():", "@:Outline<CR>j<CR>A!<Esc>"),
                         "def a():\n  pass\ndef b():!")
        self.assertEqual(self.edit("x.html", "", "@iarti<Tab><Esc>"), "article")
        self.assertEqual(self.edit("x.md", "- [ ] one\n- [ ] two", "@j:Task<CR>"), "- [ ] one\n- [x] two")
        self.edit("x.md", "~~~sh\nls", "Check", error="line 1")
        self.edit("x.unknown", "", "Format", error="Unknown command")


if __name__ == "__main__":
    BINARY = Path(sys.argv.pop(1)).resolve(strict=True)
    unittest.main()
