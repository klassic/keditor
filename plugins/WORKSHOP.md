# Write a Klassic plugin in keditor

**English** | [日本語](WORKSHOP-ja.md)

Use a development build of keditor and [official Klassic](https://github.com/klassic/klassic/releases). Check `klassic --version`. We tested 0.17.0. Set `KLASSIC` to its absolute path if needed.

## Number selected lines in Standard mode

Open `gke`. If the title bar says Vim, press F12 to switch to Standard. Use the Plugins menu to number just the first two lines of a sample file.

1. Choose **Plugins → New plugin…** and enter `NumberLines`. The generated `main.kl` already contains the numbering code.
2. Choose **Plugins → Build current plugin**. When the status line says `Loaded NumberLines`, choose **Plugins → Open plugin sample**.
3. Start at the beginning of `Mercury`. Hold Shift and press Down twice. The selection ends at the start of the third line.
4. Choose **Plugins → Run plugin command…**, [search for `NumberLines`](../docs/screens/after/plugin-run.png) and click Run. Check that the third line has no number.

```text
1. Mercury
2. Venus
Earth
```

Ctrl-Z removes both numbers. Press Ctrl-Y to redo, then Ctrl-Z to undo again.

To change the numbering style, choose **Plugins → Open plugin source**. Replace `". "` with `") "` in `main.kl` and save with Ctrl-S. Repeat from step 2. When the sample reopens, click at the start of `Mercury` before selecting the lines. The first line should now read `1) Mercury`.

## Terminal and Vim mode

In `ke` or Vim mode in `gke`, type each command with its colon and press Enter. If you already built the plugin in Standard mode, use `:pluginuse NumberLines` in a fresh session and start at step 3.

1. Run `:pluginnew NumberLines`. It opens main.kl in a new project under `~/.keditor/projects/NumberLines`. This is the entire plugin.

   ```klassic
   import plugin_sdk.{serve, mapLines}

   serve((doc) => mapLines(doc, (n, line) => toString(n) + ". " + line))
   ```

2. Run `:pluginbuild NumberLines`. This compiles the saved source, validates the manifest and loads the new executable. A failed build keeps the previous executable registered. A main.kl diagnostic moves the cursor to the reported position.
3. Run `:pluginsample NumberLines`. Press `ggVj`, type `:NumberLines` and press Enter. Keep the selection prefix that appears automatically. Expect “1. Mercury”, “2. Venus” and “Earth”. Press `u` to undo both changes and Ctrl-R to redo. Press `u` again.
4. Run `:pluginsource NumberLines`. Use `:%s/[.] /) /g`, then `:w` and `:pluginbuild NumberLines`. Repeat step 3. The first line now reads “1) Mercury”.
5. In another session load the last successful build with `:pluginuse NumberLines`. In Standard mode use Ctrl-P instead of the colon and Ctrl-A to select all. Ctrl-Z undoes the changes.

## API

The project includes [plugin_sdk.kl](../src/plugin_sdk.kl) and [plugin_api.kl](../src/plugin_api.kl).

| Function | Result |
|---|---|
| `serve(handler)` | Decodes one request and sends the handler's reply. A thrown error becomes an error reply. |
| `selectedRows(doc)` | Inclusive zero-based row pair. Without a selection both rows are the cursor row. |
| `mapLines(doc, (n, line) => text)` | Replaces whole lines. Numbering starts at one within the selection. |
| `mapSelection(doc, (text) => changed)` | Transforms the selected part of each line. If a rectangle crosses part of a combined character, the callback receives the whole character. |
| `insertAtCursor(doc, text)` | Inserts text and moves the cursor. Newlines are allowed. |

`doc.lines` contains the entire unsaved document without line endings. `row`, `col`, `anchorRow` and `anchorCol` start at zero. Columns count Unicode code points. The request also includes `event`, `command`, `arguments`, `path` and `mode`. Return a `PluginReply` with `lines`, `row`, `col`, `message` or `options`, or return `error` to reject the operation. Keep at least one line. Lines cannot contain LF or NUL.

Import `plugin_api` and `plugin_sdk` and try one of these snippets at a time.

- `serve((doc) => PluginReply { message = "Hello World" })`
- With `import std.time.{nowIso}`, use `serve((doc) => insertAtCursor(doc, nowIso()))`.
- With `import std.unicode.{upperCase}`, use `serve((doc) => mapSelection(doc, (s) => upperCase(s)))`.

The bundled transform, hygiene, Markdown and JSON plugins demonstrate keyboard mappings, save hooks and format-specific commands.

## Installing and managing plugins

Use `:inspect /absolute/path/Name.kplugin` to check the program path, commands, hooks, supported formats and publisher information without running the program. Verify the download independently. Anyone can write the `source`, `author`, `description` and `release` fields. Press Esc and run `:install Name` only for a trusted installation. This registers that location, so keep it in a stable directory.

Choose Plugins → Manage installed plugins or use `:manage`. Select a row and press Enter to inspect, d to disable, e to enable, r to reload, or x to unregister. Removing an entry leaves the files on disk. Use `:pluginset Name key=value` to override a default from the manifest's `settings` object. These overrides and enabled states live in `~/.keditor/plugins.json`. Keep secrets out of this file. Use `--clean` to skip it. The `:plugins` list also includes session plugins from a config or `--plugin-dir`.

## Extending the editor

The [desk example](desk.kl) implements `:Hello`, `:Stamp`, `:SelectLine`, `:FindTodo`, `:DeskHelp` and `:ToolVersion`. For the last command register desk separately and set `:pluginset desk compiler=/absolute/path/to/klassic`. It runs that executable with `--version` and sends no document to it. Enable only one copy of desk.

- `setting(doc, key, fallback)` reads one string. `selectRange(first, from, last, to, mode)` returns a selection with inclusive endpoints. Use VISUAL, V-LINE or V-BLOCK. The default is VISUAL.
- Return `diagnostics` as a list of `PluginDiagnostic { row; col; message }`. Press Enter on a row to jump. Use `items` for a read-only list of strings, `message` for the status line or `dialog` for a GUI alert. The terminal shows dialog text on its status line.
- Limit all automatic events to selected paths with `"hookSuffixes":[".kl",".txt"]`. Suffix matches are case-sensitive. Omit the field to receive events for every file. Manual commands still work on all paths.
- The [desk manifest](desk.kplugin) shows how to supply completion words. The [format guide](FORMATS.md) covers syntax and file patterns. Declare a command in `commands`, map it with `keys` or set `hooks` to any of open, pre-write and post-write. For example, `"keys":{"NORMAL f10":"Stamp"}` maps F10. Use `"toolbar":["Stamp"]` for a GUI button. The GUI builds its Commands menu and toolbar at startup. Newly loaded commands work immediately from Plugins → Run plugin command…, the command palette and the command line.

## Distribution and updates

Share main.kl, the SDK, API file, .kplugin manifest, sample.txt and license. Review the repository, revision, command names, hooks and source before installing a local directory or GitHub release. Executables run with your privileges, inherit the environment and receive the entire buffer. A timeout cannot undo external side effects.

Create a project with `:pluginnew Name`, close its source tab and copy the reviewed files into that project. Run `:pluginbuild Name`. Repeat with reviewed changes to update. For a reviewed binary release, extract into a dedicated directory and run `:plugin /absolute/path/Name.kplugin`. Use `:reload Name` after updating or `:unload Name` to disable it for this session. Keep a copy of the last working release until verification succeeds.
