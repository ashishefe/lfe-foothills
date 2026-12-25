#!/usr/bin/env python3
"""Fetch every figure on the Foothills page from its publisher.

    python3 scripts/fetch_data.py
    python3 scripts/fetch_data.py --accept=pov,life    skip the checks for these, after looking at them

Writes data/foothills.json (the last good figures) and data/changes.csv (every figure added or revised).
Standard library only, plus curl. Each measure is checked on its own: if a source fails or its figures
look wrong, the last good figures stay and the page says so.

Exit code 0: everything refreshed. 2: some sources failed and older figures were kept.
"""
import csv, datetime, io, json, math, pathlib, re, statistics, subprocess, sys, threading, time, urllib.request, zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

DATA = pathlib.Path(__file__).resolve().parent.parent / 'data'
STARTED = datetime.datetime.now(datetime.timezone.utc)
TODAY = STARTED.date()
EPOCH = 'https://epoch.ai/data/'
START = 2005
cache, failed, locks = {}, defaultdict(list), defaultdict(threading.Lock)


def get(url):
    """Download once. A host that fails twice is not tried again in this run."""
    host = url.split('/')[2]
    with locks[url]:
        if url not in cache:
            for wait in (4, 0):
                if len(failed[host]) >= 2:
                    cache[url] = failed[host][0]
                    break
                try:
                    req = urllib.request.Request(url, headers={'User-Agent': 'data-refresh/1.0'})
                    cache[url] = urllib.request.urlopen(req, timeout=20).read()
                    break
                except Exception as err:
                    cache[url] = err
                    failed[host].append(err)
                    time.sleep(wait)
    if isinstance(cache[url], Exception):
        raise cache[url]
    return cache[url]


def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))


def table(url, inside=None):
    data = get(url)
    if inside:
        z = zipfile.ZipFile(io.BytesIO(data))
        data = z.read(next(n for n in z.namelist() if n.split('/')[-1] == inside))
    return rows(data)


def when(text):
    """'2026-03-31' as a decimal year."""
    p = [int(x) for x in text[:10].split('-')]
    d = datetime.date(*(p + [1] * (3 - len(p))))
    return round(d.year + (d - datetime.date(d.year, 1, 1)).days / 365.25, 3)


NOW = when(TODAY.isoformat())


def record(pairs):
    """Keep only the readings that beat everything before them."""
    out, top = [], -math.inf
    for d, v in sorted(pairs):
        if v > top and d <= TODAY.isoformat():
            top = v
            if out and out[-1][0] == when(d):
                out.pop()
            out.append([when(d), v])
    return out


# ---- Epoch AI
def benchmark(name, column, scale=100):
    return record((r['Release date'], float(r[column]) * scale)
                  for r in table(EPOCH + 'benchmark_data.zip', name) if r['Release date'] and r[column])


def eci_rows():
    return [r for r in table(EPOCH + 'eci_scores.csv') if r['date'] and r['eci'] and '2023-03-14' <= r['date'] <= TODAY.isoformat()]


def open_gap():
    data, out = eci_rows(), []
    for y in range(2023, TODAY.year + 1):
        for m in range(1, 13):
            d = f'{y}-{m:02d}-28'
            if d < '2023-07' or d[:7] > TODAY.isoformat()[:7]:
                continue
            d = min(d, TODAY.isoformat())
            free = [float(r['eci']) for r in data if r['date'] <= d and r['Accessibility group'] == 'Open weights']
            if free:
                out.append([when(d), max(float(r['eci']) for r in data if r['date'] <= d) - max(free)])
    return out


def is_unfinished(row):
    word = row['Incomplete'].strip().lower()
    if word not in ('', 'true', 'false'):
        raise ValueError(f'unknown value in Epoch\u2019s Incomplete column: {word[:20]}')
    return word == 'true'


def training():
    return [[d, v / 1e24] for d, v in record(
        (r['Publication date'], float(r['Training compute (FLOP)'])) for r in table(EPOCH + 'all_ai_models.csv')
        if r['Training compute (FLOP)'] and r['Publication date'] >= '2012' and len(r['Publication date']) >= 7)]


def chips():
    total, unfinished, makers = defaultdict(float), set(), defaultdict(set)
    for r in table(EPOCH + 'ai_chip_sales.zip', 'cumulative_timelines_by_designer.csv'):
        makers[r['End date']].add(r['Chip manufacturer'])
        if is_unfinished(r):
            unfinished.add(r['End date'])
        else:
            total[r['End date']] += float(r['Compute estimate in H100e (median)']) / 1e6
    done = [d for d in sorted(total) if d not in unfinished]
    if makers[done[-2]] - makers[done[-1]]:
        raise ValueError('a chip maker is missing from the latest quarter')
    return [[when(d), total[d]] for d in done]


def data_centres():
    sites = defaultdict(list)
    for r in table(EPOCH + 'data_centers/data_center_timelines.csv'):
        if r['Power (MW)']:
            sites[r['Data center']].append((r['Date'], float(r['Power (MW)'])))
    days = [f'{y}-{m:02d}-24' for y in range(2022, TODAY.year + 1) for m in (3, 6, 9, 12)]
    return [[when(d), sum(max((x for x in s if x[0] <= d), default=(0, 0))[1] for s in sites.values()) / 1000]
            for d in days if d <= TODAY.isoformat()]


def sales():
    """OpenAI and Anthropic's yearly sales pace, month by month. Between two reports we assume steady growth;
    after a company's last report we hold its figure."""
    firm = defaultdict(dict)
    for r in table(EPOCH + 'ai_companies_revenue_reports.csv'):
        if r['Company'] in ('OpenAI', 'Anthropic') and r['Annualized revenue (USD)'] and r['Scope'] == 'Full company':
            firm[r['Company']][when(r['Date'])] = float(r['Annualized revenue (USD)']) / 1e9
    if len(firm) != 2:
        raise ValueError('one of the two companies is missing')

    def pace(reports, x):
        before, after = max(d for d in reports if d <= x), min((d for d in reports if d > x), default=None)
        if after is None:
            return reports[before]
        return reports[before] * (reports[after] / reports[before]) ** ((x - before) / (after - before))

    months = [when(f'{y}-{m:02d}-28') for y in range(2023, TODAY.year + 1) for m in range(1, 13) if (y, m) < (TODAY.year, TODAY.month)]
    return [[x, sum(pace(f, x) for f in firm.values())] for x in months if all(min(f) <= x for f in firm.values())]


def freelance():
    """Epoch's dated scores, plus the test owners' own leaderboard, which gets new scores first but has no dates."""
    dated = [(r['Release date'], float(r['Score']) * 100) for r in table(EPOCH + 'benchmark_data.zip', 'rli_external.csv')
             if r['Release date'] and r['Score']]
    best = max(json.loads(get('https://dashboard.safe.ai/api/rli')), key=lambda r: r['rate'])
    if best['rate'] > max(v for _, v in dated) + .01:
        known = [r['Release date'] for r in table(EPOCH + 'benchmark_data.zip', 'arc_agi_2_external.csv')
                 if best['name'].lower() in r['Name'].lower() and r['Release date']]
        dated.append((min(known, default=TODAY.isoformat()), float(best['rate'])))
    return record(dated)


def papers():
    n = defaultdict(lambda: [0, 0])
    for r in table(EPOCH + 'ai_research_use_monthly.csv'):
        if r['source'] == 'arxiv' and not r['subfield']:
            n[r['period']][0] += int(r['examined'] or 0)
            n[r['period']][1] += int(r['acknowledged'] or 0)
    return [[mid(k), b / a * 100] for k, (a, b) in sorted(n.items()) if a > 500]


# ---- METR
# METR measures task length in occasional reports, not a feed. When a new report comes out, change this address and,
# if its chart data has a new name, that too. The older test ended in April 2026 and its figures can't be joined to these.
METR = 'https://metr.org/blog/2026-11-20-q4-2026-capability-update/'


def metr_rows():
    """Each model's task length in minutes, with METR's 95% range, from the data behind the report's main chart."""
    link = re.search(r'href="(/assets/[\w./-]+\.json)" download="headline-panel2\.json"', get(METR).decode())
    if not link:
        raise ValueError('METR\u2019s report no longer links its chart data')
    panel = json.loads(get('https://metr.org' + link[1]))['panels'][0]
    if panel['y']['unit'] != 'minutes' or not panel['y']['label'].startswith('50%'):
        raise ValueError('METR\u2019s chart data now measures something else')
    return next(t['rows'] for t in panel['tables'] if t['name'] == 'models')


def task_length():
    return record((r['released'], r['horizon_minutes'] / 60) for r in metr_rows())


# ---- other publishers
def world_bank(code):
    data = json.loads(get(f'https://api.worldbank.org/v2/country/WLD/indicator/{code}?format=json&per_page=200'))[1]
    return [[int(r['date']) + .5, r['value']] for r in reversed(data) if r['value'] is not None and int(r['date']) >= START]


def ember(source, column):
    data = table('https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_yearly_global.csv')
    return sorted([int(r['Year']) + .5, float(r[column])] for r in data
                  if r['Area'] == 'World' and r['Electricity source'] == source and r[column] and int(r['Year']) >= START)


def carbon():
    return [[int(r['year']) + .5, float(r['co2']) / 1000]
            for r in table('https://catalog.ourworldindata.org/emissions/owid_co2/owid_co2.csv')
            if r['country'] == 'World' and r['co2'] and int(r['year']) >= START]


def job_adverts():
    month = defaultdict(list)
    for r in table('https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/master/US/job_postings_by_sector_US.csv'):
        if r['display_name'] == 'Software Development' and r['variable'] == 'total postings':
            month[r['date'][:7]].append(float(r['indeed_job_postings_index']))
    return [[mid(k), statistics.mean(v)] for k, v in sorted(month.items())]


def us_deaths_75_84():
    """CDC death rate at 75 to 84 over the 12 months to each quarter, which evens out winters. Per 1,000 people."""
    data = json.loads(get('https://data.cdc.gov/resource/489q-934x.json?cause_of_death=All%20causes&rate_type=Crude'
                          '&time_period=12%20months%20ending%20with%20quarter&$limit=5000'))
    return sorted([round(int(r['year_and_quarter'][:4]) + (int(r['year_and_quarter'][-1]) - 1) / 4 + .12, 2),
                   float(r['rate_age_75_84']) / 100] for r in data if r.get('rate_age_75_84'))


def mid(d):
    return round(int(d[:4]) + (int(d[5:7]) - .5) / 12, 3)


def fred(code):
    out = []
    # FRED drops connections from Python's downloader but serves curl.
    done = subprocess.run(['curl', '-sSf', '-m', '40', '--retry', '2', 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=' + code], capture_output=True)
    if done.returncode:
        raise ValueError('FRED: ' + done.stderr.decode()[:150])
    for r in rows(done.stdout):
        d, v = list(r.values())[:2]
        if v not in ('', '.') and int(d[:4]) >= START:
            out.append([round(int(d[:4]) + (int(d[5:7]) - 1) / 12 + .12, 2), float(v)])
    return out


# ---- measures we work out from two sources, or that need a choice explained
def clean_per_person():
    """Ember's clean generation divided by the World Bank's population count."""
    people = {int(d): v for d, v in world_bank('SP.POP.TOTL')}
    return [[d, v * 1e9 / people[int(d)]] for d, v in ember('Clean', 'Generation (TWh)') if int(d) in people]


def chip_owners():
    """Share of the world's AI computing power by owner, for each finished quarter from 2024.

    Suspected smuggled chips are left out. Epoch counts all Chinese firms as one owner."""
    quarter, unfinished = defaultdict(lambda: defaultdict(float)), set()
    for r in table(EPOCH + 'ai_chip_owners_cumulative_by_designer.csv'):
        if is_unfinished(r):
            unfinished.add(r['End date'])
        elif 'smuggled' not in r['Owner']:
            quarter[r['End date']][r['Owner']] += float(r['Compute estimate in H100e (median)'])
    out = {}
    for d in sorted(quarter):
        if d >= '2024' and d not in unfinished:
            total = sum(quarter[d].values())
            out[d] = sorted(((v / total * 100, who) for who, v in quarter[d].items() if who != 'Other'), reverse=True)
    last, before = ({who for _, who in out[d]} for d in list(out)[:-3:-1])
    if before - last:
        raise ValueError('an owner is missing from the latest quarter')
    return out


def healthy_years():
    data = json.loads(get("https://ghoapi.azureedge.net/api/WHOSIS_000007?$filter=SpatialDim%20eq%20'GLOBAL'%20and%20Dim1%20eq%20'SEX_BTSX'"))
    return sorted([r['TimeDim'] + .5, r['NumericValue']] for r in data['value'] if r['TimeDim'] >= START)


def gap_rows():
    found = sorted((r['reporting_year'], r['pg'], r['estimate_type'])
                   for r in json.loads(get('https://api.worldbank.org/pip/v1/pip-grp?country=WLD&year=all&format=json')))
    if {kind for _, _, kind in found} - {'actual', 'nowcast', 'projection'}:
        raise ValueError('the World Bank uses a label for its estimates that we do not know')
    return found


# The World Bank's copy of ITU's figures runs a year behind, so ITU's newest is typed in here each November.
# Once the World Bank has a year, its copy is used and the typed figure is ignored.
# https://www.itu.int/itu-d/reports/statistics/2026/10/13/ff26-internet-use/
ITU = {2026: 76.0}


def online():
    copy = world_bank('IT.NET.USER.ZS')
    return copy + [[y + .5, v] for y, v in sorted(ITU.items()) if y + .5 > copy[-1][0]]


# key: (how to get it, lowest and highest sensible value)
MEASURES = {
    'eci': (lambda: record((r['date'], float(r['eci'])) for r in eci_rows()), 100, 400),
    'task': (task_length, 0, 1e5),
    'rli': (freelance, 0, 100),
    'fm': (lambda: benchmark('frontiermath_tiers_1_3_v2.csv', 'mean_score'), 0, 100),
    'arc2': (lambda: benchmark('arc_agi_2_external.csv', 'Score'), 0, 100),
    'chips': (chips, 0, 1e4), 'dcgw': (data_centres, 0, 1e3), 'rev': (sales, 0, 1e4), 'train': (training, 0, 1e7),
    'cleanpc': (clean_per_person, 500, 6000),
    'cleanshare': (lambda: ember('Clean', 'Share of generation (%)'), 20, 100),
    'solar': (lambda: ember('Solar', 'Generation (TWh)'), 0, 1e5),
    'elec': (lambda: world_bank('EG.ELC.ACCS.ZS'), 50, 100),
    'aiack': (papers, 0, 100),
    'prod': (lambda: fred('OPHNFB'), 50, 250), 'lab': (lambda: fred('PRS85006173'), 50, 150),
    'genai': (lambda: fred('RPSGENAIUSAGESHARELWWORK'), 0, 100),
    'soft': (job_adverts, 10, 500),
    'top1': (lambda: [[when(d), s[0][0]] for d, s in chip_owners().items()], 0, 100),
    'top5': (lambda: [[when(d), sum(v for v, _ in s[:5])] for d, s in chip_owners().items()], 0, 100),
    'opengap': (open_gap, 0, 200), 'online': (online, 0, 100), 'gap': (lambda: [[y + .5, v] for y, v, _ in gap_rows() if y >= START], 1, 10),
    'life': (lambda: world_bank('SP.DYN.LE00.IN'), 50, 100), 'hale': (healthy_years, 8, 30),
    'u5': (lambda: world_bank('SH.DYN.MORT'), 0, 120), 'pov': (lambda: world_bank('SI.POV.DDAY'), 0, 60),
    'old75': (us_deaths_75_84, 10, 100),
    'co2': (carbon, 10, 80), 'forest': (lambda: world_bank('AG.LND.FRST.ZS'), 20, 45),
    'grid': (lambda: ember('Total generation', 'Emissions intensity (gCO2e/kWh)'), 0, 1000),
    'pm': (lambda: world_bank('EN.ATM.PM25.MC.M3'), 0, 100),
}


RECORDS = {'eci', 'task', 'rli', 'fm', 'arc2', 'train'}  # best so far, so big jumps are normal
GROWS = {'chips', 'train'}  # running totals and records: these can't fall


def verify(key, new, old, low, high):
    """Raise if a fresh series can't be trusted."""
    if len(new) < 2:
        raise ValueError('too few readings')
    if any(b[0] < a[0] for a, b in zip(new, new[1:])):
        raise ValueError('dates out of order')
    bad = [v for _, v in new if not (isinstance(v, (int, float)) and math.isfinite(v) and low <= v <= high)]
    if bad:
        raise ValueError(f'value outside {low:g} to {high:g}: {bad[0]}')
    if new[-1][0] > NOW + 1:
        raise ValueError('a reading is dated in the future')
    if key in GROWS and any(b[1] < a[1] * .999 for a, b in zip(new, new[1:])):
        raise ValueError('a running total has fallen')
    steps = [abs(math.log(b[1] / a[1])) for a, b in zip(new, new[1:]) if a[1] > 0 and b[1] > 0]
    if key not in RECORDS and len(steps) >= 5 and steps[-1] > max(.05, 3 * max(steps[:-1])):
        raise ValueError(f'the newest reading jumped from {new[-2][1]:g} to {new[-1][1]:g}, far more than ever before')
    if old:
        if len(new) < .9 * len(old):
            raise ValueError(f'readings fell from {len(old)} to {len(new)}')
        if new[-1][0] < old[-1][0] - .06:
            raise ValueError('the latest readings have vanished')
        then = {round(a, 2): b for a, b in new}
        moved = [abs(then[round(a, 2)] / b - 1) for a, b in old if round(a, 2) in then and b]
        if len(moved) >= 3 and statistics.median(moved) > .1:
            raise ValueError('past figures moved by more than 10%, so the definition may have changed')


def save(path, text):
    part = path.with_suffix(path.suffix + '.part')
    part.write_text(text, encoding='utf-8')
    part.replace(path)


def pull(store, accept=()):
    """Refresh every measure in place. Returns the log of changed figures and the measures that failed.

    Measures named in accept skip the checks: for when a person has looked and the odd figure is real."""
    log, kept = [], []
    with ThreadPoolExecutor(6) as pool:
        jobs = {k: pool.submit(m[0]) for k, m in MEASURES.items()}
    for k, (_, low, high) in MEASURES.items():
        old = store.get(k, {})
        try:
            new = [[d, float('%.6g' % v)] for d, v in jobs[k].result()]
            if k not in accept:
                verify(k, new, old.get('points'), low, high)
        except Exception as err:
            if not old:
                raise SystemExit(f'{k}: the source failed and there are no earlier figures to fall back on. {err}')
            old['error'] = f'{type(err).__name__}: {err}'[:200]
            kept.append(k)
            print(f'  kept   {k:10} {old["error"]}')
            continue
        was = {a: b for a, b in old.get('points', [])}
        log += [[TODAY.isoformat(), k, d, was.get(d, ''), v, 'Revised' if d in was else 'New'] for d, v in new if was and was.get(d) != v]
        store[k] = {'points': new, 'pulled': TODAY.isoformat()}
    meta = store.setdefault('_', {})
    # A run where most sources failed is not a refresh, so the page keeps its older date.
    if 'fetched' not in meta or len(kept) < len(MEASURES) / 2:
        meta['refreshed'], meta['fetched'] = TODAY.isoformat(), STARTED.isoformat(timespec='seconds')
    # These two describe the figures above, so they move only when those figures do.
    if 'top1' not in kept:
        meta['owners'] = [[when(d), s[0][1]] for d, s in chip_owners().items()]
    if 'gap' not in kept:
        surveyed = max(y for y, _, kind in gap_rows() if kind == 'actual')
        meta['nowcast'] = min((y for y, _, _ in gap_rows() if y > surveyed), default=9999)
    if 'task' not in kept:
        best = max(metr_rows(), key=lambda r: r['horizon_minutes'])
        meta['task'] = {'low': best['horizon_minutes_low_95'] / 60, 'high': best['horizon_minutes_high_95'] / 60, 'report': METR.split('/')[-2][:10]}
    if 'online' not in kept:
        last = int(store['online']['points'][-1][0])
        meta['typed'] = last if last > int(world_bank('IT.NET.USER.ZS')[-1][0]) else 0
    return log, kept


def main():
    DATA.mkdir(exist_ok=True)
    f = DATA / 'foothills.json'
    store = json.loads(f.read_text()) if f.exists() else {}
    store = {k: v for k, v in store.items() if k == '_' or k in MEASURES}  # drop measures we no longer show
    accept = [k for a in sys.argv[1:] if a.startswith('--accept=') for k in a[9:].split(',') if k]
    if set(accept) - set(MEASURES):
        raise SystemExit('unknown measure in --accept')
    log, kept = pull(store, accept)
    save(f, json.dumps(store, separators=(',', ':')))
    c = DATA / 'changes.csv'
    fresh = not c.exists()
    with c.open('a', newline='') as o:
        w = csv.writer(o)
        if fresh:
            w.writerow(['Seen on', 'Measure', 'Date', 'Was', 'Now', 'What happened'])
        w.writerows(log)
    print(f'{len(MEASURES) - len(kept)} of {len(MEASURES)} measures refreshed; {len(log)} figures changed; kept: {", ".join(kept) or "none"}')
    return 2 if kept else 0


if __name__ == '__main__':
    raise SystemExit(main())
