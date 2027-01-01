# keditor のプラグイン

[最初のプラグインと SDK](WORKSHOP-ja.md) | [Plugin tutorial and SDK reference](WORKSHOP.md)

keditor はコマンドやイベントごとにプラグインの実行ファイルを起動します。Klassic で書く場合、[型定義](../src/plugin_api.kl) をインポートすると、リクエストと返信をレコードのまま扱えます。別の言語でも、同じ JSON を標準入出力で受け渡せば利用できます。

**信頼できるプラグインだけを読み込んでください。** 実行ファイルにはエディタと同じ利用者権限があり、環境変数やファイルにもアクセスできます。呼び出しのたびに編集中のバッファ全体が渡ります。作業ディレクトリからの自動読み込みは行いません。

## サンプルを試す

[形式別プラグインの一覧と使い方](FORMATS.md) を用意しました。`klassic build.kl` で本体と全プラグインをビルドしたら、リポジトリのルートから `klassic run -- --config examples/ke.conf sample.txt` で起動できます。

基本の2本だけ試す場合は次のように実行します。Windows では出力ファイル名に `.exe` を付けます。

```sh
klassic build plugins/transform.kl -o plugins/transform
klassic build plugins/hygiene.kl -o plugins/hygiene
klassic run -- --plugin plugins/transform.kplugin --plugin plugins/hygiene.kplugin sample.txt
```

`iHello world` と入力して Esc を押し、`0v4l` で先頭の 5 文字を選択して F6 を押すと、`HELLO world` になります。`u` で取り消せます。

| プラグイン | コマンド | 操作 |
| --- | --- | --- |
| [transform](transform.kl) | `:Upper` または F6、`:Lower` | 現在行または選択範囲を Unicode の大文字・小文字に変換します。文字、行、矩形の各選択に対応します。 |
| transform | `:Prefix //`、`:Unprefix //` | 現在行または選択した行の先頭に指定文字列を追加、削除します。 |
| [hygiene](hygiene.kl) | `:Trim` または F7 | バッファ全体の行末の半角スペースとタブを削除します。**拡張子が `.kl` の場合は保存前にも自動で実行します。** |
| hygiene | `:Stats` | 行数、空白区切りの語数、改行を除いた Unicode コードポイント数を表示します。 |

## 読み込みと更新

| 操作 | 起動時 | 実行中 |
| --- | --- | --- |
| 1 件を読み込む | `--plugin plugins/transform.kplugin` | `:plugin plugins/transform.kplugin` |
| ディレクトリから読み込む | `--plugin-dir plugins` | `:plugindir plugins` |
| 一覧を見る | | `:plugins` |
| 定義を再読み込みする | | `:reload transform` または `:reload` で全件 |
| 解除する | | `:unload transform` |

ディレクトリ直下の `*.kplugin` と、1階層下の `名前/名前.kplugin` を名前順に読み込みます。たとえば `plugins/json/json.kplugin` が対象になります。イベントは登録順に処理します。名前、コマンド、同じモードのキー、同じファイル名パターンが重複すると登録は失敗します。ディレクトリの読み込みや再読み込みに失敗した場合、元の登録内容を保持します。実行ファイルだけを再ビルドしたときは、次の呼び出しから反映されます。

### ファイル形式を追加する

[Python 用の定義](python/python.kplugin) のように、`filetype` を定義すればマニフェストだけでプラグインを作れます。このときは `program` に空文字、`commands` と `hooks` に空配列、`keys` に空オブジェクトを指定します。

| フィールド | 用途 |
| --- | --- |
| `patterns` | ディレクトリを除いたファイル名と照合します。英字は小文字で指定し、ワイルドカード `*` は各パターンに1個まで使えます。完全一致の次に、固定部分の長いパターンを優先します。 |
| `syntax` | [構文強調の種類](../src/filetype.kl) を選びます。たとえば `hash` は `#`、`slash` は `//` を行コメントとして扱います。 |
| `words` | 補完で提案する単語を半角スペース区切りで指定します。 |
| `comment`、任意の `closing` | `:Comment` で使う行頭と末尾の記号です。コメントがない形式では `comment` を空文字にします。 |
| `outline` | 省略可能な正規表現です。`:Outline` は各行で最初に一致した部分だけを一覧にします。 |
| `sensitive` | `true` のとき、このバッファの本文を単語補完に使いません。 |
| `actions` | [JSON の例](json/json.kplugin) のように、形式ごとの短いコマンド名から `commands` に登録した名前へ対応付けます。省略できます。 |

## 小さなプラグインを書く

たとえば、現在行を複製する `:Duplicate` は、次の 2 ファイルで追加できます。リポジトリ内に新しいディレクトリ `local` を用意し、`local/duplicate.kl` に次のコードを書きます。

```klassic
import plugin_api
import std.array
import std.json.{decode, encode}

val req: PluginRequest = decode(stdin())
req.lines.insertAt(req.row + 1, req.lines[req.row])
println(encode(PluginReply { lines = req.lines; row = req.row + 1; message = "Duplicated" }))
```

次の JSON を `local/duplicate.kplugin` に保存してください。

```json
{
  "version": 1,
  "name": "duplicate",
  "program": "duplicate",
  "commands": ["Duplicate"],
  "keys": {"NORMAL f8": "Duplicate"},
  "hooks": [],
  "timeoutMs": 3000
}
```

`klassic build local/duplicate.kl -o local/duplicate` でビルドし、`:plugin local/duplicate.kplugin` を実行すると F8 が使えます。

- `version` は `1` です。`program` はマニフェストと同じディレクトリに置いた実行ファイルの名前です。パス区切り文字は使えません。指定したファイルが見つからない場合は末尾に `.exe` を付けて探します。
- `name` は英字、`commands` の各要素は大文字の英字から始めます。続けて英数字、`-`、`_` が使え、合計 64 文字までです。
- `keys` は「モード名、半角スペース、キー名」の文字列を、同じファイルで宣言したコマンド名に対応させます。モード名は `NORMAL`、`INSERT`、`REPLACE`、`VISUAL`、`V-LINE`、`V-BLOCK` です。キー名は Klassic の `std.terminal` に従い、`f8` や `ctrl-k` などを使います。
- コマンドやキー、イベントが不要なときは `[]` または `{}` と書きます。`filetype` を省略した場合は、コマンドかイベントを 1 件以上登録してください。
- 省略可能な `timeoutMs` は 10 ～ 60000 ミリ秒で、既定は 3000 です。応答や終了を待つ時間を超えた場合、呼び出したプロセスを終了させます。プラグインが起動した子孫プロセスは管理しません。

## JSON の受け渡し

毎回、標準入力から EOF までを UTF-8 の JSON オブジェクト 1 件として読み、標準出力に返信を 1 件書いて正常終了します。シェルは介しません。標準エラーも返信に含まれるため、ログは混ぜないでください。

次は `:Prefix //` を呼び出したときの例です。

```json
{
  "version": 1,
  "event": "command",
  "command": "Prefix",
  "arguments": "//",
  "path": "hello.kl",
  "lines": ["println(123)", "println(456)"],
  "row": 0,
  "col": 3,
  "mode": "NORMAL",
  "anchorRow": 0,
  "anchorCol": 0
}
```

`row` と `col` は 0 始まりの行番号と Unicode コードポイント位置です。タブ幅や端末の表示セル数には左右されません。`VISUAL`、`V-LINE`、`V-BLOCK` では選択の始点が `anchorRow` と `anchorCol`、終点がカーソルです。前後が逆の場合もあります。ファイル名未設定時の `path` は空文字です。

イベントに登録すると `event` に `open`、`pre-write`、`post-write` のいずれかが入り、`command` と `arguments` は空文字になります。保存を中止させるには `pre-write` で `{"error":"保存できない理由"}` を返します。保存完了後の `post-write` では書き込みを取り消せません。

`"hookSuffixes":[".kl",".txt"]` を指定すると、パスの末尾が一致する場合だけイベントが届きます。大文字と小文字は区別します。空の配列と空文字は指定できません。省略するとすべてのパスが対象です。手動で実行するコマンドには影響しません。たとえば [hygiene](hygiene.kplugin) は保存時に .kl だけを受け取ります。

```json
{
  "lines": ["//println(123)", "println(456)"],
  "row": 0,
  "col": 5,
  "message": "1 line prefixed"
}
```

返信の各フィールドは省略可能で、`{}` は変更なしを表します。

| フィールド | 動作 |
| --- | --- |
| `lines` | バッファ全体の置換です。1 要素以上の文字列配列を渡します。空文書は `[""]` です。各行に LF と NUL は使用できません。 |
| `row`、`col` | カーソルを移動します。文書外の値は範囲内に収めます。 |
| `message` | ステータスメッセージを表示します。 |
| `options` | `["number","tabstop=2"]` のような `:set` 引数の配列です。 |
| `error` | 呼び出しを失敗させ、同じ返信にある編集を破棄します。 |

JSON の解析失敗、型の不一致、異常終了、タイムアウトもエラーになります。実行ファイルは毎回終了するため、複数回の呼び出しで共有したい状態はプラグイン側で保存します。

## テスト

サンプルの実行ファイルをビルドしてから、次のコマンドで登録とプロセス間通信を検証できます。`build` がなければ作成してください。

```sh
klassic test src/plugins_test.kl
klassic build tests/plugin_test.kl -o build/plugin_test
./build/plugin_test --run
```
