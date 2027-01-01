# keditor

<img src="assets/pico/pico.png" align="right" width="104" height="104" alt="Klassic のマスコット、Pico">

| [English](README.md) | **日本語** |
| :---: | :---: |

**keditor** は Vim キーバインドで使える Klassic 製のテキストエディタです。端末版は `ke`、GUI 版は `gke` で起動します。編集、補完、画面分割、ファイル管理、プラグインを両方で共有しています。一括ビルドと配布アーカイブの作成も Klassic で実装しています。

> **端末版 `ke` も GUI 版 `gke` も、初期設定では Vim の通常モードで起動します。** `i` で入力を始め、Esc で通常モードに戻ります。
>
> すぐに文字を入力したい場合は、`gke` v0.3.0 以降で **F12** を押すか、**View → Switch Standard / Vim** を選んで標準編集に切り替えます。タイトルバーに現在のモードが表示されます。もう一度 F12 を押すと Vim に戻れます。

![Windows Terminal で日本語を含む Klassic のコードを行選択している画面](docs/visual.png)

## インストール

**Linux x64 / ARM64・macOS Apple Silicon**

```sh
curl -fsSL https://github.com/klassic/keditor/releases/latest/download/install.sh | sh
```

macOS で `gke` が起動時に `object cannot be nil (key: NSFont)` と表示して終了する場合は、上のコマンドで keditor を更新してください。v0.2.0 の配布版はフォントを取得する処理を内蔵しているため、Klassic だけを更新しても直りません。`gke --version` で v0.2.1 以降になっていることを確認できます。

**Windows x64 の PowerShell**

```powershell
irm https://github.com/klassic/keditor/releases/latest/download/install.ps1 | iex
```

[シェルスクリプト](install.sh) と [PowerShell スクリプト](install.ps1) はリリースの SHA-256 を照合し、ログイン中のユーザーに `ke` と `gke`、53本の形式別プラグインと3本の汎用プラグインをインストールします。コンパイラや管理者権限は不要です。Linux で GUI を使う場合は GTK 3 とディスプレイが必要です。

- Linux と macOS では `~/.local/share/keditor` に本体を置き、`~/.local/bin` に起動スクリプトを作ります。必要に応じて bash・zsh・sh の設定に PATH を追記します。現在の端末では `~/.local/bin/ke` でも起動できます。
- Windows では `%LOCALAPPDATA%\Programs\keditor` 以下に展開し、ユーザーの PATH と `KEDITOR_HOME` を設定します。
- インストール前に `KEDITOR_PREFIX` で配置先の親ディレクトリを指定できます。`KEDITOR_NO_PATH=1` はシェル設定やユーザー環境変数の永続的な変更を止めます。

インストール後は `ke notes.txt` または `gke notes.txt` で起動します。同梱プラグインが有効になり、`.kl` の保存時には hygiene が行末の空白を取り除きます。`--clean` で既定の読み込みを止められます。`KE_CONFIG`、`--config`、`--plugin`、`--plugin-dir` を指定した場合は自分で指定した設定が優先されます。

## GUI 版

![gke で Klassic のコードを開き、入力した pri に対する候補を表示](docs/gke.png)

`gke` は前回選んだモードを記憶します。`hjkl` が文字として入力され、タイトルバーに **Standard** と表示されている場合は、**F12** で Vim に戻れます。`--clean` では設定を読み書きせず、Vim で起動します。設定ファイルや起動時コマンドを指定した場合も Vim で起動します。

標準編集では Ctrl-A で全選択、Ctrl-C でコピー、Esc で選択解除、End で行末に移動し、Ctrl-V で貼り付けます。Ctrl-Z で取り消し、Ctrl-S で保存、File → Reload from disk で再読み込みできます。Ctrl-P からコマンドを入力できます。

標準編集では、ドラッグするか、Shift を押しながら矢印キーを押すと範囲を選べます。逆方向に戻すと選択範囲が縮みます。Shift を離して ← を押すと選択の先頭に、→ を押すと末尾に移ります。行末で Shift＋→ を押すと改行だけを選べます。`ke` と `gke` の挿入モードでは、結合文字を含む「が」や「👩‍💻」も、左右の移動と Backspace・Delete でひとまとまりとして扱います。

Vim モードの `h`、`l`、`x`、`r` と範囲選択でも、濁点や絵文字の一部だけが残らないように扱います。たとえば `Aが👩‍💻B` で `0l2x` と押すと `AB` が残り、`u` で元に戻ります。矩形選択の端が文字の途中にかかる行では、その文字全体が対象になります。GUI では「か」と結合濁点を可能な限り「が」の字形で描きます。保存する文字列と文字コードは変わりません。列番号は従来どおり Unicode コードポイント単位です。

半角カナの「ﾊﾟ」や「ｶﾞ」は、濁点・半濁点を含めて2セル分の幅で表示します。`gke` では「ﾊ」と「ﾟ」のどちらをクリックしても同じ文字にカーソルが移ります。Vim モードで `x` を押すと「ﾊﾟ」をまとめて削除できます。

標準編集では Ctrl-X で選択範囲を切り取ります。何も選んでいないときは Ctrl-C や Ctrl-X を押しても、本文とクリップボードは変わりません。画面の下には、選択の有無に応じて使えるキーが表示されます。詳しい操作は F1 で確認できます。Edit メニューには両モードで使えるキーを表示します。

ウィンドウを狭くすると、ツールバーのボタンが一部隠れます。本文を拡大すると、画面下のキー操作の案内も表示幅に合わせて短くなります。F1 で操作一覧を開けます。

Ctrl-Shift-P で今使えるコマンドを名前から探せます。たとえば `reload from disk` と入力し、Enter を押すとファイルを読み直せます。未保存の変更があるときは、破棄してよいか確認が出ます。候補に出ない場合は、ファイルを一度保存しているか確認してください。

View → Settings で文字サイズ（9〜28 pt）、行間の追加分（0〜12 px）、配色を選べます。初期設定では **Use system UI font for wide characters** がオンで、全角文字に OS の UI フォントを使います。オフにすると全文が等幅フォントになります。Ctrl を押しながらホイールを回すと拡大・縮小でき、Ctrl-0 で 14 pt に戻ります。設定と終了時のウィンドウサイズは `~/.keditor/desktop.json` に保存されます。`--clean` では画面設定を読み書きしません。

Vim モードで全角文字にカーソルを合わせると、通常モードでは文字全体を枠で囲み、置換モードでは文字の幅いっぱいに下線を引きます。挿入位置は細い縦線で示します。

Ctrl-Shift-P でコマンドパレットを開き、名前の一部を入力して候補を絞れます。標準編集で Klassic の補完を使うには Ctrl-Space を押します。Vim モードでは Ctrl-X、Ctrl-O の順です。

### 長文と複数行の編集

View → Settings では折り返し、空白記号、インデントガイド、自動インデント、括弧の自動入力も設定できます。端末では `:set wrap list guides autoindent pairs matchpairs` で有効にします。無効にするときは `:set nowrap` のように先頭に no を付けます。折り返しは保存内容を変えません。64 KiB を超える行は、描画の負荷を抑えるため構文強調と折り返しを省きます。

| 操作 | コマンド例 |
| --- | --- |
| 2〜5行目の先頭に同時入力 | `:2,5cursors 1` の後に入力し、Esc で終了します。改行を含む入力には対応していません |
| 行の複製と移動 | `:2,5duplicate`、`:2,5moveup`、`:2,5movedown` |
| 行を折りたたむ、開く | `:2,5fold`、`:unfold`。本文を変更すると解除されます |

### 置換の確認

標準編集では Ctrl-H、または Edit → Find and replace を選びます。検索語と置換後の文字列を入力し、変更しない箇所のチェックを外します。F3 と Shift-F3 で前後に移動できます。Cancel で原文に戻り、Apply checked で確定すると一度の Undo で戻せます。

候補は100件ずつ表示します。ページを移動してもチェックは残ります。Check all と Uncheck all は全ページが対象です。数件だけ置換するには、Uncheck all で一度すべて外し、必要な行にチェックを付けて Apply checked を押します。Go to match を押すと本文を変更せず、選んだ候補にカーソルを移して画面を閉じます。

Vim モードと端末では `:preview [iw] Tokyo => 東京` を使います。角括弧内は省略できます。`i` は大小文字を区別しない検索、`w` は単語単位、`r` は正規表現で、置換には `\1` などを使えます。範囲を選択してから実行すると選択内だけが対象になります。j/k で移動し、スペースで採否を切り替え、Enter で確定、Esc で中止します。

本文が2,000行以上または64 KiB 以上のときは、検索画面と配布版の対話操作で、候補を探している間も検索語の変更や中止ができます。`:preview` の準備中は Esc で中止、Tab で本文に戻ります。再表示は `:preview`、中止は `:previewstop` です。本文を編集したら検索し直してください。候補が2万件を超えた場合は、対象範囲を選択するか検索語を絞ってください。

たとえば「東京、大阪、広島」を2行に分けるには、`:preview [r] 、 => \n` を実行します。`j` とスペースで2件目のチェックを外して Enter を押すと、1行目が「東京」、2行目が「大阪、広島」になります。`u` で元の1行に戻せます。

### フォルダと検索結果

File → Choose folder または `:Ex フォルダ名` でフォルダを選び、Esc で本文に戻ります。`:find mkl` はファイル名を含む相対パスに m、k、l がこの順で現れるファイルを探します。`:grep 駅` は保存済みのファイルから「駅」を含む行を探します。`:grep [.kl] 駅` なら拡張子を絞れます。隠し項目とリンクはたどりません。最大5,000行まで表示します。端末で検索が終わらないときは Enter で続行し、Esc で中止します。

検索中に Tab を押すと、検索を続けながら本文を編集できます。`:grep! 駅` や `:find! mkl` で始めることもできます。GUI でも端末でもキー入力を待つ間に検索が進みます。`:results` で進捗や結果を確認し、File → Stop search または `:grepstop` で中止します。読み込みは最大64 KiBずつ行い、途中でサイズや更新時刻が変わったファイルは除外します。

結果で Enter を押すと該当箇所に移動します。`:results` で一覧、`:back` で検索前の位置に戻ります。`:goto 12:4` は12行目の4文字目です。タブはドラッグまたは `:tabmove 2` で並べ替え、`:pin` で固定と解除を切り替えます。`:reopen` は閉じたファイルをディスクから開き直します。

View → File tree で左のツリーを開閉します。フォルダ名をクリックすると展開・折りたたみ、上部の見出しをクリックすると更新できます。ツリーの右端とペインの境界はドラッグできます。端末の `:Ex` ではフォルダの行でスペースを押します。

`:newfile パス` は空ファイルを作成します。`:movefile パス` は今のファイルを移動または改名し、移動先に既存ファイルがあれば中止します。`:trash!` は保存済みファイルを末尾に `.deleted-時刻` が付く名前に変更して閉じます。すぐに `:reopen` で退避先を開けます。

`:recent` で最近のファイルとフォルダを選べます。**File → Restore last session** または `:resume` で前回のファイルをディスクから開き、タブの固定とカーソル位置を復元します。2画面のまま File → Quit または `:qa` で終了すると、分割方向、境界の位置、各画面のスクロール位置、操作していた側も元に戻ります。両方に保存済みのファイルを表示している場合に使えます。同じ文書の別の箇所を表示していても構いません。すでに分割している場合は現在の配置を保ちます。

終了時にパスと表示位置を `~/.keditor/session.json` に記録します。`--clean` ではこの履歴を読み書きしません。未保存の本文には `:recover` を使います。

### Klassic の開発

公式配布版の `klassic` を PATH に追加するか、環境変数 `KLASSIC` に絶対パスを設定します。編集中の .kl ファイルと、同じフォルダで開いている他の .kl ファイルをローカルの言語サーバーに渡します。挿入中の Ctrl-X、Ctrl-O で補完、`:definition` で定義へ移動、`:references` で参照一覧、`:Outline` でシンボル一覧を表示します。`:Check` の診断を選び Enter で移動し、修正後は `:Format` で整形してから保存できます。言語サーバーが使えないときも Ctrl-N で単語を補完できます。

#### 書いたコードを実行して、エラーを直す

`ke` または `gke` で `hello.kl` を開きます。`i` を押して `println("こんにちは")` と入力し、Esc を押して `:w` で保存します。**F10** を押すと「こんにちは」と終了コードが表示されます。`q` で編集に戻り、今度は `println(missing)` に書き換えて保存し、もう一度 F10 を押してみてください。エラーの行で Enter を押すと、カーソルが `missing` に移ります。修正して保存したら、F10 で結果を確かめられます。

| 操作 | コマンド | キー |
| --- | --- | --- |
| 保存したファイルをビルドして実行 | `:Run` | F10 |
| このファイルの `@test` を実行 | `:Test` | F11 |
| このファイルがあるフォルダのテストを実行 | `:Test .` | |
| 標準ライブラリを検索 | `:Kdoc println`。引数を省くとカーソル下の語を検索 | Vim のノーマルモードで K |
| 出力を閉じて編集を続ける | 出力画面で `q` または Esc | |
| 直前の出力をもう一度開く | `:Output` | |
| 実行を停止 | `:Stop` | Ctrl-G |

`gke` では **Klassic** メニューからも操作できます。出力画面で j/k を使い、同じフォルダのファイルを指すコンパイルエラーやテストの失敗箇所を選びます。Enter で該当箇所へ移動し、`:back` で元の位置に戻れます。

**実行とテストには自分の権限が使われます。** 信頼できるコードだけを実行してください。同じフォルダで開いている `.kl` は先に保存します。`:wa` は変更した全バッファを保存します。作業フォルダは実行対象のファイルがある場所です。標準入力は閉じ、標準出力と標準エラーを合わせてプロセスごとに最大 64 KiB 表示します。配布版では実行中も編集できます。起動時のコマンド、マクロ、ヘッドレス実行、`klassic build` で作る簡易端末版では、完了まで最長 2 分待ちます。

### 大きなファイルを開く間も編集する

512 KiB 以上のファイルを1つ開くと、読み込み中は **Opening…** と表示します。待っていれば新しい文書に切り替わります。元の原稿で入力や移動を続けると、そちらにフォーカスを残し、読み終えた文書を別のタブに追加します。起動直後に入力すると、入力した内容は無題の原稿に残ります。Ctrl-G または File → Cancel open で中止できます。読み込み中にファイルの変更を検出した場合は、内容を確認して開き直してください。

配布版と `klassic build.kl` で作った版では、起動時のファイル指定、Open、ドラッグ＆ドロップ、ファイルツリー、最近のファイル、検索結果、`:e` から利用できます。複数ファイルの一括指定、再読み込み、開くときにプラグインが動く場合、起動時のコマンドやマクロは順番を保つため、読み込みが終わってから次の操作に進みます。

### 保存と復旧

どちらのエディタでも、Ctrl-S を押した時点の本文を保存します。ファイル名があり、本文が約 512 KiB 以上なら、変換中も入力を続けられます。後から入力した分は未保存のまま残ります。**Saving…** の表示中に Ctrl-G を押すか、File → Cancel save を選ぶと、元ファイルを書き換えずに中止できます。ファイルを閉じたり、次の大きな文書を保存したりするには、保存の完了を待つか中止してください。

端末で入力待ちの間も処理を進めるには、配布版か `klassic build.kl` で作った版を使ってください。`klassic build` だけで作った端末版は同期保存になり、検索はキー入力ごとに進みます。最後にディスク上の変更を確認してファイルを置き換える間は、入力を待たせることがあります。別名保存、すべて保存、`:w` などの Ex コマンド、スクリプト、保存時にプラグインが動くファイルでは、処理が終わってから次の操作を受け付けます。

File → Save all はタブ順に保存します。途中でキャンセルしても、それまでの保存は有効です。終了時は未保存の文書ごとに Save、Discard、Cancel を選べます。途中で Cancel を押すと、先に Discard を選んだ文書も開いたまま残ります。新しい文書の編集中に同じ名前のファイルが外部で作られた場合も、保存時に差分を表示します。外部で削除された場合は Save as で別名保存するか、Overwrite で元の場所に作り直せます。

開いていたファイルが見つからなくなった場合、File → Reload from disk、`:e`、`:e!` は再読み込みを中止し、本文と取り消し履歴を残します。Save as または `:saveas 別の名前` で手元の内容を保存できます。ファイルが存在し、サイズが 0 バイトなら空の文書として読み込みます。

比較中に別のアプリがもう一度保存すると、`gke` は Overwrite と Reload from disk を中止し、編集中の本文を残します。Ctrl-S を押し直して最新の差分を確認してください。Save as で既存ファイルの置き換えを確認している間に保存先が変わった場合は、もう一度 Save as を選び、保存先を確認します。

外部で変更されたときは `:diskdiff` でディスクと本文を比較します。`:saveas 別の名前` なら両方を残せます。`:e!` は編集を破棄し、`:w!` はディスク上のファイルを上書きします。GUI の保存時にも選択できます。`:set bomb` と `:set nobomb` で UTF-8 BOM、`:set ff=dos` と `:set ff=unix` で CRLF / LF、`:set eol` と `:set noeol` で最終改行を指定します。

#### Windows の Shift_JIS で書かれた文書を編集する

通常は UTF-8 で開きます。Windows の Shift_JIS（CP932）を使う場合は、**File → Encoding → Open as Shift_JIS (CP932)** を選ぶか、`ke --encoding cp932 原稿.txt` で起動します。起動後はどちらのエディタでも `:e ++enc=cp932 原稿.txt` で開けます。標準編集では先頭のコロンの代わりに Ctrl-P を押します。ステータスバーに CP932 と表示され、通常の保存ではその文字コードを保ちます。`--headless` の標準出力は UTF-8 です。

- 原文を残して変換するには、`:set fenc=utf-8` の後で `:saveas 原稿-UTF8.txt` を実行します。逆方向の変換は `:set fenc=cp932` です。どちらも File → Encoding から選べます。文字コードの変更は取り消せます。CP932 に切り替えると UTF-8 BOM が外れます。
- 変換できない文字があると、行と列を示して書き込みを中止します。`:w!` でも同じです。該当する文字を直すか、UTF-8 で保存してください。復旧用の下書きには変換できない文字も残ります。
- `:grep ++enc=cp932 [.txt] 東京` で CP932 の文書を検索し、結果から同じ文字コードで開けます。不正なバイト列を含むファイルは対象から外します。文字コードが混在するフォルダでは、文字コードごとに検索してください。

[CP932 の対応表](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP932.TXT)にある Windows 拡張文字も扱えます。複数のバイト列で同じ文字を表せる場合、編集せずに保存すると元のバイト列を保ちます。編集でバイト位置が変わると、同じ文字を表す別のバイト列になることがあります。未定義のコードとユーザー定義の外字には対応していません。

対話中は未保存の本文を平文で `~/.keditor/recovery` に退避します。GUI は約750ミリ秒ごと、端末はキー入力後に更新します。実行中は各エディタが自分の退避先をロックします。異常終了したら File → Recover drafts または `:recover` で候補を更新し、Enter で無名の複製として開きます。元ファイルと照合して別名で保存したあと、不要な候補だけを `:recover! 番号` で削除します。ロック機能のない旧版の下書きは、旧版を実行中でも表示されることがあります。`KE_STATE_HOME` で保存先の親ディレクトリを変更できます。

配布版では、編集中の本文が内部表現で 512 KiB 以上になると、下書きを書き込んでいる間も入力できます。大きな下書きは一度に1つずつ書き込み、完了後に別のタブや追加入力を確認します。異常終了時に復元できるのは最後に退避が完了した内容までです。直前の入力が残らないこともあるため、大切な変更は Ctrl-S で保存してください。

| 操作 | GUI での使い方 |
| --- | --- |
| 開く、保存 | Ctrl-Shift-O、Ctrl-S、別名保存は Ctrl-Shift-S |
| バッファの切り替え | タブをクリック、Ctrl-Tab / Ctrl-Shift-Tab |
| 選択 | マウスでドラッグ、ダブルクリックで単語、行番号をクリックして行選択 |
| クリップボード | Ctrl-Shift-C / X / V。通常モードの Ctrl-V は Vim の矩形選択です |
| 日本語の入力 | Windows では標準編集または Vim の挿入モードで日本語 IME をオンにします。候補を選んで確定すると、そのまま本文に入ります。Google 日本語入力では、別のウィンドウに移ると入力が確定することがあります。取り消すときは切り替える前に Esc を押します。Ctrl-I で自動入力を一時停止し、IME をオフにしてからオンにすると再開します |
| 手動で入力欄を開く | 自動入力がオフのときは、どの OS でも Ctrl-I でカーソル位置に入力欄が開きます。IME で候補を確定し、もう一度 Enter を押すと本文に入ります。取り消すには Ctrl-I、別画面で入力するには Ctrl-Shift-I を押します |
| 文字サイズ | Ctrl とマウスホイール、または View メニュー。Ctrl-0 で初期値の14 pt に戻ります。英数字は等幅、日本語などの全角文字は OS の UI フォントで2セルの中央に表示します。6 pt に縮めても枠を超える文字は四角で示します。本文は変わりません |
| プラグイン | Plugins メニューとツールバーから、現在のファイルに対応する操作を選べます |

Linux で IBus と Mozc を使う場合は Ctrl-I で入力欄を開きます。X11 で `GDK_SCALE=2` を設定して候補一覧が入力位置から離れる場合は、Mozc は通常の倍率のまま、`GDK_SCALE=2 gke` でエディタだけを拡大してみてください。

## 手動で展開して使う

[最新版のリリース](https://github.com/klassic/keditor/releases/latest) から環境に合うファイルをダウンロードしてください。手動で展開した場合は例のようにプラグインのパスを設定します。

| 環境 | ダウンロード |
| --- | --- |
| Windows x64 | [ke-windows-x86_64.zip](https://github.com/klassic/keditor/releases/latest/download/ke-windows-x86_64.zip) |
| Linux x64 | [ke-linux-x86_64.tar.gz](https://github.com/klassic/keditor/releases/latest/download/ke-linux-x86_64.tar.gz) |
| Linux ARM64 | [ke-linux-aarch64.tar.gz](https://github.com/klassic/keditor/releases/latest/download/ke-linux-aarch64.tar.gz) |
| macOS Apple Silicon | [ke-macos-aarch64.tar.gz](https://github.com/klassic/keditor/releases/latest/download/ke-macos-aarch64.tar.gz) |

ファイルの SHA-256 は [SHA256SUMS](https://github.com/klassic/keditor/releases/latest/download/SHA256SUMS) で確認できます。展開後、端末で `ke` ディレクトリに移動して起動します。

```powershell
# Windows Terminal
.\ke.exe --config examples/ke.conf examples/timetable.kl
```

```sh
# Linux / macOS
./ke --config examples/ke.conf examples/timetable.kl
```

設定なしなら `ke notes.txt`、ディレクトリ一覧から開くなら `ke .`。ファイル名は複数指定できます。初めて使う場合は以下の順で試せます。

1. `i` で入力を開始し、日本語などを入力して Esc で戻ります。
2. `Vjj` で3行を選択します。サンプル設定では F8 が行頭に `//` を付けます。取り消しは `u`、やり直しは Ctrl-R です。
3. `:saveas notes.kl` と入力して Enter を押すと、新しいファイルに保存して編集を続けられます。
4. `:wq` で保存して終了、`:q!` で現在の変更を破棄して終了します。F1 で[操作ガイド](docs/help.png)を開けます。

## 操作早見表

| 操作 | キーとコマンド |
| --- | --- |
| 移動 | `h j k l`、矢印、`w b e W B E`、`0 ^ $`、`gg G 42G`、`f t F T`、`; ,`、`%`、`{ }` |
| スクロール | Ctrl-D / U / F / B、`zz zt zb`、`H M L` |
| 挿入・置換 | `i a I A o O`、`r R`、挿入中の Ctrl-W / U、Delete |
| 入力補完 | Ctrl-N / P で候補を選択、Tab で確定、Ctrl-E で取り消し。Ctrl-X Ctrl-O で Klassic の型を使った補完 |
| 編集 | `x X d c y p P J ~`、`dd cc yy`、`D C Y`、`>> << ==`、`gU gu`、`.` |
| 範囲 | `v` で文字、`V` で行、Ctrl-V で矩形。例として `2d3w`、`ci"`、`da(`、`yiw`、矩形選択後の `I` |
| レジスタ・マーク | `"ayy`、`"ap`、`:reg`、`ma`、`'a`、バッククォートと `a` |
| マクロ | `qa` から `q` までを記録し、`@a`、`3@a`、`@@` で再生 |
| 検索 | `/文字列`、`?文字列`、`n N * #`、`:noh`。プロンプトでは上下で履歴、Tab でコマンド補完 |
| 正規表現置換 | `:s/old/new/`、`:%s/old/new/gi`、`:2,5s#(\w+)=(\d+)#\2: \1#g`。選択後の `:` は選択行を対象にします |
| ファイル | Ctrl-S、`:w`、`:wq`、`:x`、`:e file`、`:e!`、`:r file`、`:2,4w excerpt.txt`、`:sort`、`:sort!` |
| ファイル一覧 | `:Ex [dir]`。Enter で開く、`-` で親へ、`.` で隠し項目の切り替え、`q` で戻る |
| バッファ | `:enew`、`:ls` から Enter、`:b 2`、`:bn :bp`、`:bd`、`:wa`、`:qa`、`:qa!` |
| 画面分割 | `:vs [file]` で左右、`:sp [file]` で上下。Ctrl-W w で切り替え、`:only` で現在の画面だけに戻す |

![サンプルとプラグイン実装を左右に分割し、words を検索](docs/split.png)

最大2ペインです。同じファイルを開くと編集内容と履歴を共有し、カーソル位置は別々に保持します。分割中の `:q` は現在のペインを閉じます。全体を終了するには `:qa` を使います。未保存のバッファがあれば確認できるよう終了を止めます。

## 入力補完を試す

`ke examples/timetable.kl` でサンプルを開き、`16ggO` で16行目の上に空行を作って `pri` と入力します。Tab で `println` が入り、Esc で通常モードに戻れます。`u` で空行を作る前まで取り消せます。

![pri に対して文書中の println や組み込み関数を提案する画面](docs/completion.png)

挿入・置換モードでは、単語を2文字入力すると近くの行や開いている別のバッファから候補が出ます。日本語の単語も対象です。`.kl` と無名のバッファでは Klassic のキーワード、型、よく使う組み込み関数も候補になります。単語補完は `ke` 単体で使えます。

| キー | 動作 |
| --- | --- |
| Ctrl-N / Ctrl-P | 手動で全バッファを検索し、次・前の候補を選びます。単語候補は最大100件です |
| ↓ / ↑ | メニュー内で次・前の候補へ移動します |
| Tab / Ctrl-Y | 選択中の候補を確定します。未選択なら先頭を確定します。メニューがなければ Tab は通常の字下げです |
| Enter | 選択中なら確定、未選択なら改行します |
| Ctrl-E | 確定せずに閉じて、入力した文字を残します |
| Esc | 選択中の候補があれば確定して通常モードに戻ります |

文字を入力し続けると候補が絞られます。候補を選んでから `(` や空白などを打つと、選択を確定してその文字を続けます。`:set noautocomplete`（`:set noac`）で手動のみに、`:set ac` で自動表示に戻せます。`:set ic` では英字の大小を区別せずに探し、元の綴りで補完します。

### Klassic の型を使う

`klassic` が PATH にあるか、環境変数 `KLASSIC` に実行ファイルの絶対パスを指定している場合は、続けて **Ctrl-X Ctrl-O** を押すとローカルの `klassic lsp` が未保存のコードを解析します。たとえば上の空行で `println(stop.` まで入力して試してください。`name` を選ぶと画面下に型の `String` が表示されます。`import std.un` や `Map#ge` の補完にも使えます。

![stop. に対するフィールドとメソッドの補完、選択中の name の型は String](docs/symbols.png)

この操作でだけコンパイラを起動し、現在のバッファを標準入力から渡します。待ち時間の上限は3秒です。別の行に import を追加する必要がある候補は除外しています。

## 設定とプラグイン

標準編集では、Plugins → New plugin… で `NumberLines` と入力し、Build current plugin でビルドします。Open plugin sample でサンプルを開き、2行を選んで Run plugin command… から `NumberLines` を実行します。連番の書式を変える手順は [NumberLines の作り方と SDK リファレンス](plugins/WORKSHOP-ja.md) にあります。

`ke` と Vim モードでは `:pluginnew NumberLines`、`:pluginbuild NumberLines`、`:pluginsample NumberLines` の順に実行して2行を選び、`:NumberLines` を実行します。

[examples/ke.conf](examples/ke.conf) は設定ファイルの例です。`--config FILE`、環境変数 `KE_CONFIG`、または起動後の `:source FILE` で読み込みます。パスの基準は起動時の作業ディレクトリです。常用する設定では絶対パスや `~/` が便利です。

```text
set theme=dark nu rnu ai et ts=4 hls syntax
plugindir plugins
map f2 Check
map f3 Format
map f4 Outline
map f5 Stats
map f8 Prefix //
```

`:set theme=light`、`:set theme=mono`、`:set nonu nornu`、`:set ignorecase` なども使えます。`NO_COLOR` があれば初期値は mono です。改行形式の変更は編集時に `:set ff=dos`、`:set ff=unix`、`:set noeol` で指定します。

**プラグインは信頼できるものだけを有効にしてください。** 明示的に読み込んだ実行ファイルに、編集中のテキストと選択範囲を JSON で渡します。プラグインは起動したユーザーの権限で動作します。作業ディレクトリを自動で探索してプラグインを起動することはありません。

- `:plugins` で一覧、`:plugin FILE` / `:plugindir DIR` で追加、`:reload [name]` で再読み込み、`:unload name` で解除します。
- `transform` は `:Upper`、`:Lower`、`:Prefix`、`:Unprefix` を提供します。F6 は選択範囲または現在行を大文字に変換します。
- `hygiene` は `:Stats`、`:Trim` を提供します。**有効な間は .kl の保存時に行末の空白とタブを削除します。** 取り消し可能です。
- コマンド、モード別キー、ファイルを開いた時、保存の前後に処理を登録できます。[プラグイン開発ガイド](plugins/README.md) に JSON の仕様と最小例があります。

![選択した3行をコメント化し、Stats で集計した結果](docs/plugin.png)

### 形式別プラグイン

[plugins/](plugins/FORMATS.md) に形式ごとのフォルダがあります。リポジトリのルートで本体とプラグインを一括ビルドし、JSON のサンプルを開いてみましょう。Windows では `./build/ke` を `.\build\ke.exe` に読み替えてください。

```sh
klassic build.kl
./build/ke --config examples/ke.conf plugins/json/example.json
```

1. F2 で検査、F3 で整形します。F4 でキーの一覧を開き、移動先を選んで Enter を押します。
2. `:vs plugins/yaml/example.yaml` で右側に YAML を開きます。`:ft` で、今のファイルで使えるコマンドを確認できます。
3. `:ToJson` で YAML を JSON に変換します。`u` で元に戻せます。別名で残すには変換後に `:saveas route.json` を実行します。

![keditor で JSON と YAML を開き、両方を F3 で整形した画面](docs/formats.png)

ファイル名に応じて構文強調、補完候補、コメント記号、見出しの抽出規則が切り替わります。53形式のうち16形式では検査や変換などの専用コマンドも使えます。形式別プラグインが保存時に自動で整形することはありません。

## ソースからビルド

ビルドには **Klassic v0.16.0 以降**が必要です。[公式リリース](https://github.com/klassic/klassic/releases/latest) の `klassic` を PATH に通してください。keditor v0.2.1 から、モジュールの公開範囲を `export` で明示しています。

```sh
klassic --version
git clone https://github.com/klassic/keditor.git
cd keditor
klassic build
```

実行ファイルは Windows では `build/ke.exe`、Linux / macOS では `build/ke` に作られます。サンプルをすぐに試すなら、`klassic run -- examples/timetable.kl` でビルドと起動をまとめて行えます。

**GUI と全プラグインもまとめてビルド**するには、リポジトリのルートで `klassic build.kl` を実行します。[build.kl](build.kl) が `plugins/名前/名前.kplugin` を読み、実行ファイルを持つプラグインを同じフォルダにビルドします。[個別ビルドの例](plugins/README.md#サンプルを試す) もあります。コンパイラを PATH に置かない場合は環境変数 `KLASSIC` に絶対パスを指定してください。

```sh
klassic build.kl
./build/gke --config examples/ke.conf plugins/json/example.json
```

v0.4.0 の配布版は [Klassic v0.17.0](https://github.com/klassic/klassic/releases/tag/v0.17.0) でビルドしています。macOS では [等幅フォントの取得処理](https://github.com/klassic/klassic/pull/975) が Menlo を探し、見つからなければユーザーの固定幅フォント、システムフォントの順に試します。配布版と同じく `--require-mono` を指定すると、`std.gui.drawMonoText` と `monoTextWidth` が揃っていない環境ではビルドを中止します。

### テストと配布ファイルの作成

ビルド、テスト、配布ファイルの作成はすべて Klassic で実行できます。Python は不要です。

- `--test` は単体テストに続いて、全形式のプラグイン、CLI、端末、GUI を実際に動かします。端末のテストには Windows の非表示コンソール、Linux / macOS の擬似端末を使います。Linux でのテストには glibc と GTK 3 が必要です。画面のない環境では `xvfb-run` も用意してください。
- `--package` は `std.archive` と `std.compress` を使って ZIP または tar.gz を作ります。

```sh
klassic build.kl --test --package
klassic build.kl --target linux-aarch64 --package
klassic test src
klassic run -- --headless --keys 'iHello world<Esc>0ciwGoodbye<Esc>'
```

`--headless` は編集後のバッファを標準出力へ出し、スクリプトのエラーで終了コード 1 を返します。保存コマンドは通常どおりディスクに書き込みます。`-c 'set ic'` と `--keys '...'` は複数指定できます。`<Esc>`、`<CR>`、`<C-r>`、`<F6>`、`<lt>` などでキーを指定します。

### 実装を読む

| ファイル | 役割 |
| --- | --- |
| [terminal_app.kl](src/terminal_app.kl) と [session.kl](src/session.kl) | 端末モードの復元、引数、エディタの起動、ペイン |
| [desktop.kl](src/desktop.kl) と [desktop_grid.kl](src/desktop_grid.kl) | GUI のメニュー、タブ、マウス操作、文字の描画 |
| [keys.kl](src/keys.kl) | モード、回数指定、演算子、マクロ、ドットリピート |
| [completion.kl](src/completion.kl) と [omni.kl](src/omni.kl) | 単語候補、Klassic の言語サーバーとの通信、型を使った補完 |
| [klassic_tools.kl](src/klassic_tools.kl) | Klassic の実行とテスト、標準ライブラリの検索、出力とエラー位置の取得 |
| [edit.kl](src/edit.kl) と [motion.kl](src/motion.kl) | 文字・行・矩形の編集、移動とテキストオブジェクト |
| [document.kl](src/document.kl) | バッファごとの変更履歴、保存済み世代の判定、読み書き |
| [commands.kl](src/commands.kl) と [substitute.kl](src/substitute.kl) | Ex コマンド、行範囲、正規表現置換 |
| [screen.kl](src/screen.kl) と [explorer.kl](src/explorer.kl) | ANSI 描画、表示幅、構文強調、ファイル一覧 |
| [plugins.kl](src/plugins.kl) と [plugin_api.kl](src/plugin_api.kl) | プラグイン登録、プロセス、タイムアウト、応答の検証 |
| [filetype.kl](src/filetype.kl) と [format_api.kl](src/format_api.kl) | ファイル名の判定、形式ごとの設定、選択範囲の処理 |

### 対応範囲

- UTF-8 と明示的に指定した CP932 のテキストが対象です。BOM、LF / CRLF、最終改行の有無を保持します。混在改行では LF の前の CR が制御文字として見えることがあります。新規ファイルは LF で最終改行ありです。
- 保存には同じディレクトリの一時ファイルと `std.file.replaceFile` を使います。外部変更を検出すると通常の保存を止めます。シンボリックリンクへの上書きは拒否します。退避の対象は本文です。取り消し履歴はメモリ内に保持します。
- Vim の主要な操作を実装しています。Vimscript 互換性はありません。通常検索はリテラル、置換は `std.regex` の正規表現です。大文字小文字を無視する検索は ASCII を対象とします。
- 位置は Unicode コードポイント単位で管理し、描画では書記素と端末のセル幅を考慮します。複数行にわたるコメントと文字列の色分けでは、表示範囲の先頭から最大1,000行さかのぼります。端末のサイズ変更は次の入力で反映します。
- [Windows コンソール](tests/windows_smoke.kl) と [Unix 疑似端末](tests/pty_smoke.kl) のテストでは実行ファイルにキーを送り、保存結果と端末モードの復元を検証します。macOS の CI では配布ファイルからインストールした `gke` を引数なしで起動し、プラグインを使う分割画面でも起動を確認します。
