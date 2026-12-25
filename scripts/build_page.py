#!/usr/bin/env python3
"""Build the Foothills page from data/foothills.json.

    python3 scripts/build_page.py

Fills scripts/page.html and writes site/experiments/foothills/index.html. Standard library only.
Prints REWRITE when the words of a headline may no longer be true, and MIND when the test that would
change our mind about it is met. The page flags both. A person decides on new wording.
"""
import datetime, html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / 'site' / 'experiments' / 'foothills' / 'index.html'

CC4 = '<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>'
# (publisher, link, what we take, terms, {measure: (short name, how its dates read)})
# Dates: y = year, q = quarter, m = month.
SOURCES = [
    ('Epoch AI', 'https://epoch.ai/data', 'Ability index, FrontierMath scores (OpenAI commissioned that test and has seen most of its problems), chips and their owners, data centres, company sales, training runs, AI use in papers', CC4 + '. Credit Epoch AI',
     {'eci': ('Ability index', 'm'), 'chips': ('Chips', 'm'), 'top1': ('Chip owners', 'm'), 'rev': ('Company sales', 'm'), 'aiack': ('Papers', 'm')}),
    ('METR', 'https://metr.org/blog/2026-11-20-q4-2026-capability-update/', 'Longest software task AI can finish, on its two test sets combined, from its report of November 2026', 'No licence stated for these figures. Quoted with credit: Kinniment and others, 2026',
     {'task': ('Task length', 'm')}),
    ('ARC Prize', 'https://arcprize.org/leaderboard', 'Best ARC-AGI-2 score. We take it from Epoch AI’s copy', '<a href="https://arcprize.org/terms">Site terms</a>: personal, non-commercial use. Quoted with credit',
     {'arc2': ('Best score', 'm')}),
    ('Center for AI Safety and Scale AI', 'https://www.remotelabor.ai/', 'Best Remote Labor Index score, from its own leaderboard; earlier scores from Epoch AI’s copy', 'No licence stated for the scores. Quoted with credit: <a href="https://arxiv.org/abs/2510.26787">Mazeika and others, 2025</a>',
     {'rli': ('Best score', 'm')}),
    ('Ember', 'https://ember-energy.org/data/yearly-electricity-data/', 'Clean electricity, solar, carbon in electricity. We divide by the World Bank’s population count for the figure per person', CC4,
     {'cleanshare': ('Electricity', 'y')}),
    ('World Bank', 'https://data.worldbank.org/', 'Life expectancy, child deaths, extreme poverty, access to electricity, forest (from the FAO), fine particles (from the Global Burden of Disease study), people online (from the ITU), population', CC4,
     {'life': ('Life expectancy', 'y'), 'u5': ('Child deaths', 'y'), 'pov': ('Poverty', 'y'), 'elec': ('Electricity access', 'y'), 'forest': ('Forest', 'y'), 'pm': ('Fine particles', 'y')}),
    ('World Bank Poverty and Inequality Platform', 'https://pip.worldbank.org/', 'Prosperity Gap', CC4,
     {'gap': ('Prosperity Gap, partly projected', 'y')}),
    ('International Telecommunication Union', 'https://www.itu.int/itu-d/reports/statistics/2026/10/13/ff26-internet-use/', 'The latest figure for people online, typed in from its yearly report', 'Report: all rights reserved, one figure quoted. <a href="https://datahub.itu.int/about">Its data hub</a>: CC BY-NC-SA 3.0 IGO, so not for commercial use',
     {'online': ('People online', 'y')}),
    ('World Health Organization', 'https://www.who.int/data/gho/data/indicators/indicator-details/GHO/healthy-life-expectancy-(hale)-at-age-60-(years)', 'Healthy years left at 60', '<a href="https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions">WHO data terms</a>: public health use, with credit',
     {'hale': ('Healthy years', 'y')}),
    ('US Centers for Disease Control and Prevention', 'https://data.cdc.gov/d/489q-934x', 'US death rates at 75 to 84, provisional; the 2024 US life table', 'Public domain',
     {'old75': ('Death rate, 12 months to', 'q')}),
    ('US Bureau of Labor Statistics, via FRED', 'https://fred.stlouisfed.org/series/OPHNFB', 'Output per hour; <a href="https://fred.stlouisfed.org/series/PRS85006173">share of output paid to workers</a>', 'Public domain',
     {'prod': ('Output per hour', 'q'), 'lab': ('Workers’ share', 'q')}),
    ('Real-Time Population Survey, via FRED', 'https://fred.stlouisfed.org/series/RPSGENAIUSAGESHARELWWORK', 'US workers using generative AI: Bick, Blandin and Deming, “Generative Artificial Intelligence, Use Last Week for Work: Employed Adults”', 'Copyrighted, credit required',
     {'genai': ('Survey', 'q')}),
    ('Indeed Hiring Lab', 'https://github.com/hiring-lab/job_postings_tracker', 'US job adverts for software developers', CC4,
     {'soft': ('Adverts', 'm')}),
    ('Global Carbon Budget, via Our World in Data', 'https://ourworldindata.org/datasets/emissions/owid-co2', 'Carbon dioxide from fossil fuels and cement', 'CC BY 4.0',
     {'co2': ('Emissions', 'y')}),
]


# ---- does each headline still fit the figures?
def value(s, x):
    got = [v for d, v in s if d <= x + 1e-6]
    return got[-1] if got else None


# Records (best score so far) are compared from today, so a record that stops moving stops counting as growth.
# METR reports only now and then, so its last reading stands for itself until the next report. foothills.js uses the same rule.
RECORDS = {'eci', 'rli', 'fm', 'arc2', 'train'}


def pair(S, k):
    """The latest reading and the one a year earlier."""
    s = S[k]
    if k in RECORDS:
        return s[-1][1], value(s, max(NOW, s[-1][0]) - 1)
    return s[-1][1], value(s, s[-1][0] - (1 if k == 'task' else .97))


def quick(s, up):
    """Past its pre-pandemic level, and improving at twice its 2009 to 2019 pace?"""
    old = [x for x in s if 2009 < x[0] < 2020]
    usual = (old[-1][1] - old[0][1]) / (old[-1][0] - old[0][0])
    pace = (s[-1][1] - s[-2][1]) / (s[-1][0] - s[-2][0])
    past = s[-1][1] > old[-1][1] if up else s[-1][1] < old[-1][1]
    return past and (pace > 0) == up and abs(pace) >= 2 * abs(usual)


def judge(S, owners):
    """Per group: facts the headline rests on, and whether its 'change our mind' test is met."""
    up = lambda k: pair(S, k)[0] > pair(S, k)[1]
    down = lambda k: pair(S, k)[0] < pair(S, k)[1]
    ratio = lambda k: pair(S, k)[0] / pair(S, k)[1]
    c = S['cleanpc']
    latest = int(c[-1][0])
    five = ((c[-1][1] / value(c, c[-1][0] - 5)) ** .2 - 1) * 100
    need = ((4000 / c[-1][1]) ** (1 / (2035 - latest)) - 1) * 100
    facts = {
        'ability': {'every test is up on a year ago': all(up(k) for k in ('eci', 'rli', 'fm', 'arc2', 'task')),
                    'maths and puzzles are both near 100%': S['fm'][-1][1] >= 90 and S['arc2'][-1][1] >= 90,
                    'freelance projects are well behind them': S['rli'][-1][1] < 70},
        'inputs': {'computing power and sales grew by at least half in a year': ratio('chips') >= 1.5 and ratio('rev') >= 1.5,
                   'data centres and training runs grew': up('dcgw') and up('train')},
        'energy': {'the target needs nearly twice the recent pace': 1.6 <= need / five < 2,
                   'solar is the fastest riser': ratio('solar') > max(ratio(k) for k in ('cleanpc', 'cleanshare', 'elec')),
                   'all four measures grew': all(up(k) for k in ('cleanpc', 'cleanshare', 'solar', 'elec'))},
        'work': {'papers using AI are up and use at work is down': up('aiack') and down('genai'),
                 'use at work is below an earlier peak': S['genai'][-1][1] < max(v for _, v in S['genai']),
                 'output per hour is up, the workers\u2019 share is down': up('prod') and down('lab'),
                 'software adverts are up on a year ago': up('soft')},
        'holders': {'the largest owner\u2019s share is up on a year ago': up('top1'),
                    'the largest owner is the same as a year ago': owners[-1][1] == value(owners, owners[-1][0] - .97),
                    'the five largest owners\u2019 share is up on a year ago': up('top5'),
                    'the lead over free AI is up': up('opengap'),
                    'people online are up and the Prosperity Gap is down': up('online') and down('gap')},
        'life': {'life expectancy is up': up('life'),
                 'child deaths, poverty and US deaths at 75 to 84 are down': all(down(k) for k in ('u5', 'pov', 'old75')),
                 'healthy years are up but below 2019': up('hale') and S['hale'][-1][1] < value(S['hale'], 2019.5),
                 'the data stops before 2026': max(S[k][-1][0] for k in ('life', 'hale', 'u5', 'pov', 'old75')) < 2026},
        'planet': {'emissions are at a record': S['co2'][-1][1] >= max(v for _, v in S['co2']),
                   'forest is shrinking': down('forest'),
                   'electricity is cleaner': down('grid'),
                   'air is slightly worse than a year before, better than 2005': up('pm') and S['pm'][-1][1] < S['pm'][0][1]},
    }
    mind = {
        'ability': S['eci'][-1][0] < NOW - .5,
        'inputs': ratio('chips') < 1.5,
        'energy': ratio('cleanpc') >= 1.09,
        'work': up('aiack') and up('prod') and down('lab') and up('genai') and down('soft'),
        'holders': S['top1'][-1][1] < 20,
        'life': any(quick(S[k], good) for k, good in (('life', True), ('hale', True), ('u5', False), ('pov', False))),
        'planet': S['co2'][-1][1] < S['co2'][-2][1] < S['co2'][-3][1],
    }
    return {g: {'broken': [f for f, ok in facts[g].items() if not ok], 'met': mind[g]} for g in facts}


def when(x, kind):
    """A decimal year as words."""
    year, part = int(x), x % 1
    if kind == 'y':
        return str(year)
    if kind == 'q':
        return f'Q{int(part * 4) + 1} {year}'
    return (datetime.date(year, 1, 1) + datetime.timedelta(round(part * 365.25))).strftime('%B %Y')


def source_rows(S):
    for name, link, what, terms, latest in SOURCES:
        dates = '; '.join(f'{label}: {when(S[k][-1][0], kind)}' for k, (label, kind) in latest.items())
        yield f'<tr><td><a href="{html.escape(link)}">{html.escape(name)}</a></td><td>{what}</td><td>{dates}</td><td>{terms}</td></tr>'


def main():
    global NOW
    store = json.loads((ROOT / 'data' / 'foothills.json').read_text())
    meta = store.pop('_')
    today = datetime.date.fromisoformat(meta['refreshed'])
    NOW = today.year + (today - datetime.date(today.year, 1, 1)).days / 365.25
    S = {k: v['points'] for k, v in store.items()}
    state = {k: {'on': v['pulled'], 'failed': 'error' in v} for k, v in store.items()}
    verdict = judge(S, meta['owners'])
    data = json.dumps({'S': S, 'state': state, 'verdict': {g: {'broken': bool(v['broken']), 'met': v['met']} for g, v in verdict.items()},
                       'refreshed': meta['refreshed'], 'owner': meta['owners'][-1][1], 'nowcast': meta['nowcast'], 'typed': meta['typed'], 'task': meta['task']}, separators=(',', ':')).replace('<', '\\u003c')
    fetched = datetime.datetime.fromisoformat(meta['fetched'])
    c, people = S['cleanpc'], S['online'][-1]
    fill = {
        'since': str(int(c[-1][0]) - 5),
        'updated': f'{today.day} {today:%b %Y}', 'fetched': f'{fetched:%Y-%m-%d %H:%M:%S}', 'iso': meta['fetched'], 'data': data,
        'sources': '\n'.join('          ' + r for r in source_rows(S)),
        'typed': 'Three things are typed in by hand: the latest figure for people online, our 2035 target, and the life-expectancy sums under Human life.',
    }
    page = (ROOT / 'scripts' / 'page.html').read_text(encoding='utf-8')
    for k, v in fill.items():
        if '{{' + k + '}}' not in page:
            raise SystemExit(f'page.html has lost its {k} marker')
        page = page.replace('{{' + k + '}}', v)
    part = PAGE.with_suffix('.part')
    part.write_text(page, encoding='utf-8')
    part.replace(PAGE)
    print(f'Built {PAGE.relative_to(ROOT)}, {len(page):,} characters')
    if people[0] < NOW - 1.1:
        print('TYPE IN: ITU has probably published a newer figure for people online')
    for g, v in verdict.items():
        for f in v['broken']:
            print(f'REWRITE {g}: no longer true that {f}')
        if v['met']:
            print(f'MIND {g}: the test that would change our mind is met. Reread the line at the top of the page too')


if __name__ == '__main__':
    main()
