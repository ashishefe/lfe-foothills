# Foothills

What does the run-up to AGI look like? A page that follows it in 32 measures, in seven groups: what AI can do, what feeds it, energy, work and research, who holds it, human life, and the planet. Each group has one headline and says what would change our mind.

It is an experiment on [Learn For Everybody](https://lfe.econforeverybody.com/experiments/).

## Run it

You need Python 3.10 or later and curl. There is nothing to install.

```
python3 scripts/fetch_data.py    # fetch every figure, about 10 seconds
python3 scripts/build_page.py    # build the page
python3 -m http.server -d site   # then open localhost:8000/experiments/foothills/
```

The menu links lead to the rest of the LFE site, so they only work there.

## How it works

`scripts/fetch_data.py` gets each measure from its publisher and writes `data/foothills.json`. It checks every series before keeping it: sensible range, dates in order, no vanished readings, no wholesale change in past figures. If a check fails, the last good figures stay and the page says so. If you have looked and the odd figure is real, let it in with `--accept=pov` (use the measure's short name). `data/changes.csv` logs every figure added or revised.

`scripts/build_page.py` puts the figures into `scripts/page.html` and writes `site/experiments/foothills/index.html`. `foothills.js` draws the charts and fills in the figures inside the headlines. The words around those figures do not change by themselves. So the build tests each headline against the data and prints:

- `REWRITE` when the words may no longer be true. The page marks that headline as under review.
- `MIND` when the test that would change our mind has been met.

The reading list beside the title is chosen by a person, not a script. To change it, edit the list in `scripts/page.html`.

`scripts/yardstick.py` works out the life-expectancy sums under Human life from the CDC's 2024 US life table. They are typed into `foothills.js`, so rerun it when a new table comes out.

`.github/workflows/refresh.yml` does the fetch and the build every Monday, and keeps the result as a download. It publishes nothing.

## Where the data comes from

The page has the full table: every source, what we take, its latest date and its terms. The data stays with its publishers, so this repository holds the code that fetches it, not copies. The one exception is `scripts/us-life-table-2024.csv`, from the CDC's [National Vital Statistics Reports 75-05](https://www.cdc.gov/nchs/data/nvsr/nvsr75/nvsr75-05.pdf), which is in the public domain.

Four to watch if you reuse this:

- **ITU** (people online): its data is CC BY-NC-SA 3.0 IGO, so not for commercial use.
- **ARC Prize** and the **Remote Labor Index**: we found no open licence for the scores, which come mostly from Epoch AI's copies. ARC Prize's site terms allow personal, non-commercial use. Ask them before you republish the full series.
- **METR** (task length): we found no licence for the figures in its November 2026 report, so we quote them with credit.
- **WHO** (healthy years at 60): its terms allow public health use, with credit.

## Do better

- **Outside testing of AI.** Nobody we found counts how many new AI systems outsiders test before release. A careful hand count would be new.
- **Work beyond the US.** Four of the five work measures are American.
- **Task length.** METR publishes it in occasional reports, so someone has to point `METR` in `scripts/fetch_data.py` at each new one. Find a feed.
- **People online.** The latest ITU figure is typed in each November, until the World Bank's copy catches up. Find a feed.
- **WHO's data service** is marked for closure. Move the healthy-years figure to its replacement.
- **Uncertainty.** Several figures are estimates with wide ranges, and the charts do not show them.

## What we got wrong

See [WHAT-WE-GOT-WRONG.md](WHAT-WE-GOT-WRONG.md).

## How this was made

Ashish Kulkarni asked the questions, set the target and made the decisions. Claude, which Anthropic makes, wrote the code and drafted the words. Independent AI reviewers who had not built the page then checked the figures against the sources and read the code. Some measures cover Anthropic itself.

The page borrows from the [Singularity Index](https://singularity-index.org/) by Will DePue: its plain design, the date that moves across every chart at once, and its list of measures. We used its ideas, not its files or text. The US death-rate chart and the life-expectancy sums follow [Bruce L. Lambert](https://x.com/bruce_lambert/status/2136116345775219124).

## Licence

Code: MIT, see [LICENSE](LICENSE). Words: CC BY 4.0, see [LICENSE-TEXT.md](LICENSE-TEXT.md). Data: its publishers' own terms.
