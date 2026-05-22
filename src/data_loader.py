from pydantic import BaseModel, Field, field_validator, ValidationError
from typing import List, Optional, Union, Dict
import json
from pathlib import Path
import streamlit as st


class Faction(BaseModel):
    name: str
    melee: int = Field(ge=0, le=10)
    ranged: int = Field(ge=0, le=10)
    mobility: int = Field(ge=0, le=10)
    durability: int = Field(ge=0, le=10)
    horde_elite: int = Field(ge=0, le=10)
    psychic: int = Field(ge=0, le=10)
    complexity: int = Field(ge=0, le=10)
    style: str
    archetype: str
    faction_group: str
    
    model_config = {"extra": "ignore"}


class FactionExtended(Faction):
    army_rule: Optional[str] = None
    army_rule_description: Optional[str] = None
    cost_gbp: Optional[int] = None
    painting_difficulty: Optional[int] = Field(default=None, ge=0, le=10)
    model_count_category: Optional[str] = None
    civilization_theme: Optional[str] = None
    morality: Optional[str] = None
    power_fantasy: Optional[str] = None
    current_tier: Optional[str] = None
    popularity_rank: Optional[int] = None
    aggression: Optional[int] = Field(default=None, ge=0, le=10)
    objective_control: Optional[int] = Field(default=None, ge=0, le=10)
    skill_ceiling: Optional[int] = Field(default=None, ge=0, le=10)
    
    model_config = {"extra": "ignore"}


class FactionExhaustive(FactionExtended):
    honest_tricksy: Optional[int] = Field(default=None, ge=0, le=10)
    flexible_specialized: Optional[int] = Field(default=None, ge=0, le=10)
    attrition_burst: Optional[int] = Field(default=None, ge=0, le=10)
    engagement_preference: Optional[str] = None
    damage_pattern: Optional[str] = None
    unit_diversity: Optional[str] = None
    character_reliance: Optional[str] = None
    win_condition: Optional[str] = None
    win_rate: Optional[int] = Field(default=None, ge=0, le=100)
    over_representation: Optional[float] = None
    assembly_difficulty: Optional[int] = Field(default=None, ge=0, le=10)
    conversion_potential: Optional[str] = None
    centerpiece_models: Optional[str] = None
    emotional_identity: Optional[str] = None
    battlefield_feel: Optional[str] = None
    key_characters: Optional[List[str]] = None
    unit_types: Optional[List[str]] = None
    starter_composition: Optional[str] = None
    
    model_config = {"extra": "ignore"}


def load_factions(data_path: Path = Path(__file__).parent.parent / "data" / "factions.json") -> List[Faction]:
    """Load and validate faction data from JSON file."""
    with open(data_path, "r") as f:
        data = json.load(f)
    
    factions = [Faction(**faction) for faction in data]
    return factions


def load_factions_extended(data_path: Path = Path(__file__).parent.parent / "data" / "factions_extended.json") -> List[FactionExtended]:
    """Load and validate extended faction data from JSON file."""
    with open(data_path, "r") as f:
        data = json.load(f)
    
    factions = [FactionExtended(**faction) for faction in data]
    return factions


def load_factions_exhaustive(data_path: Path = Path(__file__).parent.parent / "data" / "factions_exhaustive.json") -> List[FactionExhaustive]:
    """Load and validate exhaustive faction data from JSON file."""
    with open(data_path, "r") as f:
        data = json.load(f)
    
    factions = [FactionExhaustive(**faction) for faction in data]
    return factions


def get_archetypes(factions: List[Faction]) -> List[str]:
    """Get unique archetypes from faction list."""
    return sorted(set(f.archetype for f in factions))


def get_complexity_levels() -> List[str]:
    """Get complexity level categories."""
    return ["Low", "Medium", "High", "Extreme"]


def get_numeric_fields(faction: Union[Faction, FactionExtended, FactionExhaustive]) -> List[str]:
    """Get all numeric field names from a faction object, excluding non-combat stats."""
    # Non-combat stats to exclude from visualizations
    exclude_fields = {"name", "style", "archetype", "faction_group", "army_rule", "army_rule_description",
                      "model_count_category", "civilization_theme", "morality", "power_fantasy", "current_tier",
                      "engagement_preference", "damage_pattern", "unit_diversity", "character_reliance",
                      "win_condition", "conversion_potential", "centerpiece_models", "emotional_identity",
                      "battlefield_feel", "cost_gbp", "popularity_rank", "over_representation"}
    
    numeric_fields = []
    for field_name, field_value in faction.model_dump().items():
        if field_name in exclude_fields:
            continue
        if field_value is not None and isinstance(field_value, (int, float)):
            numeric_fields.append(field_name)
    
    return numeric_fields


def get_available_data_files(data_dir: Path = Path(__file__).parent.parent / "data") -> Dict[str, str]:
    """Get available faction data JSON files in the data directory.
    
    Returns a dict mapping display names to file paths.
    Files that cannot be loaded are marked with "(could not load)".
    """
    if not data_dir.exists():
        return {}
    
    data_files = {}
    for file_path in data_dir.glob("*.json"):
        # Skip README files, units.json, starter_guide.json, and quotes.json (different structures)
        if file_path.name.lower().startswith("readme") or file_path.name == "units.json" or file_path.name == "starter_guide.json" or file_path.name == "quotes.json":
            continue
        
        # Try to load the file to verify it's valid
        try:
            with open(file_path, "r") as f:
                data = json.load(f)
            
            # Skip if data is not a list (e.g., units.json has a different structure)
            if not isinstance(data, list):
                display_name = file_path.stem.replace("_", " ").title() + " (could not load)"
                data_files[display_name] = str(file_path)
                continue
            
            # Try to validate with each model
            can_load = False
            for model_class in [FactionExhaustive, FactionExtended, Faction]:
                try:
                    [model_class(**faction) for faction in data]
                    can_load = True
                    break
                except (ValidationError, TypeError):
                    continue
            
            # Create display name from filename
            display_name = file_path.stem.replace("_", " ").title()
            if not can_load:
                display_name += " (could not load)"
            data_files[display_name] = str(file_path)
        except (json.JSONDecodeError, IOError):
            # File exists but can't be read or isn't valid JSON
            display_name = file_path.stem.replace("_", " ").title() + " (could not load)"
            data_files[display_name] = str(file_path)
    
    return data_files


def load_factions_from_file(file_path: Path) -> Union[List[Faction], List[FactionExtended], List[FactionExhaustive]]:
    """Load faction data from any JSON file, auto-detecting the appropriate model.
    
    Tries to load with FactionExhaustive first, then FactionExtended, then Faction.
    """
    with open(file_path, "r") as f:
        data = json.load(f)
    
    if not data:
        return []
    
    # Try each model in order of complexity
    for model_class in [FactionExhaustive, FactionExtended, Faction]:
        try:
            factions = [model_class(**faction) for faction in data]
            return factions
        except ValidationError:
            continue
    
    # If all fail, raise error
    raise ValueError(f"Could not load data from {file_path} with any available model")


def load_all_data_files(data_dir: Path = Path(__file__).parent.parent / "data") -> Dict[str, List[Union[Faction, FactionExtended, FactionExhaustive]]]:
    """Load all available faction data files.
    
    Returns a dict mapping file names (without extension) to faction lists.
    """
    if not data_dir.exists():
        return {}
    
    all_data = {}
    for file_path in data_dir.glob("*.json"):
        # Skip README files, units.json, starter_guide.json, and quotes.json (different structures)
        if file_path.name.lower().startswith("readme") or file_path.name == "units.json" or file_path.name == "starter_guide.json" or file_path.name == "quotes.json":
            continue
        
        try:
            factions = load_factions_from_file(file_path)
            file_name = file_path.stem  # filename without extension
            all_data[file_name] = factions
        except (ValueError, json.JSONDecodeError, IOError):
            # Skip files that can't be loaded
            continue
    
    return all_data


@st.cache_data
def load_starter_guide(data_dir: Path = Path(__file__).parent.parent / "data") -> Dict[str, Dict]:
    """Load starter guide data from starter_guide.json.
    
    Returns a dict mapping faction names to their starter guide data.
    """
    starter_guide_path = data_dir / "starter_guide.json"
    
    if not starter_guide_path.exists():
        return {}
    
    try:
        with open(starter_guide_path, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


@st.cache_data
def load_quotes(data_dir: Path = Path(__file__).parent.parent / "data") -> Dict[str, str]:
    """Load faction quotes from quotes.json.
    
    Returns a dict mapping faction names to their quotes.
    """
    quotes_path = data_dir / "quotes.json"
    
    if not quotes_path.exists():
        return {}
    
    try:
        with open(quotes_path, "r") as f:
            data = json.load(f)
            return data.get("faction_quotes", {})
    except (json.JSONDecodeError, IOError):
        return {}
