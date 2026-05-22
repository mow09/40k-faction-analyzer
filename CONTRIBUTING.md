# Contributing to Warhammer 40k Faction Analyzer

Thank you for your interest in contributing! This project is open to contributions from the Warhammer 40k community.

## How to Contribute

### Reporting Bugs

If you find a bug, please open an issue on GitHub with:
- A clear description of the problem
- Steps to reproduce the issue
- Expected behavior vs actual behavior
- Screenshots if applicable

### Suggesting Features

Have an idea for improvement? Please:
- Check existing issues first to avoid duplicates
- Describe the feature and why it would be useful
- Consider if you can implement it yourself

### Adding Faction Data

To add or update faction data:

1. Edit the appropriate JSON file in the `data/` directory:
   - `factions.json` - Core data (10 fields)
   - `factions_extended.json` - Extended data (23 fields)
   - `factions_exhaustive.json` - Exhaustive data (40+ fields)

2. Ensure all required fields are present
   - Core: name, melee, ranged, mobility, durability, horde_elite, psychic, complexity, style, archetype
   - Extended: adds lore, hobby, and narrative fields
   - Exhaustive: adds detailed unit and character information

3. Values should be:
   - Numeric stats: 0-10 scale
   - Strings: descriptive text
   - Lists: where applicable (e.g., key_characters, unit_types)

4. Test the changes locally:
   ```bash
   uv run streamlit run app.py
   ```

5. Submit a pull request with a clear description of your changes

### Code Contributions

If you want to contribute code:

1. Fork the repository
2. Create a branch for your feature:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Development Setup

1. Clone your fork:
   ```bash
   git clone https://github.com/your-username/40k-faction-analyzer.git
   cd 40k-faction-analyzer
   ```

2. Install dependencies:
   ```bash
   uv sync
   ```

3. Run the app:
   ```bash
   uv run streamlit run app.py
   ```

## Coding Style

- Follow PEP 8 guidelines
- Use descriptive variable and function names
- Add comments for complex logic
- Keep functions focused and modular

## Data Guidelines

When adding faction data:

- Be objective and balanced
- Base ratings on current 10th edition rules
- Consider tournament performance and community consensus
- Avoid personal bias toward specific factions
- Include sources if referencing specific meta analysis

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Questions?

Feel free to open an issue for any questions about contributing!
