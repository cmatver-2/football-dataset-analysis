# FIFA Players Data Analysis

A data analysis and visualization mini-project exploring a Kaggle dataset of
17,954 FIFA players across 51 attributes — ratings, physical stats, skills,
nationality, and market value. Built with Python (pandas, matplotlib, seaborn).

Along the way, the analysis uncovered a real data-quality bug in the source
file: ~25% of `height_cm` values were physically impossible (real players
listed at 152cm), which were flagged and excluded rather than silently
plotted. See [Data Quality Note](#data-quality-note) below.

## Contents

- `fifa_analysis.py` — the full analysis script (loads data, cleans it,
  generates 9 charts + a summary statistics table)
- `requirements.txt` — Python dependencies
- `charts/` — sample output visualizations (committed so they render on GitHub)
- `summary_statistics.csv` — descriptive statistics for key numeric columns

## Getting the data

This repo does not include the raw CSV, since the dataset's license
restricts it to educational/research use without redistribution rights.

1. Download `fifa_players.csv` from Kaggle (search "FIFA Players Data" /
   "Football Players Data" — scraped from SoFIFA).
2. Place it in this repo's root folder (same level as `fifa_analysis.py`).

## Running it

```bash
pip install -r requirements.txt
python fifa_analysis.py
```

This generates a `charts/` folder with 9 PNGs and a `summary_statistics.csv`
file, both written next to the script.

## Key findings

- **Career arc**: overall rating climbs steeply through a player's early-to-mid
  20s, plateaus from ~27–34, then declines — closely matching real-world
  understanding of a footballer's physical peak.
- **Potential vs. rating**: young players sit well above the "potential = rating"
  line (room to grow); players over ~30 sit almost exactly on it.
- **Position shapes physique and skill**: goalkeepers are tallest/heaviest,
  midfielders are smallest; forwards lead in finishing and speed, defenders in
  tackling, midfielders in passing and stamina.
- **Skill clustering**: defensive attributes (marking, tackling, interceptions)
  and pace attributes (acceleration, sprint speed, agility) each form tight
  correlated clusters. Strength correlates *negatively* with pace/agility.
- **Right-footed dominance**: ~77% of players are right-footed.

## Data quality note

Roughly 25% of rows had `height_cm` values under 160cm — including real
professional players (e.g. Mbappé, Dybala) listed at 152–155cm, which is
physically impossible for an adult athlete. The exact values matched precise
feet/inches-to-cm conversions (152.40cm = 5'0", 154.94cm = 5'1"), suggesting a
placeholder/default-value bug upstream in the source file rather than genuine
measurements. These rows were flagged and excluded from height-based analysis
instead of being corrected with a guess.

## Sample visualizations

**Age vs. Overall Rating**
![Age vs Rating](charts/03_age_vs_rating.png)

**Skill Attribute Correlation Heatmap**
![Correlation Heatmap](charts/06_skill_correlation_heatmap.png)

**Height & Weight by Position**
![Height and Weight by Position](charts/05_height_weight_by_position.png)

**Rating vs. Potential, colored by Age**
![Rating vs Potential](charts/04_rating_vs_potential.png)

See the `charts/` folder for the full set of 9 visualizations, including
distributions, top players/nationalities, and skill breakdowns by position.

## License / Attribution

Player data sourced from Kaggle, originally scraped from SoFIFA.com, for
educational/research use only. This repository's code (`fifa_analysis.py`)
is free to use and adapt.
