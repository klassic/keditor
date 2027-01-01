# keditor の実用性の確認記録

## 変更前の状態

Windows 11 Pro x64 10.0.26300、Ryzen 9 5900X、712527a、公式配布版 klassic 0.17.0。PATH の先頭と KLASSIC を同じ build/toolchain/klassic.exe に設定。README.md、README-ja.md、plugins/README.md、開発ガイドを確認した。以下は作業開始時点の判定。テストには一時フォルダを使う。

| 優先度 | 判定 | 操作と観察結果 |
|---|---|---|
|P0|利用できる|windows_smoke で端末に文字を送り、CRLF 保存と端末の復帰を確認。desktop_test で日本語のファイル名、整形、保存を確認。|
|P0|改善が必要|2タブを編集して終了すると破棄の一括確認のみ。外部から書き換えて保存するとエラーが出るが差分は見えない。|
|P0|未実装|無名バッファの異常終了後の復元。再起動時に候補が出ない。|
|P0|未確認|Ctrl-Shift-I のダイアログでは日本語を挿入できる。本文での実際の変換と候補位置は別途確認する。Windows のテスト用リンク作成は権限不足。|
|P1|改善が必要|起動直後は Vim の通常モード。キー i の前に打った文章はコマンドになる。検索は / と :s で可能。置換ごとの採否とプレビューはない。|
|P1|利用できる|Ctrl-Tab、分割、ドラッグ選択、フォルダ参照、同じ本文を2ペインで編集できる。|
|P1|未実装|同名タブの識別、フォルダ内の全文検索、プラグインのひな型生成とエディタ内ビルド。|
|P2|利用できる|pri と Tab で補完、F4 でアウトラインを表示。プラグインの読み込み、コマンド、保存フックがある。|
|P2|改善が必要|環境設定は設定ファイルで行う。単一行に「変」を挿入し中央に移動すると 1 MB で4.39秒、10 MB で48.04秒。|
|P2|未確認|複数ファイルの LSP、長時間のメモリ推移。|
|P3|改善が必要|12 pt の固定幅フォントに和文も渡り、小さな字形で画線が欠ける。内容は tools/windows_gallery.kl で再現できる。|
|P3|未確認|高 DPI と他 OS での表示、配布物からの全シナリオ。|

## 計測方法

Windows x64、同一 CPU で [変更前](bench-before.csv) と [変更後](bench-after.csv) を計測した。変更後は日本語、ソース、長い一行の各1、10、100 MB で先頭、中央、末尾の入力、検索、保存、再読込後の全文一致を確認。長い一行は英数字の先頭に日本語を入れた状態で計測した。1 MB の中央移動が4,393.5 ms から3.9 ms、10 MB では48,041 ms から38 ms に短縮した。100 MB の一行では中央移動280 ms、入力470 ms、スクロール244 ms、検索190 ms、保存457 ms、ピーク約1.83 GB。通常の100 MB の文書も開くまで8～9秒かかり、さらに改善の余地がある。通常起動とは別に PowerShell の Measure-Command で ke --clean --headless --keys 'iabc<Esc>' を5回測り、中央値は変更前27.41 ms、変更後25.55 ms。1回ごとの変動を含む参考値。

tests/bench_cycle.kl の[反復試験](bench-cycles.csv)では、約100 KB の日本語文書を開き、編集、検索、Undo、再描画、閉じる操作を3,000回繰り返した。250回ごとの休止中にプロセスのワーキングセットとプライベートバイトを測定。ワーキングセットは250回時の203 MB から1,750回で564 MB に増え、それ以降3,000回までの増加は約49 KB。プライベートバイトも同じ期間は変わらなかった。全ての操作やサイズでのメモリリークの有無までは判断できない。

tests/bench.kl をビルドし、種類 ja、code、long と十進 MB 数を渡してケースごとに新しいプロセスを起動する。テストは一時ディレクトリで同じ行を反復し、最後に検索目印を加える。open は読み込みと初回描画用データの生成、jump と input はそれぞれ移動、1字入力と画面更新を含む。単位はマイクロ秒。プロセスのピークワーキングセットは Windows の PeakWorkingSet64 を外から採取する。生成・検証分も含む。初回計測では long 10 を中央編集後に打ち切った。long 100 はこの時点で未実行。

## 描画

tools/windows_gallery.kl を Windows でビルドし、出力先ディレクトリを渡す。ウィンドウのクライアント領域を撮影するため、撮影中はほかのウィンドウを重ねない。empty、japanese、tabs、split、search、completion、error の7条件。tests/font_test.kl で修正前は「駅」が欧文用の描画に渡ることを確認。変更後は全角文字を中央に置き、B の位置は A の3セル後。本文入力用の変換状態と候補位置を指定する API は [Klassic #1041](https://github.com/klassic/klassic/issues/1041) で問い合わせた。対応版で変換開始、文節変更、確定と取消、スクロール後の候補位置を再検証する。

Windows で同じ文書を 900 × 560 で比較。日本語の輪郭が滑らかになり、全角文字の選択と検索表示は2セルを保った。本文は16行から14行に減った。View → Settings で調整できる。

| 表示 | 変更前 | 変更後 |
| --- | --- | --- |
| 空 | [12 pt](screens/before/empty.png) | [14 pt](screens/after/empty.png) |
| 日本語 | [12 pt](screens/before/japanese.png) | [14 pt](screens/after/japanese.png) |
| タブ | [12 pt](screens/before/tabs.png) | [14 pt](screens/after/tabs.png) |
| 分割 | [12 pt](screens/before/split.png) | [14 pt](screens/after/split.png) |
| 検索 | [12 pt](screens/before/search.png) | [14 pt](screens/after/search.png) |
| 補完 | [12 pt](screens/before/completion.png) | [14 pt](screens/after/completion.png) |
| エラー | [12 pt](screens/before/error.png) | [14 pt](screens/after/error.png) |

## 検証結果

- 複数ファイル。Windows x64 で一時フォルダに東/main.kl と西/main.kl を作成。tests/desktop_test.kl でタブ名とドラッグ後の順番を確認。src/workspace_test.kl は `:Ex`、`:vs`、`:goto 2:2`、`:grep [.kl] 駅`、Enter、`:results`、j、Enter、`:back` の順に操作し、西の2行2文字目に戻った。タブ移動後も別ペインは東の1行目を保持。固定と再オープンも確認した。
- クラウド CI での検索処理。0.17.0 のネイティブコンパイラはスレッドからのファイル情報取得を拒否したため、[Klassic #1044](https://github.com/klassic/klassic/issues/1044) に報告。ファイル単位で処理を分け、GUI のタイマーと端末の Enter で再開する。1ファイルの読み込み中は中断できない。対応版で報告中の Linux 向けビルドと各 OS の CI を再実行する。
- Klassic の開発。tests/language_test.kl は一時フォルダの helper.kl と main.kl を開く。定義、シンボル、参照の順に移動。未保存の引数を整数に変えて `:Check` の診断から該当位置へ移動し、文字列に修正。`:Format` と再診断の後に元ファイルが未変更であることを確認。Ctrl-X Ctrl-O と Tab で greet を補完した。保存後の公式 `klassic check` は成功。診断は一定時間内に届かなければ再試行を案内する。
- 配布物。開発版 db7aa93 の [CI](https://github.com/klassic/keditor/actions/runs/53112774898) は Windows x64、macOS Apple Silicon、Linux x64・ARM64 で成功。tests/package_test.kl は ZIP または tar.gz を一時フォルダに解凍し、ke の Upper で「hello 駅」を大文字にして保存。gke で ! を追記して保存し、分割した状態で3.5秒後にもプロセスが生存していることを確認。各 OS の GUI テストには実ウィンドウを使い、Linux では Xvfb を使用。macOS は install.sh からも起動。全環境とも自動試験で、各 OS の利用者が両言語の説明を初見で再現できるかは未確認。

- 日本語の執筆。Windows 11 x64 の開発版 gke を自動操作。Ctrl-I で本文のカーソル位置に入力欄を開き、Google 日本語入力で ai、空白2回、上矢印で「アイ」から「愛」に戻し、Enter で変換確定。もう一度 Enter で本文に「愛」が1回入り、改行は増えなかった。候補一覧は入力位置の下に表示。Ctrl-H の検索・置換画面で愛を検索し、1/1 を確認して「愛知県」に置換。Ctrl-P から `w 一時フォルダ/日本語.txt` で保存し、ke で開くと「愛知県」と LF。UTF-8 のバイト列は `E6849BE79FA5E79C8C0A`。tests/desktop_test.kl は入力途中に Ctrl-I で閉じて変更が残らないことを検査する。自動的な IME 開始と他 OS の候補位置は未確認。
- 0.17.0 でウィンドウのコールバックを直接保持する実験は [Klassic #1042](https://github.com/klassic/klassic/issues/1042) のエラーになり、採用していない。対応版で再度最小例を実行する。Windows ではパネルのサイズ変更通知が届かないため、ウィンドウのサイズからツールバーの高さを引いて補う。[Klassic #1043](https://github.com/klassic/klassic/issues/1043) の修正版でパネルの通知と高 DPI での位置を再検証する。
- 保存とプラグインの停止。tests/plugin_test.kl で未保存の行末に空白2個を置き、保存前に空白を除去するプラグインの後で別のプラグインを500ミリ秒でタイムアウトさせた。修正前は2個とも消えた。修正後はエラー応答、タイムアウト、書き込み先ディレクトリがない場合も本文と元ファイルが残った。カーソル、Redo、外部変更の検知、別名保存も確認した。

- 初めてのプラグイン。Windows x64、公式 0.17.0 を使用。plugins/WORKSHOP-ja.md の手順1～3を tests/workshop_test.kl で自動実行。生成開始から最初の2行の変換まで107 ms。別プロセスの ke でも生成からの実行を確認。これは操作自体の時間。初見の人が説明を読み始めてからの所要時間は未計測。
- 自分で拡張して使い続ける。手順4で「1.」を「1)」に変更し、保存、再ビルド、再読み込みを確認。次に構文エラーを入れてビルドを失敗させてもマニフェストと無名文書の未保存の本文は変わらず、直前の版が動いた。同じ実行ファイルを別プロセスの ke と gke の実ウィンドウから呼び出し、Undo と Redo で3行を一度に戻して再適用した。

- 安全な一括変更。Windows x64 の ke で「南口 南口」と「南口」の2行に `:preview 南口 => 北口` を実行し、j とスペースで2件目を除外。Esc なら変更なし、Enter では1件目と3件目が「北口」、u で原文、Ctrl-R で再適用。src/keys_test.kl、src/preview_test.kl に回帰テスト。tests/standard_test.kl では GUI の検索欄に h、置換欄に駅を入力し、Cancel で hi を維持、Apply checked で駅i、Undo で hi に戻ることを確認。自動試験ではモデルレスで同じフォームを操作。上記の日本語試験ではモーダル表示を使用。

- 初めての利用。Windows x64、tests/standard_test.kl の実ウィンドウで hi を入力し Ctrl-A、Ctrl-C、Esc、End、Ctrl-V で hihi、Ctrl-Z で hi、Ctrl-S で保存。タブを閉じて再読込後も hi と LF。F12 で Vim に変更し Ctrl-V が矩形選択になることも確認。自動操作であり、初見の利用者による評価は未実施。
- 障害からの復旧。tests/recovery_test.kl で一時フォルダの BOM・CRLF・最終改行なしの文書と無名の2行を編集、子プロセスを終了コード77で終了。外部で元ファイルを書き換えた後、親プロセスが両方の複製を開いた。別名保存に成功し元ファイルは外部で変更したまま。未退避のキー入力と実際の電源断は未検証。
