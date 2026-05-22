from typing import List, Optional
from src.data_loader import Faction


def filter_factions(
    factions: List[Faction],
    search_term: str = "",
    archetype: str = "All",
    complexity: str = "All"
) -> List[Faction]:
    """Filter factions based on search term, archetype, and complexity."""
    
    filtered = factions
    
    # Search filter
    if search_term:
        search_lower = search_term.lower()
        filtered = [f for f in filtered if search_lower in f.name.lower()]
    
    # Archetype filter
    if archetype != "All":
        filtered = [f for f in filtered if f.archetype == archetype]
    
    # Complexity filter
    if complexity != "All":
        if complexity == "Low":
            filtered = [f for f in filtered if f.complexity <= 3]
        elif complexity == "Medium":
            filtered = [f for f in filtered if 3 < f.complexity <= 6]
        elif complexity == "High":
            filtered = [f for f in filtered if 6 < f.complexity <= 8]
        elif complexity == "Extreme":
            filtered = [f for f in filtered if f.complexity > 8]
    
    return filtered
