"""The "how big a leap" yardstick shown under Human life.

    python3 yardstick.py

Reads the CDC's 2024 US life table (us-life-table-2024.csv: chance of dying within a year at each age)
and prints the figures quoted on the page. Standard library only. The question and the slowed-ageing
approach are Bruce L. Lambert's: https://x.com/bruce_lambert/status/2136116345775219124
"""
import csv, math, pathlib

with (pathlib.Path(__file__).parent / 'us-life-table-2024.csv').open() as f:
    risk = [float(r['Chance of dying within a year']) for r in csv.DictReader(f)]
rate = [-math.log(1 - q) for q in risk]

# The table stops at 99. Past that, carry on the steady rise seen from 80 to 99.
ages = [a + .5 for a in range(80, 100)]
logs = [math.log(r) for r in rate[80:100]]
ma, ml = sum(ages) / 20, sum(logs) / 20
rise = sum((a - ma) * (y - ml) for a, y in zip(ages, logs)) / sum((a - ma) ** 2 for a in ages)


def death_rate(age):
    return rate[int(age)] if age < 100 else math.exp(ml + rise * (min(age, 300) - ma))


def life_expectancy(rate_at, step=.05):
    """Area under the survival curve."""
    alive, years = 1.0, 0.0
    for i in range(int(400 / step)):
        after = alive * math.exp(-rate_at((i + .5) * step) * step)
        years += (alive + after) / 2 * step
        alive = after
    return years


def slowed(k):
    """Ageing slowed evenly: at age x, the death rate that people of x / k have now."""
    return lambda age: death_rate(age / k)


if __name__ == '__main__':
    print('Now:', round(life_expectancy(death_rate), 1))
    print('Every death rate halved:', round(life_expectancy(lambda a: death_rate(a) / 2), 1))
    low, high = 1, 4
    for _ in range(30):
        k = (low + high) / 2
        low, high = (k, high) if life_expectancy(slowed(k)) < 152 else (low, k)
    now, then = (1 - math.exp(-f(85.5)) for f in (death_rate, slowed(k)))
    print(f'For 152: ageing {k:.2f} times slower, risk of dying at 85 down {(1 - then / now) * 100:.1f}%')
