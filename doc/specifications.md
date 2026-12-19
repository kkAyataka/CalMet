CalMet Specidications
================================================================================

Calendar Event Metrics

Command
--------------------------------------------------------------------------------

|                  コマンド                   |                 説明                 |                          例                          |
|:--------------------------------------------|:-------------------------------------|:-----------------------------------------------------|
| list                                        | カレンダーの一覧を表示する           | calmet list                                          |
| fetch [\<options>] \<year> | データを取得してDBに保存する         | calmet fetch calendar@group.calendar.google.com 2019 |
| metrics [\<options>] \<year>                | データのメトリクスを計算して表示する | calmet metrics 2019                                  |
| report [\<options>] \<year>                 | 記録をビジュアライズしたHTMLを出力する | calmet report 2019                                 |
| lint \<year>                                | データの問題(イベント名の前後の空白)を検出する | calmet lint 2019                             |


### list

カレンダー一覧を取得する。

```
$ python src/calmet.py list
id: calendar1@group.calendar.google.com, name: 勉強記録
id: calendar2@group.calendar.google.com, name: イベント
id: example@gmail.com, name: 予定
```


### fetch [\<options>] [\<calendar_id>] \<year>

指定のカレンダーの年に登録されているイベントをDBに保存する。
2回呼び出した場合は、前回取得した以降の新しいイベントのみを取得する。

#### --clean

取得済みのデータを削除してから再取得する。

#### --name=<calendar_name>

カレンダー名によってカレンダーを指定する。同名のカレンダーが複数存在する場合は、
はじめにマッチしたカレンダーのイベントを取得する。

idかnameのどちらかの指定が必要。

#### --id=calenar_id

IDによってカレンダーを指定する。指定したIDの指定した年のデータを保存する。

idとnameの両方が指定された場合、idが優先される。

### metrics [\<options>] \<year>

指定年のデータのマトリクスを計算して出力する。

#### --type=<metrics_type>

`week`、`month`、`year`を指定する。出力はTSV形式。

`week`は1週間毎にイベント時間を合計して出力する。

```
$ python ./src/calmet.py metrics --type=week 2019
12-30   5.0
01-06   11.5
01-13   8.5
...(略)
09-01   25.0
09-08   16.5
total   339.5
```

`month`は1か月毎にイベント時間を合計して出力する。

```
$ python ./src/calmet.py metrics --type=month 2019
01      45.5
02      66.0
03      33.0
04      9.0
05      26.0
06      9.5
07      47.5
08      61.5
09      41.5
total   339.5
```

`year`は1年間のイベントを、イベント名毎にイベント時間を合計して出力する。

```
$ python ./src/calmet.py metrics --type=year 2019
CalMet  12.0
CodeceptJS      10.0
...(略)
『Software Design』     78.5
『日経Linux』   56.0
total   339.5
```


### report [\<options>] \<year>

指定年のDBの記録から、グラフでビジュアライズしたHTMLレポートを生成する。データはHTMLに埋め込まれるため、出力ファイル単体でブラウザで閲覧できる(外部への通信なし)。

```
$ python ./src/calmet.py report 2019
Wrote calmet-2019.html (... events, ... hours, until 2019-12-31)
```

レポートの内容:

- 合計時間、記録日数、最長連続記録、1日あたりの時間、直近30日の時間
- 目標(全日平均の1日あたり時間)の達成度。達成率、目標ラインとの差(貯金・遅れ)、直近30日の達成率、年間目標までの必要ペース、月ごとの1日平均と達成率
- マイルストーン(100時間単位の節目、前年の合計、自己ベスト、年間目標)までの残り時間と必要ペース
- 過去の年との累積時間の比較(目標ペースの線を含む)
- 日ごとのカレンダー(ヒートマップ)
- 月別の時間(前年との比較)
- イベント名ごとの時間。`『』`で始まる名前は書籍として本棚にも表示する
- 開始時刻・曜日ごとの時間

集計期間は、当年は今日まで(記録のない日も日数に含める。今日より後のイベントは集計しない)、過去の年は12月31日まで、未来の年は最後に記録したイベントの日まで。
DBに保存されていない年は比較対象に含まれない。

#### --output=<path>, -o <path>

出力先のファイルパス。省略時は `calmet-<year>.html`。

#### --goal=<hours>, -g <hours>

目標とする1日あたりの平均時間。土日祝日を含む全日数で割った平均で評価する。年間目標は `<hours> × 年の日数`。0より大きい値を指定する。省略時は `1.5`。


### lint \<year>

指定年のDBの記録から、イベント名の前後に空白(全角スペース、タブ、改行を含む)があるイベントを検出し、
開始日時とイベント名をTSVで表示する。空白が分かるようにイベント名は `"` で囲む。最後に検出件数を表示する。
DBは変更しない。

```
$ python ./src/calmet.py lint 2019
2019-01-05T09:00:00+09:00	" 読書"
2019-02-10T20:00:00+09:00	"勉強 "
total	2
```

指定年のデータがDBにない場合はエラーメッセージを表示して終了する。


DB
--------------------------------------------------------------------------------

- SQLite 3
- events_{year}テーブルに年ごとにイベント情報を補完する
    - e.g. events_2019
- journalテーブルに各年ごとに情報を取得した期間や更新日を記録する


### journal table

- テーブル名: journal

テーブルのスキーマ

|   列    |  Type   |                     説明                      |            例             |
|:--------|:--------|:----------------------------------------------|:--------------------------|
| year    | INTEGER | プライマリキー。データの年                    | 2019                      |
| updated | TEXT    | テーブルを更新した日付。ISO8601形式           | 2019-09-07T20:44:12+09:00 |
| last    | TEXT    | テーブルに格納している最後の日付。ISO8601形式 | 2019-12-31T23:59:59+09:00 |
| api_ver | TEXT    | データを取得した際のAPIのバージョン           | v3                        |


### events table

- テーブル名: events_{year}
    - e.g. events_2019

テーブルのスキーマ

|      列       |  Type   |                    説明                     |                          例                          |
|:--------------|:--------|:--------------------------------------------|:-----------------------------------------------------|
| id            | INTEGER | プライマリキー。Calendar APIが返すeventのID | abcdefghijklmnopqrstuvwxyz                           |
| calendar_id   | TEXT    | カレンダーのID                              | abcdefghijklmnopqrstuvwxyz@group.calendar.google.com |
| calendar_name | TEXT    | カレンダーの名前                            | 01-勉強記録                                          |
| name          | TEXT    | イベント名                                  | 『Software Design』                                  |
| description   | TEXT    | イベントの説明文                            | vol:201909\nread:20                                  |
| start         | TEXT    | 開始日時。ISO8601形式                       | 2019-09-07T20:00:00+09:00                            |
| end           | TEXT    | 終了日時。ISO8601形式                       | 2019-09-07T21:00:00+09:00                            |
| minutes       | INTEGER | イベント時間。単位は「分」                  | 60                                                   |
| raw           | TEXT    | APIが返した生のJSONデータ                   | {{"attachments": [...}                               |


参考
--------------------------------------------------------------------------------

- [Google Calendar API](https://developers.google.com/calendar/?hl=ja)
- [Calendar API PyDoc](https://developers.google.com/resources/api-libraries/documentation/calendar/v3/python/latest/?hl=ja)
- [Calendar API Reference](https://developers.google.com/calendar/v3/reference/?hl=ja)
- [SQL As Understood By SQLite](https://www.sqlite.org/lang.html)
