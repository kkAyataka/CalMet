CalMet
======

Calculate event metrics of the Google Calendar


Build and Run
-------------

1. Turn on the Google Calendar API by [Official Guide](https://developers.google.com/calendar/quickstart/python?hl=ja)
2. Download credentials.json and locate at project root directory
2. Install dependent libraries
    - `pip install -r pip-requirements.txt`
3. Run calmet
    - `python src/calmet.py list`
    - `python src/calmet.py fetch calendar@group.calendar.google.com 2019`
    - `python src/calmet.py metrics 2019`
    - `python src/calmet.py report 2019`
    - `python src/calmet.py lint 2019`


Fetch event data and Get metrics
--------------------------------

### 1. Get calendar list

```
$ python src/calmet.py list
id: calendar@group.calendar.google.com, name: Schedule
```

### 2. Fetch event data and save to db

```
$ python src/calmet.py fetch calendar@group.calendar.google.com 2019
```

### 3. Get metrics

```
$ python src/calmet.py metrics --type=month 2019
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

### 4. Generate HTML report

```
$ python src/calmet.py report 2019
Wrote calmet-2019.html (... events, ... hours, until 2019-12-31)
```

Open the generated HTML file in a browser to see charts of the records.

The report shows the achievement against a goal of average study hours per day, counting all days including weekends and holidays.
The default goal is 1.5 hours. Change it with `--goal` (e.g. `report --goal=2 2019`).

### 5. Find event names with leading or trailing spaces

```
$ python src/calmet.py lint 2019
2019-01-05T09:00:00+09:00	" Reading"
2019-02-10T20:00:00+09:00	"Study "
total	2
```


License
-------

[MIT License](LICENSE.txt)
