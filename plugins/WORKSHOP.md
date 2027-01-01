# Write a Klassic plugin in keditor

**English** | [日本語](WORKSHOP-ja.md)

Use a development build of keditor and [official Klassic](https://github.com/klassic/klassic/releases). Check `klassic --version`. We tested 0.17.0. Set `KLASSIC` to its absolute path if needed.

## Number selected lines

Start `ke`. In `gke`, press F12 once if the title says Standard. Type each command with its colon and press Enter.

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
| `mapSelection(doc, (text) => changed)` | Transforms the selected portion of each line, including rectangles. |
| `insertAtCursor(doc, text)` | Inserts text and moves the cursor. Newlines are allowed. |

`doc.lines` contains the entire unsaved document without line endings. `row`, `col`, `anchorRow` and `anchorCol` start at zero. Columns count Unicode code points. The request also includes `event`, `command`, `arguments`, `path` and `mode`. Return a `PluginReply` with `lines`, `row`, `col`, `message` or `options`, or return `error` to reject the operation. Keep at least one line. Lines cannot contain LF or NUL.

Import `plugin_api` and `plugin_sdk` and try one of these snippets at a time.

- `serve((doc) => PluginReply { message = "Hello World" })`
- With `import std.time.{nowIso}`, use `serve((doc) => insertAtCursor(doc, nowIso()))`.
- With `import std.unicode.{upperCase}`, use `serve((doc) => mapSelection(doc, (s) => upperCase(s)))`.

The bundled transform, hygiene, Markdown and JSON plugins demonstrate keyboard mappings, save hooks and format-specific commands.

## Distribution and updates

Share main.kl, the SDK, API file, .kplugin manifest, sample.txt and license. Review the repository, revision, command names, hooks and source before installing a local directory or GitHub release. Executables run with your privileges, inherit the environment and receive the entire buffer. A timeout cannot undo external side effects.

Create a project with `:pluginnew Name`, close its source tab and copy the reviewed files into that project. Run `:pluginbuild Name`. Repeat with reviewed changes to update. For a reviewed binary release, extract into a dedicated directory and run `:plugin /absolute/path/Name.kplugin`. Use `:reload Name` after updating or `:unload Name` to disable it for this session. Keep a copy of the last working release until verification succeeds.
