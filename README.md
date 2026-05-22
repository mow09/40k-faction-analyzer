# Warhammer 40k Faction Analyzer

[![GitHub](https://img.shields.io/badge/GitHub-mow09%2F40k--faction--analyzer-blue?logo=github)](https://github.com/mow09/40k-faction-analyzer)

A modular Streamlit dashboard for comparing and analyzing Warhammer 40k faction statistics.

## Features

- **Single Faction Analysis**: View detailed stats and radar charts for individual factions
- **Multi-Faction Comparison**: Compare up to 8 factions with overlayed radar charts
- **All Factions Overview**: Heatmap showing all factions vs all stats
- **Stat Relationships**: Parallel plots and scatter plots to explore stat correlations
- **Stat Distributions**: Box plots, rankings, and histograms
- **Background Info**: Lore, hobby, and narrative information
- **Multiple Data Sources**: Support for core, extended, and exhaustive faction datasets
- **Dark Theme**: Custom dark UI optimized for the 40k aesthetic

## Setup

1. Ensure uv is installed and in your PATH:
   ```bash
   source $HOME/.local/bin/env
   ```

2. Install dependencies:
   ```bash
   uv sync
   ```

3. Run the app:
   ```bash
   uv run streamlit run app.py
   ```

## Project Structure

```
dashboard-py/
├── data/
│   ├── factions.json              # Core faction data (10 fields per faction)
│   ├── factions_extended.json     # Extended data (23 fields per faction)
│   └── factions_exhaustive.json   # Exhaustive data (40+ fields per faction)
├── src/
│   ├── __init__.py
│   ├── data_loader.py             # Load and validate faction data
│   ├── filters.py                 # Search and filter logic
│   └── visualizations.py          # Radar charts, heatmaps, scatter plots, etc.
├── app.py                         # Main Streamlit app
├── pyproject.toml                # uv dependencies
└── README.md                      # This file
```

## Adding/Updating Faction Data

Edit `data/factions.json` to add or update factions. Each faction must have:

- `name`: Faction name
- `melee`: Melee capability (0-10)
- `ranged`: Ranged capability (0-10)
- `mobility`: Mobility (0-10)
- `durability`: Durability (0-10)
- `horde_elite`: Horde scale (0=super elite, 10=horde)
- `psychic`: Psychic power (0-10)
- `complexity`: Complexity level (0-10)
- `style`: Brief description
- `archetype`: Archetype category

The data is validated automatically on load using Pydantic.
