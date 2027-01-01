# keditor で Klassic プラグインを書く

[English](WORKSHOP.md) | **日本語**

keditor の開発版と [Klassic 公式配布版](https://github.com/klassic/klassic/releases) を使います。`klassic --version` で版を確認してください。検証には 0.17.0 を使いました。PATH にない場合は環境変数 `KLASSIC` に絶対パスを指定します。

## 選んだ行に連番を付ける

`ke` を起動します。`gke` のタイトルに Standard と表示されている場合は F12 で Vim に切り替えます。以下のコマンドは先頭のコロンから入力して Enter で実行します。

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
| `mapSelection(doc, (text) => changed)` | 各行の選択部分を変換します。矩形選択にも対応します。 |
| `insertAtCursor(doc, text)` | カーソル位置に改行を含めた文字列を挿入し、末尾へ移動します。 |

`doc.lines` は改行を除いた編集中の全文です。`row`、`col`、`anchorRow`、`anchorCol` は0始まりで、列は Unicode コードポイント数です。`event`、`command`、`arguments`、`path`、`mode` も取得できます。`PluginReply` に `lines`、`row`、`col`、`message`、`options` のうち必要なフィールドを指定します。中止するときは `error` を返します。本文には1行以上が必要で、各行には LF と NUL を含められません。

`plugin_api` と `plugin_sdk` をインポートし、次の例を1つずつ試せます。

- メッセージを表示するには `serve((doc) => PluginReply { message = "Hello World" })` を使います。
- 日時を挿入するには `import std.time.{nowIso}` を加え、`serve((doc) => insertAtCursor(doc, nowIso()))` を使います。
- 大文字にするには `import std.unicode.{upperCase}` を加え、`serve((doc) => mapSelection(doc, (s) => upperCase(s)))` を使います。

同梱の transform、hygiene、Markdown、JSON でもキー割り当て、保存フック、形式別コマンドを試せます。[通信仕様と使用例](README.md) を参照してください。

## 配布と更新

main.kl、SDK、API 定義、.kplugin、sample.txt、ライセンスを配布します。ローカルや GitHub の配布物を使う前に、配布元、版、コマンド、フック、ソースを確認してください。実行ファイルは利用者権限で起動し、環境変数とバッファ全体を受け取ります。タイムアウトしても外部への書き込みは取り消せません。

ソースから導入するには `:pluginnew Name` で用意したフォルダに、ソースのタブを閉じてから確認済みのファイルをコピーし、`:pluginbuild Name` を実行します。更新も同じ方法です。ビルド済みの場合は専用フォルダに展開し、`:plugin /絶対パス/Name.kplugin` で読み込みます。更新後は `:reload Name`、そのセッションでの無効化は `:unload Name` を使います。動作を確認するまでは直前の版を別に保存しておきます。
