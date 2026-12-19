# Copyright 2026 kkAyataka
#
# Distributed under the MIT License.
# https://opensource.org/licenses/MIT

import sys
import calmet_db

def lint_cmd(args):
    # args
    year = args.year

    # initialize
    db = calmet_db.CalMetDB()
    db.open()

    if year not in db.get_event_years():
        db.close()
        print(f'No events for {year}. Run fetch first.', file=sys.stderr)
        exit(1)

    # str.strip() also removes full-width spaces, tabs and newlines
    found = [(start, name) for start, name in db.get_start_and_names(year)
             if name != name.strip()]

    for start, name in found:
        print(f'{start}\t"{name}"')

    print(f'total\t{len(found)}')

    # cleanup
    db.close()
