# ファイル形式別プラグイン

`--config examples/ke.conf` で起動すると、53個の形式別プラグインと2個の汎用プラグインが有効になります。すべて読み込むには、先にリポジトリのルートで `python tools/build.py` を実行してください。[プラグインの作り方](README.md) も参照してください。

ひとつだけ試す場合は次のようにします。Windows では出力先を `plugins/json/run.exe` にします。

```sh
klassic build plugins/json/main.kl -o plugins/json/run
klassic run -- --plugin-dir plugins/json plugins/json/example.json
```

## 基本操作

- `:ft` または `:Filetype` でファイル名から判定した形式と、使用可能なコマンドが表示されます。バッファやペインを移動すると対象が切り替わります。
- `:Outline` は行ごとに見出しやキーを探します。`j` と `k` で選び、Enter で移動、`q` で一覧を閉じます。正規表現による抽出のため、1行に複数の項目がある場合は先に整形すると探しやすくなります。
- `:Comment` は現在行または選択行のコメントを切り替えます。コメントがない JSON などでは使えません。`:set nosyntax` で色分けを停止できます。
- サンプル設定の F2 は `:Check`、F3 は `:Format`、F4 は `:Outline` です。形式がその操作に対応しているときだけ使えます。
- 検査はテキストを変更しません。整形・変換は原則としてバッファ全体が対象です。選択中や範囲指定時は行単位になります。`:2,5JsonFormat` のように正式なコマンド名を使えば、別の形式のファイルでも実行できます。
- 変更は `u` でまとめて取り消せます。変換してもファイル名は変わりません。元のファイルを残すときは `:saveas 新しいファイル名` を使ってください。

## 検査・整形・変換

各フォルダの `example.*` を開いて試せます。下表の16形式ではすべて `:Check` が使えます。検査の対象は各形式の構文や構造です。外部ツールの実行や設定ファイルの読み込み、サーバーへの接続は行いません。

| 形式 | 検査以外のコマンド | 動作と制限 |
| --- | --- | --- |
| [JSON](json/) | `:Format` `:Minify` `:ToYaml` | 整形と圧縮ではキーの順序、重複、数値の表記、エスケープを保持します。形式変換では解析後の値を使います。 |
| [JSONC](jsonc/) | `:ToJson` | コメントと末尾カンマを取り除きます。`tsconfig.json` や `jsconfig.json` も対象です。 |
| [JSON Lines](jsonl/) | `:Format` `:ToJson` | 1行1レコードに整えます。JSON に変換すると配列になります。`.ndjson` でも使えます。 |
| [YAML](yaml/) | `:Format` `:ToJson` | 複数文書は JSON 配列に変換します。コメント、アンカー、タグ、ブロックスカラーなどを失う可能性がある場合は整形を止めます。 |
| [TOML](toml/) | `:Format` `:ToJson` | 代入の空白を調整し、整形後に解析し直して値が変わらないことを確認します。 |
| [HTML](html/) | `:Format` `:CloseTag` | 開始・終了タグの対応や一部の省略タグを調べます。HTML5 の完全な検証は行いません。`:CloseTag` は現在行の末尾に閉じタグを追加します。 |
| [XML](xml/)・[SVG](svg/) | `:Format` `:CloseTag` | XML の構文と SVG のルート要素を確認します。混在テキストを保ちながらタグ間を字下げします。`xml:space` を含む文書は整形しません。 |
| [.conf](conf/) | `:Format` | `.cfg`、`.gitconfig` なども対象です。セクションやブロック、キーと値の組を簡易検査し、代入の空白を調整します。 |
| [nginx.conf](nginx/) | `:Format` | ブロックとディレクティブの終端を確認し、字下げを整えます。設定値やモジュールの有効性は検査しません。 |
| [.env](env/) | `:Format` `:Example` | `.env.local` や `*.env` も対象です。1行1変数で、名前、重複、引用符の閉じ忘れを検査します。変数展開はしません。 |
| [INI](ini/)・[Properties](properties/) | `:Format` | セクションとキーの重複、継続行などを調べます。各ソフト固有の方言には制限があります。 |
| [CSV](csv/)・[TSV](tsv/) | `:Format` `:ToJson` `:ToTsv` または `:ToCsv` | 引用符、フィールド内改行、列数を検査します。JSON では先頭行をキーにして各値を文字列にします。 |
| [Markdown](markdown/) | `:Task` | コードフェンスの閉じ忘れを調べます。`:Task` は現在行または選択行にチェックボックスを付け、チェックの有無を切り替えます。 |

**.env のテンプレートを作るとき** は、範囲を指定せずに `:Example` を実行してから `:saveas .env.example` を実行します。現在のバッファから値とコメントが消えるので、元のファイルに上書きしないでください。変数名は残ります。公開前に内容を確認してください。単語補完は .env の本文を検索しませんが、実行したプラグインには他の形式と同様にバッファ全体が渡ります。

## マニフェストだけで使える37形式

`klassic run -- --plugin-dir plugins/python hello.py` のように、個別に読み込めます。形式に応じて見出しの一覧、構文強調、単語補完、コメント切り替えを提供します。構文検査や自動整形は含みません。

| 分野 | フォルダ |
| --- | --- |
| Web、データベース | [css](css/)、[javascript](javascript/)、[typescript](typescript/)、[vue](vue/)（Svelte、Astro を含む）、[sql](sql/)、[graphql](graphql/)、[php](php/) |
| ビルド、運用 | [shell](shell/)、[powershell](powershell/)、[dockerfile](dockerfile/)、[makefile](makefile/)、[cmake](cmake/)、[gitignore](gitignore/)、[hcl](hcl/)、[proto](proto/) |
| プログラミング言語 | [c](c/)、[cpp](cpp/)、[csharp](csharp/)、[dart](dart/)、[elixir](elixir/)、[go](go/)、[haskell](haskell/)、[java](java/)、[kotlin](kotlin/)、[lua](lua/)、[perl](perl/)、[python](python/)、[r](r/)、[ruby](ruby/)、[rust](rust/)、[scala](scala/)、[swift](swift/)、[zig](zig/) |
| ドキュメント、ログ | [diff](diff/)、[log](log/)、[rst](rst/)、[text](text/) |
