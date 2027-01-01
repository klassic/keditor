# keditor で Klassic プラグインを書く

[English](WORKSHOP.md) | **日本語**

keditor v0.3.0 以降と [Klassic 公式配布版](https://github.com/klassic/klassic/releases) を使います。`klassic --version` で版を確認してください。検証には 0.17.0 を使いました。PATH にない場合は環境変数 `KLASSIC` に絶対パスを指定します。

## 標準編集で選んだ行に連番を付ける

`gke` を開き、タイトルバーに Vim と表示されていたら F12 で標準編集（Standard）に切り替えます。サンプルの先頭2行だけに番号を付けてみましょう。

1. **Plugins → New plugin…** を選び、`NumberLines` と入力します。生成された `main.kl` には連番を付けるコードが入っています。
2. **Plugins → Build current plugin** を選びます。画面下に `Loaded NumberLines` と出たら、**Plugins → Open plugin sample** を選びます。
3. `Mercury` の先頭で Shift を押しながら ↓ を2回押します。選択の終点は3行目の先頭です。
4. **Plugins → Run plugin command…** で [`NumberLines` を検索](../docs/screens/after/plugin-run.png)し、Run を押します。3行目に番号が付いていないことを確認します。

```text
1. Mercury
2. Venus
Earth
```

Ctrl-Z で2行とも元に戻ります。Ctrl-Y でやり直し、もう一度 Ctrl-Z で番号を消します。

連番の書式を変えるには、**Plugins → Open plugin source** で `main.kl` に戻ります。`". "` を `") "` に変え、Ctrl-S で保存します。手順2から繰り返すと、先頭行が `1) Mercury` になります。サンプルを再び開いたときは、`Mercury` の先頭をクリックしてから選択してください。

## 端末版と Vim モードでの操作

`ke` または Vim モードの `gke` で、先頭のコロンから入力して Enter で実行します。標準編集でビルド済みの場合は、新しいセッションで `:pluginuse NumberLines` と入力して読み込み、手順3から試せます。

1. `:pluginnew NumberLines` で `~/.keditor/projects/NumberLines` に作業用フォルダを作り、main.kl を開きます。これがプラグインの全文です。

   ```klassic
   import plugin_sdk.{serve, mapLines}

   serve((doc) => mapLines(doc, (n, line) => toString(n) + ". " + line))
   ```

2. `:pluginbuild NumberLines` で保存済みのソースをビルドします。マニフェストの検証に成功すると新しい実行ファイルが読み込まれます。失敗時は直前の実行ファイルが残ります。main.kl にエラー位置がある場合はその位置に移動します。
3. `:pluginsample NumberLines` でサンプルを開きます。`ggVj` で先頭2行を選び、`:NumberLines` と入力します。自動で表示される範囲指定はそのままにして Enter を押します。「1. Mercury」「2. Venus」「Earth」となります。`u` で2行分を取り消し、Ctrl-R で再適用し、もう一度 `u` で戻します。
4. `:pluginsource NumberLines` でソースに戻ります。`:%s/[.] /) /g`、`:w`、`:pluginbuild NumberLines` の順に実行します。手順3を繰り返すと1行目が「1) Mercury」に変わります。
5. 次回は `:pluginuse NumberLines` で読み込めます。標準編集ではコロンの代わりに Ctrl-P を押します。Ctrl-A で全選択、Ctrl-Z で取り消せます。

## 公開 API

生成されるファイルは [plugin_sdk.kl](../src/plugin_sdk.kl) と [plugin_api.kl](../src/plugin_api.kl) です。

| 関数 | 動作 |
|---|---|
| `serve(handler)` | リクエストを読み取り、関数の戻り値を返信します。例外はエラーとして返します。 |
| `selectedRows(doc)` | 選択の先頭と末尾の行番号を0始まりで返します。選択がなければ両方とも現在行です。 |
| `mapLines(doc, (n, line) => text)` | 各行全体を書き換えます。n は選択範囲内で1から始まります。 |
| `mapSelection(doc, (text) => changed)` | 各行の選択部分を変換します。矩形の端が結合文字や絵文字の途中にかかると、その文字全体が関数に渡ります。 |
| `insertAtCursor(doc, text)` | カーソル位置に改行を含めた文字列を挿入し、末尾へ移動します。 |

`doc.lines` は改行を除いた編集中の全文です。`row`、`col`、`anchorRow`、`anchorCol` は0始まりで、列は Unicode コードポイント数です。`event`、`command`、`arguments`、`path`、`mode` も取得できます。`PluginReply` に `lines`、`row`、`col`、`message`、`options` のうち必要なフィールドを指定します。中止するときは `error` を返します。本文には1行以上が必要で、各行には LF と NUL を含められません。

`plugin_api` と `plugin_sdk` をインポートし、次の例を1つずつ試せます。

- メッセージを表示するには `serve((doc) => PluginReply { message = "Hello World" })` を使います。
- 日時を挿入するには `import std.time.{nowIso}` を加え、`serve((doc) => insertAtCursor(doc, nowIso()))` を使います。
- 大文字にするには `import std.unicode.{upperCase}` を加え、`serve((doc) => mapSelection(doc, (s) => upperCase(s)))` を使います。

同梱の transform、hygiene、Markdown、JSON でもキー割り当て、保存フック、形式別コマンドを試せます。[通信仕様と使用例](README.md) を参照してください。

## 導入と管理

`:inspect /絶対パス/Name.kplugin` で、プログラムを起動せずに実行ファイル、コマンド、イベント、対応形式、配布元を確認します。`source`、`author`、`description`、`release` は自己申告です。配布元を別途確認し、信頼できる場合だけ Esc の後に `:install Name` を実行してください。指定した場所を登録するため、移動しないフォルダを選びます。

Plugins → Manage installed plugins または `:manage` を開き、対象の行で Enter を押すと詳細を確認できます。d で無効化、e で有効化、r で再読み込み、x で登録を削除します。ファイルは削除しません。`:pluginset Name key=value` でマニフェストの `settings` にある初期値を上書きできます。設定と有効状態を `~/.keditor/plugins.json` に保存します。秘密情報は書き込まないでください。`--clean` では読み込みません。`:plugins` には設定ファイルと `--plugin-dir` から読み込んだものも表示されます。

## 画面と操作の拡張

[desk のサンプル](desk.kl) は `:Hello`、`:Stamp`、`:SelectLine`、`:FindTodo`、`:DeskHelp`、`:ToolVersion` を実装しています。最後の例では desk を単独で登録し、`:pluginset desk compiler=/公式配布版への絶対パス/klassic` を設定します。その実行ファイルに `--version` だけを渡し、本文は渡しません。desk の二重登録は避けてください。

- `setting(doc, key, fallback)` で文字列の設定を読みます。`selectRange(first, from, last, to, mode)` は両端を含む選択範囲を返します。mode は VISUAL、V-LINE、V-BLOCK のいずれかで、省略すると VISUAL です。
- 返信の `diagnostics` に `PluginDiagnostic { row; col; message }` のリストを渡すと、Enter で該当位置に移動できます。`items` は文字列の一覧、`message` はステータス行、`dialog` は GUI の通知画面です。端末では通知もステータス行に表示します。
- `"hookSuffixes":[".kl",".txt"]` で、イベントを受け取るパスの末尾を指定できます。大文字と小文字は区別します。省略時はすべてのファイルが対象です。手動で実行するコマンドには影響しません。
- 補完語は [desk の定義](desk.kplugin)、構文強調とファイル名の指定は[形式別ガイド](FORMATS.md)を参照してください。`commands` にコマンドを宣言し、`keys` でキーを割り当てます。イベントは `hooks` で open、pre-write、post-write を選べます。たとえば `"keys":{"NORMAL f10":"Stamp"}` は F10、`"toolbar":["Stamp"]` は GUI のボタンに割り当てます。Commands メニューとツールバーは起動時に作られます。起動後に追加したコマンドは Plugins → Run plugin command…、コマンドパレット、コマンド行からすぐに実行できます。

## 配布と更新

main.kl、SDK、API 定義、.kplugin、sample.txt、ライセンスを配布します。ローカルや GitHub の配布物を使う前に、配布元、版、コマンド、フック、ソースを確認してください。実行ファイルは利用者権限で起動し、環境変数とバッファ全体を受け取ります。タイムアウトしても外部への書き込みは取り消せません。

ソースから導入するには `:pluginnew Name` で用意したフォルダに、ソースのタブを閉じてから確認済みのファイルをコピーし、`:pluginbuild Name` を実行します。更新も同じ方法です。ビルド済みの場合は専用フォルダに展開し、`:plugin /絶対パス/Name.kplugin` で読み込みます。更新後は `:reload Name`、そのセッションでの無効化は `:unload Name` を使います。動作を確認するまでは直前の版を別に保存しておきます。
