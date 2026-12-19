# Copyright 2019 kkAyataka
#
# Distributed under the MIT License.
# https://opensource.org/licenses/MIT

import datetime
import json
import os.path
from collections import defaultdict
import calmet_db

TEMPLATE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report_template.html')


def year_length(year):
    return (datetime.date(year, 12, 31) - datetime.date(year, 1, 1)).days + 1


def load_year_events(db, year):
    # start is stored as ISO8601 string in JST. Use the string as-is (local date/time)
    # instead of SQLite date functions, which convert to UTC.
    return [(name, start, minutes) for (name, start, minutes) in db.get_events(year)
            if start[:4] == str(year)]


def build_cumulative(events, year, end_date):
    per_day = defaultdict(float)
    for _, start, minutes in events:
        day = datetime.date.fromisoformat(start[:10])
        per_day[day.timetuple().tm_yday] += minutes / 60

    total = 0
    cumulative = []
    for i in range(1, end_date.timetuple().tm_yday + 1):
        total += per_day.get(i, 0)
        cumulative.append(round(total, 2))

    return cumulative


def build_report_data(db, year, today):
    years = [y for y in db.get_event_years() if y <= year]
    if year not in years:
        return None

    events = load_year_events(db, year)
    if len(events) == 0:
        return None

    # end of the period: the last recorded day for the current/future year, Dec 31 for past years
    last_event_date = datetime.date.fromisoformat(max(e[1] for e in events)[:10])
    if year < today.year:
        end_date = datetime.date(year, 12, 31)
    else:
        end_date = last_event_date

    cumulative = {}
    for y in years:
        y_events = events if y == year else load_year_events(db, y)
        if len(y_events) == 0:
            continue
        y_end = end_date if y == year else datetime.date(y, 12, 31)
        cumulative[y] = build_cumulative(y_events, y, y_end)

    daily = defaultdict(float)
    month = defaultdict(float)
    hour = defaultdict(float)
    weekday = defaultdict(float)
    topics = {}
    for name, start, minutes in events:
        hours = minutes / 60
        day = start[:10]
        daily[day] += hours
        month[int(start[5:7])] += hours
        hour[int(start[11:13])] += hours
        weekday[datetime.date.fromisoformat(day).weekday()] += hours

        t = topics.setdefault(name, {'name': name, 'hours': 0, 'sessions': 0, 'first': day, 'last': day})
        t['hours'] += hours
        t['sessions'] += 1
        t['first'] = min(t['first'], day)
        t['last'] = max(t['last'], day)

    month_prev = defaultdict(float)
    if year - 1 in cumulative:
        for _, start, minutes in load_year_events(db, year - 1):
            month_prev[int(start[5:7])] += minutes / 60

    return {
        'year': year,
        'cum': cumulative,
        'daily': {k: round(v, 2) for k, v in sorted(daily.items())},
        'month': [round(month.get(i, 0), 2) for i in range(1, 13)],
        'month_prev': [round(month_prev.get(i, 0), 2) for i in range(1, 13)],
        'topics': sorted(topics.values(), key=lambda t: -t['hours']),
        'hour': [round(hour.get(i, 0), 2) for i in range(24)],
        'weekday': [round(weekday.get(i, 0), 2) for i in range(7)],
        'last_date': end_date.isoformat(),
        'sessions': len(events),
    }


def render_html(data):
    with open(TEMPLATE_PATH, encoding='utf-8') as f:
        template = f.read()

    # escape "</" so that event names cannot close the <script> element
    payload = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')

    return template.replace('__DATA__', payload)


def report_cmd(args):
    year = args.year
    output = args.output or f'calmet-{year}.html'

    db = calmet_db.CalMetDB()
    db.open()

    data = build_report_data(db, year, datetime.date.today())

    db.close()

    if data is None:
        print(f'No events for {year}. Run "fetch" first.')
        return

    with open(output, 'w', encoding='utf-8') as f:
        f.write(render_html(data))

    total = data['cum'][year][-1]
    print(f'Wrote {output} ({data["sessions"]} events, {total:.1f} hours, until {data["last_date"]})')
