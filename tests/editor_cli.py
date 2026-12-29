"""Run python tests/editor_cli.py build/ke[.exe] after building both sample plugins."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


PLUGINS = Path(__file__).resolve().parents[1] / "plugins"


class EditorCLI(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="ke cli ")
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name)

    def ke(self, *args, error=None):
        # Compare bytes, including BOM, trailing line breaks and CRLF on Windows.
        proc = subprocess.run(
            [BINARY, "--headless", *args], cwd=self.work, timeout=15,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        self.assertEqual(proc.returncode, 0 if error is None else 1, (args, proc.stderr))
        if error is None:
            self.assertEqual(proc.stderr, b"")
        else:
            self.assertIn(error.encode(), proc.stderr)
            self.assertEqual(proc.stdout, b"")
        return proc.stdout

    def test_product_name_and_command(self):
        self.assertRegex(self.ke("--version"), rb"^keditor \d+\.\d+\.\d+\r?\n$")
        help_lines = self.ke("--help").splitlines()
        self.assertTrue(help_lines[0].startswith(b"keditor "))
        self.assertTrue(help_lines[1].startswith(b"ke ["))

    def test_unicode_filename_keys_and_terminator(self):
        name = "-メモ 😀.txt"
        keys = "i日本😀<CR>abc<Esc><F1>Gq:wq<CR>iignored"
        data = "日本😀\nabc\n".encode()
        self.assertEqual(self.ke("--keys", keys, "--", name), data)
        self.assertEqual((self.work / name).read_bytes(), data)

    def test_lossless_round_trip(self):
        for data in (b"", b"\n", b"x\n\n", b"no newline", b"a\r\nb\r\n", b"a\r\nb",
                     b"a\nb\r\n", b"\xef\xbb\xbf" + "文\r\n字".encode()):
            with self.subTest(data=data):
                path = self.work / "plain.txt"
                path.write_bytes(data)
                self.assertEqual(self.ke(path, "-c", "w"), data)
                self.assertEqual(path.read_bytes(), data)

    def test_word_completion_is_contextual_and_independent_of_the_compiler(self):
        with patch.dict(os.environ, {"KLASSIC": str(self.work / "missing")}):
            self.assertEqual(self.ke("new.kl", "--keys", "ipri<Tab><Esc>"), b"println\n")
            self.assertEqual(self.ke("new.kl", "--keys", "ipri<C-n>(1)<Esc>"), b"println(1)\n")
            self.assertEqual(self.ke("new.txt", "--keys", "ipri<C-n><C-y><Esc>"), b"pri\n")
            self.assertEqual(self.ke("new.kl", "--keys", "ipri<C-x><C-o>ze<Esc>"), b"prize\n")
            self.assertEqual(self.ke("new.kl", "--keys", "ipri<C-n><C-e><Esc>"), b"pri\n")
            self.assertEqual(self.ke("new.kl", "--keys", "ipri<CR>foo<Esc>"), b"pri\nfoo\n")
            self.assertEqual(self.ke("new.kl", "-c", "set noac", "--keys", "ipri<C-p><Esc>"), b"private\n")
            self.assertEqual(self.ke("new.kl", "-c", "set noac", "--keys", "ip<C-n>ri<Tab><Esc>"), b"println\n")

    @unittest.skipUnless(os.getenv("KLASSIC") or shutil.which("klassic"), "requires klassic lsp")
    def test_klassic_completion_uses_unsaved_source_and_utf16_positions(self):
        name = "駅 #1.kl"
        record = ('record Stop { name: String; minutes: Int }\n'
                  'val p = Stop { name = "東京"; minutes = 3 }\np.')
        for source, keys, completed in [
            (record, "<C-x><C-o>na<Tab>", "name"),
            (record, "<C-x><C-o><C-n><CR>", "name"),
            ('val s = "東京😀".toU', "<C-x><C-o><C-y>", "pperCase"),
            ('val n = "42".', "<C-x><C-o>toInt()", "toInt()"),
            ("import std.un", "<C-x><C-o><Tab>", "icode"),
            ("Map#ge", "<C-x><C-o><Tab>", "t"),
        ]:
            with self.subTest(prefix=source, keys=keys):
                sequence = "i" + source.replace("\n", "<CR>") + keys + "<Esc>"
                self.assertEqual(self.ke(name, "--keys", sequence), (source + completed + "\n").encode())
                self.assertFalse((self.work / name).exists())

    def test_file_format_and_undo(self):
        args = ("--keys", "ione<CR>two<Esc>", "-c", "set ff=dos noeol")
        self.assertEqual(self.ke(*args), b"one\r\ntwo")
        self.assertEqual(self.ke(*args, "--keys", "uu"), b"one\ntwo\n")

    def test_buffers_have_independent_history_and_save_all(self):
        first = self.work / "first.txt"
        second = self.work / "second.txt"
        first.write_bytes(b"one\n")
        second.write_bytes(b"two\r\n")
        keys = "A!<Esc>:bn<CR>A?<Esc>:bp<CR>u<C-r>:b 2<CR>:wa<CR>:qa<CR>"
        self.assertEqual(self.ke(first, second, "--keys", keys), b"two?\r\n")
        self.assertEqual(first.read_bytes(), b"one!\n")
        self.assertEqual(second.read_bytes(), b"two?\r\n")

    def test_quit_cannot_lose_hidden_changes(self):
        self.ke("first", "second", "--keys", "iheld<Esc>:bn<CR>:q<CR>", error="changes")
        self.ke("first", "--keys", "iheld<Esc>:bd<CR>", error="Unsaved")
        self.ke("first", "--keys", "iheld<Esc>:qa!<CR>")
        self.assertFalse((self.work / "first").exists())

    def test_saveas_switches_paths_and_range_write_keeps_original(self):
        src = self.work / "notes.txt"
        src.write_bytes(b"A\nB\nC\n")
        self.ke(src, "-c", "2,3w excerpt.txt", "-c", "saveas copy.txt",
                "--keys", "ggA!<Esc>:wq<CR>")
        self.assertEqual((self.work / "excerpt.txt").read_bytes(), b"B\nC\n")
        self.assertEqual((self.work / "copy.txt").read_bytes(), b"A!\nB\nC\n")
        self.assertEqual(src.read_bytes(), b"A\nB\nC\n")

    def test_script_stops_at_first_error(self):
        path = self.work / "keep.txt"
        path.write_bytes(b"keep me")
        self.ke(path, "--keys", "iX<Esc>:Missing<CR>:w<CR>", error="Unknown command")
        self.ke(path, "-c", "%s/notfound/oops/", "-c", "w", error="Pattern not found")
        self.ke(path, "-R", "--keys", "iX<Esc>:w<CR>", error="Read-only")
        self.ke("-c", "w keep.txt", error="File exists")
        self.assertEqual(path.read_bytes(), b"keep me")

    def test_path_alias_cannot_overwrite_another_buffer(self):
        other = self.work / "other.txt"
        other.write_bytes(b"original")
        self.ke("new.txt", "other.txt", "-c", "w! ./other.txt", error="another buffer")
        self.assertEqual(other.read_bytes(), b"original")
        self.assertEqual(self.ke("other.txt", "./other.txt", "--keys", "A!<Esc>:bn<CR>"),
                         b"original!")

    def test_reject_binary_or_broken_text(self):
        path = self.work / "raw.txt"
        for data, error in ((b"one\0two", "Binary"), (b"\xff\xfe", "UTF-8")):
            with self.subTest(data=data):
                path.write_bytes(data)
                self.ke(path, "-c", "w!", error=error)
                self.assertEqual(path.read_bytes(), data)

    def test_write_does_not_replace_symlinks(self):
        real = self.work / "real"
        link = self.work / "link"
        real.write_bytes(b"untouched")
        try:
            link.symlink_to(real)
        except OSError as error:
            if getattr(error, "winerror", None) == 1314:
                self.skipTest("This Windows account cannot create symbolic links")
            raise
        self.ke(link, "--keys", "iX<Esc>:w!<CR>", error="link")
        self.assertTrue(link.is_symlink())
        self.assertEqual(real.read_bytes(), b"untouched")

    def test_edit_range_search_and_substitution(self):
        data = self.ke("--keys", "ione 1<CR>two 2<CR>one 3<Esc>gg/two<CR>ciwsecond<Esc>",
                       "-c", r"2,3s/(\w+) (\d+)/\2=\1/")
        self.assertEqual(data, b"one 1\n2=second\n3=one\n")

    def test_plugin_visual_edit_and_history(self):
        keys = "ihéllo λ<CR>next<Esc>gg0v4l<F6>u<C-r>"
        result = self.ke("--plugin-dir", PLUGINS, "--keys", keys)
        self.assertEqual(result, "HÉLLO λ\nnext\n".encode())

    def test_plugin_commands_reload_and_unload(self):
        keys = ("iacme<Esc>:map f5 Prefix // <CR><F5>:reload transform<CR>"
                "<F6>:unload transform<CR>oabc<Esc><F6>")
        result = self.ke("--plugin", PLUGINS / "transform.kplugin", "--keys", keys)
        self.assertEqual(result, b"// ACME\nabc\n")

    def test_example_config_in_visual_mode(self):
        # Use the distributed config, replacing only the relative plugin path.
        config = (PLUGINS.parent / "examples/ke.conf").read_text(encoding="utf-8")
        (self.work / "ke.conf").write_text(
            config.replace("plugindir plugins", "plugindir " + str(PLUGINS)), encoding="utf-8"
        )
        keys = "ione<CR>two<CR>three<CR>four<Esc>ggVjj<F8>"
        self.assertEqual(self.ke("--config", "ke.conf", "--keys", keys),
                         b"//one\n//two\n//three\nfour\n")
        self.assertEqual(self.ke("--config", "ke.conf", "--keys", keys + "u"),
                         b"one\ntwo\nthree\nfour\n")

    def test_commands_close_the_previous_insert_session(self):
        # B is a motion again. An explicit second insert must set the new dirty flag.
        self.assertEqual(self.ke("--keys", "iA", "-c", "enew", "--keys", "B<Esc>"), b"\n")
        self.ke("--keys", "iA", "-c", "enew", "--keys", "iB<Esc>:bd<CR>", error="Unsaved")
        self.assertEqual(self.ke("--keys", "i<b>title</b><Esc>"), b"<b>title</b>\n")

    def test_mixed_endings_are_normalized_only_on_request(self):
        path = self.work / "mixed.txt"
        original = b"one\r\ntwo\nthree\r\n"
        path.write_bytes(original)
        self.assertEqual(self.ke(path, "-c", "set ff=dos"), b"one\r\ntwo\r\nthree\r\n")
        self.assertEqual(self.ke(path, "-c", "set ff=unix"), b"one\ntwo\nthree\n")
        self.assertEqual(self.ke(path, "-c", "set ff=dos", "--keys", "u"), original)

    def test_explorer_opens_a_selected_file(self):
        (self.work / "一.txt").write_bytes(b"opened")
        self.assertEqual(self.ke(".", "--keys", "j<CR>"), b"opened")

    def test_pre_write_hook_uses_destination_and_can_be_undone(self):
        for name, written in (("new.kl", b"code\n"), ("new.txt", b"code   \n")):
            with self.subTest(name=name):
                args = ("--plugin-dir", PLUGINS, "--keys", "icode   <Esc>", "-c", "w " + name)
                if name.endswith(".kl"):
                    self.assertEqual(self.ke(*args, "--keys", "u"), b"code   \n")
                else:
                    self.assertEqual(self.ke(*args), written)
                self.assertEqual((self.work / name).read_bytes(), written)

    def test_plugin_error_aborts_before_save(self):
        self.ke("--plugin-dir", PLUGINS, "new.kl", "--keys", "iwork<Esc>:Prefix<CR>:w<CR>",
                error="Supply a prefix")
        self.assertFalse((self.work / "new.kl").exists())


if __name__ == "__main__":
    BINARY = Path(sys.argv.pop(1)).resolve(strict=True)
    unittest.main()
