# keditor

<img src="assets/pico/pico.png" align="right" width="104" height="104" alt="Pico, the Klassic mascot">

| **English** | [日本語](README-ja.md) |
| :---: | :---: |

**keditor** is a text editor with Vim keybindings, written in Klassic. Run `ke` in a terminal or `gke` in a desktop window. Both share the same editing commands, completion, split panes, file browser, and plugins. The build and packaging tools are written in Klassic too.

> **Both `ke` and `gke` start in Vim Normal mode by default.** Press `i` to type and Esc to return to Normal mode.
>
> Prefer to type right away? In `gke` v0.3.0 or later, press **F12** or choose **View → Switch Standard / Vim**. The title bar shows the current mode. Press F12 again to switch back.

![Lines of Klassic code containing Japanese text selected in Windows Terminal](docs/visual.png)

## Installation

**Linux x64 and ARM64, macOS on Apple Silicon**

```sh
curl -fsSL https://github.com/klassic/keditor/releases/latest/download/install.sh | sh
```

If `gke` quits on macOS with `object cannot be nil (key: NSFont)`, rerun the command above to update keditor. The v0.2.0 executable includes its own font lookup code, so updating Klassic alone won't fix the crash. Run `gke --version` to check that you have keditor 0.2.1 or later.

**Windows x64 (PowerShell)**

```powershell
irm https://github.com/klassic/keditor/releases/latest/download/install.ps1 | iex
```

The [shell installer](install.sh) and [PowerShell installer](install.ps1) verify the archive's SHA-256 checksum and install `ke`, `gke`, 53 file format plugins, and three general-purpose plugins for your user account. You don't need a compiler or administrator privileges. On Linux, `gke` requires GTK 3 and a display.

- On **Linux and macOS**, the installer stores the editor in `~/.local/share/keditor` and puts launchers in `~/.local/bin`. The installer updates `PATH` in your bash, zsh, or sh startup file if needed. To start the editor in your current shell, run `~/.local/bin/ke`.
- On **Windows**, the installer places the editor under `%LOCALAPPDATA%\Programs\keditor` and sets `PATH` and `KEDITOR_HOME` for your account.
- To choose a different parent directory, set `KEDITOR_PREFIX` before installing. Set `KEDITOR_NO_PATH=1` to leave shell startup files and persistent user environment variables unchanged.

Open a file with `ke notes.txt` or `gke notes.txt`. The installed editor loads the bundled plugins by default. One of them, `hygiene`, trims trailing whitespace when you save a `.kl` file. Use `--clean` to skip the defaults. Setting `KE_CONFIG` or passing `--config`, `--plugin`, or `--plugin-dir` also replaces the defaults with your own configuration.

## Desktop editor

![The gke desktop editor suggesting completions for pri in a Klassic file](docs/gke.png)

`gke` remembers your choice of Vim or Standard. If the title says **Standard** and `hjkl` types letters, press **F12** to return to Vim. `--clean` starts in Vim without reading or saving preferences. A configuration file or startup commands also start `gke` in Vim.

In Standard mode, use Ctrl-A to select all, Ctrl-C to copy, Esc to clear the selection, End to go to the end of the line and Ctrl-V to paste. Ctrl-Z undoes the paste. Save with Ctrl-S and reopen with File → Reload from disk. Use Ctrl-P to enter a command.

In Standard mode, drag or hold Shift and use the arrow keys to select text. Reverse direction to shrink the selection. Press Left or Right without Shift to go to the start or end. From the end of a line, Shift-Right selects just the line break. In both editors, Insert mode treats a letter with a combining accent or an emoji such as 👩‍💻 as one unit for Left, Right, Backspace and Delete.

In Vim mode, `h`, `l`, `x`, `r` and visual selections also work with whole characters. For example, in `Aが👩‍💻B`, press `0l2x` to leave `AB`, then `u` to restore the original text. A block selection includes any character it intersects on each line. The GUI draws a kana and its combining mark together when possible. This does not change the file's spelling or encoding. Column numbers still count Unicode code points.

Halfwidth kana such as `ﾊﾟ` and `ｶﾞ` occupy two cells. Click either half in `gke` to place the cursor on the same character. Press `x` in Vim mode to delete the kana and its mark together.

In Standard mode, Ctrl-X cuts the selection. With nothing selected, Ctrl-C and Ctrl-X leave the text and clipboard alone. Check the bottom line for the shortcuts you can use now, or press F1 for the full guide. The Edit menu also lists shortcuts that work in both modes.

When the window is narrow, some toolbar buttons disappear. As you zoom in, the shortcut hints at the bottom show fewer commands to fit the available space. Press F1 for the keyboard guide.

Press Ctrl-Shift-P to find an available command by name. For example, type `reload from disk` and press Enter. To reload a document with unsaved changes, confirm that you want to discard those changes. If the command is unavailable, check that you have saved the file.

In View → Settings, adjust the text size (9–28 pt), extra line spacing (0–12 px) and theme. **Use system UI font for wide characters** is on by default. Clear it to use the fixed-pitch font for all text. You can also hold Ctrl and scroll to zoom, then press Ctrl-0 to return to 14 pt. Preferences and window size live in `~/.keditor/desktop.json`. Use `--clean` to skip reading and writing these preferences.

In Vim mode, the block cursor and the Replace mode underline span both cells of a wide character. Insert mode uses a thin vertical caret.

### Preview replacements

Press Ctrl-H in Standard mode or choose Edit → Find and replace. Enter a search and replacement, then uncheck any changes you want to skip. Use F3 and Shift-F3 to navigate. Cancel leaves the document untouched. Apply checked commits one undoable edit.

The list shows 100 matches per page. Your choices carry across pages. Check all and Uncheck all affect every page. To change just a few matches, choose Uncheck all, tick the rows you want, then choose Apply checked. Go to match closes the dialog and places the cursor at the selected match without editing the text.

In Vim or the terminal use `:preview [iw] Tokyo => 東京`. The optional flags are `i` for case-insensitive, `w` for whole words, and `r` for regular expressions with captures such as `\1`. Run the command from Visual mode to limit it to the selection. Move with j/k, toggle with Space, then press Enter to apply or Esc to cancel.

For documents with at least 2,000 lines or 64 KiB of text, the desktop dialog and packaged interactive editors prepare matches in the background. Change the query or cancel while you wait. In the `:preview` progress panel, press Esc to stop or Tab to return to the document. Use `:preview` to reopen the list or `:previewstop` to cancel. If you edit the text, start a fresh search. For more than 20,000 matches, narrow the search or select a smaller range.

To split a list across lines, try `:preview [r] , + => \n` on `Mercury, Venus, Earth`. Press `j` and Space to skip the second match, then Enter. The first line now reads `Mercury` and the next reads `Venus, Earth`. Press `u` to restore the original list.

### Editing long documents

Use Ctrl-Shift-P to filter the command palette by name. In Standard mode use Ctrl-Space for Klassic completion. In Vim mode press Ctrl-X then Ctrl-O.

View → Settings also controls wrapping, whitespace marks, indentation guides, automatic indentation and bracket insertion. In the terminal use `:set wrap list guides autoindent pairs matchpairs`. Prefix an option with no to switch it off, as in `:set nowrap`. Wrapping leaves the saved text untouched. Lines over 64 KiB skip wrapping and syntax colors to limit rendering work.

| Action | Example |
| --- | --- |
| Type at the start of lines 2 through 5 | Run `:2,5cursors 1`, type and press Esc. This supports single-line input |
| Duplicate or move a range of lines | `:2,5duplicate`, `:2,5moveup`, `:2,5movedown` |
| Collapse and expand a range | `:2,5fold`, `:unfold`. Editing clears the fold |

### Working across files

Choose File → Choose folder or run `:Ex directory`, then press Esc to return to the document. Use `:find mkl` to match those letters in order in relative paths. Use `:grep station` to search saved files, or `:grep [.kl] station` to filter by suffix. Searches skip hidden entries and links and stop at 5,000 matching lines. In the terminal press Enter to continue a long scan or Esc to cancel.

To keep editing, press Tab while the search is running, or start with `:grep! station` or `:find! mkl`. Both editors continue searching while waiting for input. Use `:results` to see progress or results, and File → Stop search or `:grepstop` to cancel. Searches read at most 64 KiB at a time. Files that change size or modification time between blocks are skipped.

Press Enter on a result to jump there. Use `:results` for the list and `:back` for your original position. Use `:goto 12:4` for line 12, character 4. Drag a tab or run `:tabmove 2` to reorder it. Use `:pin` to toggle close protection and `:reopen` to reopen a closed file from disk.

Toggle the sidebar with View → File tree. Click a folder to expand or collapse it, or the heading to refresh. Drag the sidebar edge or a split divider to resize it. In the `:Ex` browser press Space on a folder to toggle it.

Use `:newfile path` to create an empty file and `:movefile path` to move or rename the current file. Existing destinations are refused. Use `:trash!` to move a saved file to a sibling backup ending in `.deleted-timestamp` and close it. Use `:reopen` immediately to open the backup.

Use `:recent` for recent files and folders. Choose **File → Restore last session** or run `:resume` to reopen files from disk with their pins and cursor positions. If you quit with two panes open (File → Quit or `:qa`), the editor restores their sizes, scroll positions and focus. Both panes must show saved files. They can show different parts of the same file. An existing split stays as it is.

The editor records paths and view settings in `~/.keditor/session.json` on exit. Use `--clean` to skip reading and writing this history. Recover unsaved text with `:recover`.

### Editing Klassic code

Put the official `klassic` release on PATH or set `KLASSIC` to its absolute path. The editor sends the current .kl document and other open .kl files in the same directory to the local language server. Press Ctrl-X then Ctrl-O in Insert mode for completion. Use `:definition` to jump to a definition, `:references` for a reference list and `:Outline` for document symbols. Select a diagnostic from `:Check` and press Enter to jump to it. Use `:Format` before saving. Ctrl-N still offers word completion when the language server is unavailable.

#### Run a file and fix an error

Open `hello.kl` in `ke` or `gke`. Press `i`, type `println("Hello")`, press Esc and save with `:w`. Press **F10** to see `Hello` and the exit code. Press `q` to return to the code. Try changing the line to `println(missing)`, saving and pressing F10 again. Press Enter on the error to land on `missing`. Fix it, save and run again.

| Action | Command | Shortcut |
| --- | --- | --- |
| Build and run the saved file | `:Run` | F10 |
| Run the file’s `@test` functions | `:Test` | F11 |
| Run tests in the file’s directory | `:Test .` | |
| Search the standard library | `:Kdoc println` or `:Kdoc` for the word under the cursor | K in Vim Normal mode |
| Hide output and keep editing | `q` or Esc in the panel | |
| Reopen the last output | `:Output` | |
| Stop the active command | `:Stop` | Ctrl-G |

These actions are also in the **Klassic** menu in `gke`. In the output panel, use j/k to select a compiler message or test stack frame for a file in the same directory. Press Enter to jump there and `:back` to return.

**Run and Test execute local code with your permissions.** Only use them on trusted files. Save open `.kl` files in the same directory first (`:wa` saves all changed buffers). The program runs in the file’s directory with standard input closed. The panel shows up to 64 KiB of combined output per process. The packaged editors can keep editing during a run. Startup commands, macros, headless mode and the portable `klassic build` terminal wait up to two minutes.

### Keep editing while a large file opens

When you open one file of 512 KiB or more, **Opening…** appears. Wait to switch to the new file automatically. If you type or move around in your current draft, it keeps focus and the incoming file opens in a separate tab. Typing during startup leaves your text in an untitled draft. Press Ctrl-G or choose File → Cancel open to stop. If the editor detects a change on disk during loading, check the file and open it again.

The packaged editors and `klassic build.kl` builds support this at startup, via Open, drag and drop, the file tree, recent files, search results and `:e`. Opening several files together, reloading, running an open hook, startup commands and macro playback wait for the file to load to preserve operation order.

### Saving and recovery

Press Ctrl-S in either editor to save the current version. For named documents of about 512 KiB or more, you can keep typing during conversion. Later edits stay marked as unsaved. While **Saving…** is visible, press Ctrl-G or choose File → Cancel save to leave the original file untouched. Wait for completion or cancel before closing the file or starting another large save.

Use the packaged programs or build with `klassic build.kl` for timed terminal input. The portable `klassic build` entry point saves synchronously and advances background searches on each keypress. The final disk check and replacement still run on the editor thread. Save as, Save all, Ex commands such as `:w`, scripts and files with matching save hooks use synchronous saves.

File → Save all saves documents in tab order. If you cancel, earlier saves remain on disk. When quitting, each unsaved document gets a Save, Discard or Cancel prompt. A later Cancel keeps even the tabs you marked for discard open. When a file appears on disk after you started editing a new document, saving opens the same comparison as an external change. For a deleted file, choose Save as or Overwrite to recreate it at its original path.

If the file you opened disappears, File → Reload from disk, `:e` and `:e!` keep the text and undo history. Use Save as or `:saveas other-name` to keep a copy. Reloading an existing zero-byte file still opens an empty document.

If another app saves again while you are comparing versions, `gke` stops Overwrite or Reload from disk and keeps your edits. Press Ctrl-S again to review the latest version. If an existing Save as destination changes while you confirm replacement, choose Save as again and check the destination.

After an external change, use `:diskdiff` to compare disk and editor text. Use `:saveas other-name` to keep both, `:e!` to discard your edits, or `:w!` to overwrite the file. The GUI also offers these choices. Use `:set bomb` or `:set nobomb` for the UTF-8 BOM, `:set ff=dos` or `:set ff=unix` for CRLF or LF, and `:set eol` or `:set noeol` for the final newline.

#### Edit a Windows Shift_JIS file

UTF-8 is the default. For Windows Shift_JIS (CP932), choose **File → Encoding → Open as Shift_JIS (CP932)** or run `ke --encoding cp932 notes.txt`. From either editor use `:e ++enc=cp932 notes.txt`. In Standard mode use Ctrl-P in place of the initial colon. The status bar shows CP932. Normal saves retain that encoding. Headless output stays UTF-8.

- To keep the original file, run `:set fenc=utf-8` and then `:saveas notes-utf8.txt`. To convert back, use `:set fenc=cp932` and save. The File → Encoding menu offers both conversions. Undo reverses the choice. Selecting CP932 removes the UTF-8 BOM.
- If a character cannot be encoded, keditor identifies its line and column and stops before writing, even with `:w!`. Edit the character or save in UTF-8. Drafts keep the full Unicode text.
- Use `:grep ++enc=cp932 [.txt] 東京` to search a folder of CP932 files. The results open with that encoding. Files with invalid sequences are skipped. Choose the encoding for each search, especially in folders that mix encodings.

The [CP932 mapping](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP932.TXT) includes Windows extensions. Some characters have multiple byte sequences. Saving unchanged text preserves the original bytes. A character moved to another byte offset can use a different equivalent sequence. Unassigned codes and private user-defined characters are unsupported.

Interactive sessions write plaintext drafts under `~/.keditor/recovery` after terminal input or about every 750 ms in the GUI. Each running editor locks its own recovery folder. After a crash, choose File → Recover drafts or `:recover` to refresh the list, then Enter to open an unnamed copy. Compare it with the original, save it separately and use `:recover! number` to remove a draft you no longer need. Drafts from older builds without locks can still appear while those builds are running. Set `KE_STATE_HOME` to change the parent directory.

For documents with 512 KiB or more of internal text, the packaged editors write one large draft at a time in the background. You can keep typing. When a write finishes, the editor checks for newer edits and other tabs waiting for backup. After a crash, the most recent completed draft may be missing your last keystrokes. Save important changes with Ctrl-S.

| Action | Desktop controls |
| --- | --- |
| Open and save | Ctrl-Shift-O to open, Ctrl-S to save, Ctrl-Shift-S to save as |
| Switch buffers | Click a tab, or use Ctrl-Tab and Ctrl-Shift-Tab |
| Select text | Drag to select, double-click a word, or click a line number to select the line |
| Copy, cut, and paste | Ctrl-Shift-C, Ctrl-Shift-X, and Ctrl-Shift-V. In Normal mode, Ctrl-V starts a rectangular selection |
| Enter Japanese text | On Windows, turn on the Japanese IME in Standard or Vim Insert mode. Select and confirm a candidate to insert it directly. To cancel, press Esc before switching windows. Google Japanese Input can commit text when focus moves to another window. Ctrl-I pauses automatic input until the IME is switched off and back on |
| Compose manually | With automatic input off, Ctrl-I opens a field at the caret on all platforms. After confirming the candidate, press Enter again to insert the text or Ctrl-I to cancel. Ctrl-Shift-I opens a separate dialog |
| Change font size | Hold Ctrl and scroll the mouse wheel, or use the View menu. Ctrl-0 resets to 14 pt. Latin text uses a fixed-pitch face. Wide characters use the system UI font centered in two cells. A glyph too wide even at 6 pt appears as a box. Its text stays intact |
| Run plugins | The Plugins menu and toolbar offer actions for the current file type |

On Linux with IBus and Mozc, press Ctrl-I to compose at the caret. If the candidate list appears far from the text when using `GDK_SCALE=2` on X11, try setting it for the editor alone with `GDK_SCALE=2 gke`. Leave the input method at its normal scale.

## Manual installation

Download the archive for your platform from the [latest release](https://github.com/klassic/keditor/releases/latest).

| Platform | Archive |
| --- | --- |
| Windows x64 | [ke-windows-x86_64.zip](https://github.com/klassic/keditor/releases/latest/download/ke-windows-x86_64.zip) |
| Linux x64 | [ke-linux-x86_64.tar.gz](https://github.com/klassic/keditor/releases/latest/download/ke-linux-x86_64.tar.gz) |
| Linux ARM64 | [ke-linux-aarch64.tar.gz](https://github.com/klassic/keditor/releases/latest/download/ke-linux-aarch64.tar.gz) |
| macOS on Apple Silicon | [ke-macos-aarch64.tar.gz](https://github.com/klassic/keditor/releases/latest/download/ke-macos-aarch64.tar.gz) |

Check the archive against [SHA256SUMS](https://github.com/klassic/keditor/releases/latest/download/SHA256SUMS). Extract it, open a terminal in the extracted `ke` directory, and load the sample configuration so the editor can find the bundled plugins.

```powershell
# Windows Terminal
.\ke.exe --config examples/ke.conf examples/timetable.kl
```

```sh
# Linux / macOS
./ke --config examples/ke.conf examples/timetable.kl
```

## First steps

Run `ke notes.txt` to edit a file or `ke .` to browse the current directory. You can pass several filenames to open them in separate buffers.

Try these steps with the sample file and configuration above.

1. Press `i`, type some text, then press Esc to return to Normal mode.
2. Type `Vjj` to select three lines. Press F8 to prefix each line with `//`. Press `u` to undo or Ctrl-R to redo.
3. Type `:saveas notes.kl` and press Enter to save a copy and keep editing under the new name.
4. Use `:wq` to save and quit or `:q!` to discard changes and quit. Press F1 in the editor to open [Quick Help](docs/help.png).

## Keybindings and commands

| Action | Keys and commands |
| --- | --- |
| Move | `h j k l`, arrow keys, `w b e W B E`, `0 ^ $`, `gg G 42G`, `f t F T`, `; ,`, `%`, `{ }` |
| Scroll | Ctrl-D, Ctrl-U, Ctrl-F, Ctrl-B, `zz zt zb`, `H M L` |
| Insert and replace | `i a I A o O`, `r R`, Ctrl-W and Ctrl-U in Insert mode, Delete |
| Complete text | Ctrl-N and Ctrl-P select a suggestion, Tab accepts it, and Ctrl-E dismisses it. Ctrl-X Ctrl-O requests type-aware Klassic completion |
| Edit | `x X d c y p P J ~`, `dd cc yy`, `D C Y`, `>> << ==`, `gU gu`, `.` |
| Select and edit ranges | `v` for characters, `V` for lines, Ctrl-V for a rectangle. Try `2d3w`, `ci"`, `da(`, `yiw`, or `I` after a rectangular selection |
| Registers and marks | `"ayy`, `"ap`, `:reg`, `ma`, `'a`, or a backtick followed by `a` |
| Record and replay macros | `qa` starts recording into register `a` and `q` stops. Replay with `@a`, `3@a`, or `@@` |
| Search | `/text`, `?text`, `n N * #`, `:noh`. At a prompt, use Up and Down for history and Tab for command completion |
| Replace with a regular expression | `:s/old/new/`, `:%s/old/new/gi`, `:2,5s#(\w+)=(\d+)#\2: \1#g`. Press `:` after making a selection to act on the selected lines |
| Work with files | Ctrl-S, `:w`, `:wq`, `:x`, `:e file`, `:e!`, `:r file`, `:2,4w excerpt.txt`, `:sort`, `:sort!` |
| Browse files | `:Ex [dir]` opens the browser. Enter opens an item, `-` goes up a directory, `.` toggles hidden entries, and `q` returns to the editor |
| Manage buffers | `:enew`, `:ls` then Enter, `:b 2`, `:bn`, `:bp`, `:bd`, `:wa`, `:qa`, `:qa!` |
| Split the window | `:vs [file]` opens panes side by side. `:sp [file]` stacks them. Ctrl-W w switches panes, and `:only` keeps just the current pane |

![Searching for words with the sample file and plugin source open side by side](docs/split.png)

You can open up to two panes. Two views of the same file share edits and undo history but keep separate cursor positions. In a split window, `:q` closes the current pane. Use `:qa` to quit the editor. If any buffer has unsaved changes, keditor stops and lets you decide what to do.

## Completion

Run `ke examples/timetable.kl` from the project or extracted archive directory. Type `16ggO` to insert a blank line above line 16. Type `pri` and press Tab to complete `println`. Press Esc to return to Normal mode. Pressing `u` now undoes the entire insertion, including the blank line.

![The completion menu suggesting println and other built-in functions after typing pri](docs/completion.png)

In Insert and Replace modes, type two characters to see matching words from nearby lines and other open buffers. This works with Japanese words too. In `.kl` files and unnamed buffers, the editor also suggests Klassic keywords, types, and common built-in functions. Word completion works without a compiler.

| Key | Effect |
| --- | --- |
| Ctrl-N / Ctrl-P | Search all buffers and select the next or previous match. The list holds up to 100 word suggestions |
| ↓ / ↑ | Move to the next or previous item in the menu |
| Tab / Ctrl-Y | Accept the selected item, or the first suggestion if none is selected. With the menu closed, Tab indents as usual |
| Enter | Accept the selected item, or insert a newline if none is selected |
| Ctrl-E | Close the menu and keep what you typed |
| Esc | Accept the selected item, if any, and return to Normal mode |

Keep typing to narrow the list. After selecting a suggestion, typing `(` or a space accepts the suggestion and inserts that character. Use `:set noautocomplete` or `:set noac` to show suggestions only on request. Use `:set ac` to turn automatic suggestions back on. With `:set ic`, matching ignores ASCII case and completion preserves the original spelling.

### Type-aware completion for Klassic

Put `klassic` on your `PATH` or set `KLASSIC` to the absolute path of the executable. In Insert mode, press **Ctrl-X Ctrl-O** to have the local `klassic lsp` process analyze the current buffer, including unsaved edits.

For example, on a new line above line 16 of `examples/timetable.kl`, type `println(stop.` and press Ctrl-X Ctrl-O. Select `name` to see its type, `String`, at the bottom of the screen. You can also complete imports such as `import std.un` and names such as `Map#ge`.

![Fields and methods for stop, with the type String shown for the selected name field](docs/symbols.png)

The editor starts the compiler only when you request type-aware completion. It sends the current buffer over standard input and waits up to three seconds. It skips suggestions that would require adding an import on another line.

## Configuration and plugins

Try the [NumberLines tutorial and SDK reference](plugins/WORKSHOP.md). In Standard mode choose Plugins → New plugin…, enter `NumberLines` and choose Build current plugin. Open plugin sample, select two lines and use Run plugin command… to run `NumberLines`.

In `ke` or Vim mode, run `:pluginnew NumberLines`, `:pluginbuild NumberLines` and `:pluginsample NumberLines`. Select two lines and run `:NumberLines`.

Load a configuration file such as [examples/ke.conf](examples/ke.conf) with `--config FILE`, set `KE_CONFIG`, or run `:source FILE` inside the editor. Relative paths start from the directory where you launched keditor. For a configuration you use from several directories, use absolute paths or `~/`.

```text
set theme=dark nu rnu ai et ts=4 syntax hls
plugindir plugins
map f2 Check
map f3 Format
map f4 Outline
map f5 Stats
map f8 Prefix //
map f9 Unprefix //
```

Other options include `:set theme=light`, `:set theme=mono`, `:set nonu nornu`, and `:set ignorecase`. If `NO_COLOR` is set, the default theme is `mono`. Use `:set ff=dos` for CRLF, `:set ff=unix` for LF, or `:set noeol` to omit the final newline.

**Enable only plugins you trust.** Each plugin executable runs with your user permissions and receives the current buffer and selection as JSON. keditor does not automatically search the working directory for plugins to run.

- Use `:plugins` to list plugins, `:plugin FILE` or `:plugindir DIR` to add them, `:reload [name]` to reload them, and `:unload name` to remove one.
- `transform` provides `:Upper`, `:Lower`, `:Prefix`, and `:Unprefix`. Press F6 to uppercase the selection or current line.
- `hygiene` provides `:Stats` and `:Trim`. **When enabled, it removes trailing spaces and tabs every time you save a `.kl` file.** You can undo this change.
- Plugins can register commands, mode-specific keybindings, and hooks that run when you open a file, before saving, or after saving. The [plugin development guide](plugins/README.md) covers the JSON protocol and includes a minimal example.

![Three selected lines commented out with the results of the Stats command](docs/plugin.png)

### File format plugins

Each supported format has a directory under `plugins/`. See the [format guide](plugins/FORMATS.md) for the full list. To try the JSON plugin, build the editor and plugins from the repository root, then open the sample file. On Windows, use `.\build\ke.exe` in place of `./build/ke`.

```sh
klassic build.kl
./build/ke --config examples/ke.conf plugins/json/example.json
```

1. Press F2 to validate the JSON and F3 to format it. Press F4 to list the keys, select one, and press Enter to jump to it.
2. Run `:vs plugins/yaml/example.yaml` to open the YAML sample on the right. Use `:ft` to see the commands available for the current file.
3. Run `:ToJson` to convert the YAML to JSON. Press `u` to undo, or run `:saveas route.json` to keep the result in a separate file.

![JSON and YAML samples in split panes after formatting both with F3](docs/formats.png)

The filename determines syntax highlighting, completion suggestions, comment delimiters, and how the plugin finds headings. Of the 53 supported formats, 16 also have dedicated commands for tasks such as validation and conversion. File format plugins do not automatically reformat files on save.

## Build from source

You need **Klassic v0.16.0 or later**. Download `klassic` from the [official releases](https://github.com/klassic/klassic/releases/latest) and add it to your `PATH`. Starting with keditor v0.2.1, modules use `export` to declare their public interfaces.

```sh
klassic --version
git clone https://github.com/klassic/keditor.git
cd keditor
klassic build
```

This builds the terminal editor at `build/ke.exe` on Windows or `build/ke` on Linux and macOS. Run `klassic run -- examples/timetable.kl` to build the editor and open the sample in one step.

To **build both editors and all plugins**, run `klassic build.kl` from the repository root. The [build script](build.kl) reads `plugins/<name>/<name>.kplugin` and builds each plugin executable in its own directory. You can also [build individual plugins](plugins/README.md#サンプルを試す).

```sh
klassic build.kl
./build/gke --config examples/ke.conf plugins/json/example.json
```

If `klassic` isn't on your `PATH`, set `KLASSIC` to its absolute path and use the same executable to run the build script. For example, run `"$KLASSIC" build.kl` in a shell or `& $env:KLASSIC build.kl` in PowerShell.

The v0.4.0 binaries were built with [Klassic v0.17.0](https://github.com/klassic/klassic/releases/tag/v0.17.0). On macOS, the [font lookup](https://github.com/klassic/klassic/pull/975) tries Menlo, then the user's fixed-pitch font, then the system font. To enforce the same font requirements as the release build, pass `--require-mono`. The build stops if either `std.gui.drawMonoText` or `monoTextWidth` is missing.

### Tests and packaging

You can build, test, and package keditor with Klassic alone. No Python installation is required.

- `--test` runs the unit tests, then exercises all file format plugins, the CLI, the terminal editor, and the GUI. Terminal tests use a hidden console on Windows and a pseudoterminal on Linux and macOS. Linux tests need glibc and GTK 3. Install `xvfb-run` if you don't have a display.
- `--package` creates a ZIP or tar.gz archive in `build/` using `std.archive` and `std.compress`.

```sh
klassic build.kl --test --package
klassic build.kl --target linux-aarch64 --package
klassic test src
klassic run -- --headless --keys 'iHello world<Esc>0ciwGoodbye<Esc>'
```

The last example prints `Goodbye world`. With `--headless`, the editor writes the final buffer to standard output and exits with status 1 on a script error. **Save commands still write to disk.** You can repeat `-c 'set ic'` and `--keys '...'`. Key names include `<Esc>`, `<CR>`, `<C-r>`, `<F6>`, and `<lt>`.

<a name="実装を読む"></a>

### Source code guide

| Files | Responsibilities |
| --- | --- |
| [terminal_app.kl](src/terminal_app.kl) and [session.kl](src/session.kl) | Terminal mode restoration, command-line arguments, startup, and panes |
| [desktop.kl](src/desktop.kl) and [desktop_grid.kl](src/desktop_grid.kl) | Desktop menus, tabs, mouse input, and text rendering |
| [keys.kl](src/keys.kl) | Modes, counts, operators, macros, and repeating changes with `.` |
| [completion.kl](src/completion.kl) and [omni.kl](src/omni.kl) | Word suggestions, communication with the Klassic language server, and type-aware completion |
| [klassic_tools.kl](src/klassic_tools.kl) | Run and test files, look up symbols, and collect output and diagnostic locations |
| [edit.kl](src/edit.kl) and [motion.kl](src/motion.kl) | Character, line, and block edits, cursor motions, and text objects |
| [document.kl](src/document.kl) | Per-buffer undo history, tracking unsaved changes, and file I/O |
| [commands.kl](src/commands.kl) and [substitute.kl](src/substitute.kl) | Ex commands, line ranges, and regular expression substitutions |
| [screen.kl](src/screen.kl) and [explorer.kl](src/explorer.kl) | ANSI rendering, display widths, syntax highlighting, and the file browser |
| [plugins.kl](src/plugins.kl) and [plugin_api.kl](src/plugin_api.kl) | Plugin registration, child processes, timeouts, and response validation |
| [filetype.kl](src/filetype.kl) and [format_api.kl](src/format_api.kl) | File type detection, format settings, and selection handling |

### Compatibility and limitations

- **Text files.** keditor edits UTF-8 and explicitly selected CP932 text. It preserves the byte order mark (BOM), LF or CRLF line endings, and the presence or absence of a final newline. In files with mixed line endings, a CR before an LF may appear as a control character. New files use LF and end with a newline.
- **Saving and recovery.** The editor writes a temporary file in the same directory and uses `std.file.replaceFile` to replace the original. It stops a normal save if it detects external changes and refuses to overwrite symbolic links. Drafts preserve the text. Undo history lives in memory.
- **Vim compatibility.** keditor supports common Vim commands but does not run Vimscript. Ordinary searches match literal text. Substitutions use `std.regex`. Case-insensitive matching covers ASCII letters.
- **Display.** Positions use Unicode code points. Rendering accounts for grapheme clusters and terminal cell widths. Highlighting looks back up to 1,000 lines for multiline comments and strings. The terminal editor picks up a resize on the next input.
- **Platform tests.** The [Windows console](tests/windows_smoke.kl) and [Unix pseudoterminal](tests/pty_smoke.kl) tests send keystrokes to the executable and check both the saved file and terminal mode restoration. On macOS, CI installs `gke` from the archive and launches it twice, first with no arguments and then with plugins in split panes.
