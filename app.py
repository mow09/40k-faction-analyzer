import sys
from pathlib import Path

# Add current directory to Python path to ensure src module can be found
current_dir = Path(__file__).parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

import streamlit as st
import random
import time
from src.data_loader import load_factions, load_factions_extended, load_factions_exhaustive, get_archetypes, get_complexity_levels, get_numeric_fields, get_available_data_files, load_factions_from_file, load_all_data_files, load_starter_guide, load_quotes
from src.filters import filter_factions
from src.visualizations import create_radar_chart, create_comparison_radar, create_multi_comparison_radar, create_progress_bar, create_heatmap, create_parallel_coordinates, create_scatter_plot, create_scatter_matrix, create_box_plot, create_ranking_bar_chart, create_distribution_histograms

# Page config
st.set_page_config(
    page_title="Warhammer 40k Faction Analyzer",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme
st.markdown("""
<style>
    /* Base theme */
    .stApp {
        background-color: #09090b;
    }
    
    /* Typography */
    h1, h2, h3 {
        color: #f4f4f5 !important;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #0c0c0e;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #3f3f46 0%, #27272a 100%);
        color: white;
        border: 1px solid #52525b;
        border-radius: 0.75rem;
        padding: 0.6rem 1.2rem;
        font-weight: 500;
        transition: all 0.2s ease;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2);
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #52525b 0%, #3f3f46 100%);
        transform: translateY(-1px);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.3);
        border-color: #71717a;
    }
    
    /* Selectbox */
    .stSelectbox > div > div > select {
        background-color: #18181b;
        color: #d4d4d8;
        border: 1px solid #27272a;
        border-radius: 0.5rem;
    }
    
    /* Text input */
    .stTextInput > div > div > input {
        background-color: #18181b;
        color: #d4d4d8;
        border: 1px solid #27272a;
        border-radius: 0.5rem;
    }
    
    /* Checkbox */
    .stCheckbox > label {
        color: #d4d4d8;
    }
    
    /* Radio buttons */
    .stRadio > div {
        color: #d4d4d8;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #18181b;
        border-radius: 0.5rem 0.5rem 0 0;
        padding: 0.75rem 1.5rem;
        color: #a1a1aa;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #52525b 0%, #3f3f46 100%);
        color: white;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #18181b;
        border-radius: 0.5rem;
        border: 1px solid #27272a;
        transition: all 0.2s ease;
    }
    
    .streamlit-expanderHeader:hover {
        border-color: #3f3f46;
    }
    
    /* Info box */
    .stAlert {
        background-color: #18181b;
        border: 1px solid #27272a;
        border-radius: 0.5rem;
    }
    
    /* Metric card */
    .metric-card {
        background: linear-gradient(135deg, #18181b 0%, #0c0c0e 100%);
        padding: 1.5rem;
        border-radius: 0.75rem;
        border: 1px solid #27272a;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    
    /* Progress bar container */
    .progress-container {
        background-color: #27272a;
        border-radius: 0.5rem;
        overflow: hidden;
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #0c0c0e;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #3f3f46;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #52525b;
    }
</style>
""", unsafe_allow_html=True)

# Load data
def get_data():
    data_source = st.session_state.get("data_source", "Core Stats")
    available_files = get_available_data_files()
    
    if data_source and data_source in available_files:
        file_path = Path(available_files[data_source])
        return load_factions_from_file(file_path)
    else:
        # Fallback to default
        return load_factions()

# Get available data files
try:
    available_data_files = get_available_data_files()
except Exception as e:
    st.error(f"Failed to load available data files: {e}")
    available_data_files = {}

# Initialize data source in session state
if "data_source" not in st.session_state:
    # Default to first valid file or "Core Stats" if it exists
    valid_files = {k: v for k, v in available_data_files.items() if not k.endswith("(could not load)")}
    if "Core Stats" in valid_files:
        st.session_state.data_source = "Core Stats"
    elif valid_files:
        st.session_state.data_source = list(valid_files.keys())[0]
    else:
        st.session_state.data_source = None

try:
    factions = get_data()
except Exception as e:
    st.error(f"Failed to load faction data: {e}")
    factions = []

archetypes = get_archetypes(factions) if factions else []
complexity_levels = get_complexity_levels()

# Load starter guide data
try:
    starter_guide = load_starter_guide()
except Exception as e:
    st.error(f"Failed to load starter guide: {e}")
    starter_guide = {}

# Load quotes data
try:
    quotes = load_quotes()
except Exception as e:
    st.error(f"Failed to load quotes: {e}")
    quotes = {}

# Get numeric fields dynamically
if factions:
    numeric_fields = get_numeric_fields(factions[0])
else:
    numeric_fields = ["melee", "ranged", "mobility", "durability", "horde_elite", "psychic", "complexity"]

# Initialize selected stats in session state
if "selected_stats" not in st.session_state or st.session_state.get("data_source_changed", False):
    # Default to all numeric fields
    st.session_state.selected_stats = numeric_fields
    st.session_state.data_source_changed = False

# Header
st.markdown("""
<div style="text-align: center; padding: 2rem 0;">
    <h1 style="margin: 0; font-size: 3rem; background: linear-gradient(135deg, #f4f4f5 0%, #a1a1aa 50%, #71717a 100%); 
               -webkit-background-clip: text; -webkit-text-fill-color: transparent; 
               background-clip: text; font-weight: 700;">
        ⚔️ Warhammer 40k
    </h1>
    <p style="margin: 0.5rem 0 0 0; color: #a1a1aa; font-size: 1.5rem; font-weight: 600;">
        Faction Analyzer
    </p>
    <p style="margin: 1rem 0 0 0;">
        <a href="https://github.com/mow09/40k-faction-analyzer" target="_blank" 
           style="color: #a1a1aa; text-decoration: none; font-size: 0.9rem; display: inline-flex; align-items: center; gap: 0.5rem;">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" viewBox="0 0 16 16">
                <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.012 8.012 0 0 0 16 8c0-4.42-3.58-8-8-8z"/>
            </svg>
            View on GitHub
        </a>
    </p>
</div>
""", unsafe_allow_html=True)

# Random quote generator with button and auto-refresh
if "quote_index" not in st.session_state:
    st.session_state.quote_index = 0
if "last_quote_time" not in st.session_state:
    st.session_state.last_quote_time = time.time()

# Auto-refresh quote every 10 seconds
current_time = time.time()
if current_time - st.session_state.last_quote_time > 10:
    st.session_state.quote_index = random.randint(0, len(quotes) - 1) if quotes else 0
    st.session_state.last_quote_time = current_time

# Get current quote
faction_names = list(quotes.keys()) if quotes else ["Space Marines"]
current_faction = faction_names[st.session_state.quote_index]
current_quote = quotes.get(current_faction, "The Emperor protects.")

# Quote display with button
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown(f"""
    <div style="text-align: center; padding: 1rem 0;">
        <p style="margin: 0; color: #71717a; font-size: 1rem; font-style: italic;">
            "{current_quote}"
        </p>
        <p style="margin: 0.5rem 0 0 0; color: #a1a1aa; font-size: 0.875rem; font-weight: 600;">
            — {current_faction}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🎲 New Quote", use_container_width=True):
        st.session_state.quote_index = random.randint(0, len(faction_names) - 1)
        st.session_state.last_quote_time = time.time()
        st.rerun()

st.markdown("---")

# Sidebar filters
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1.5rem 0;">
        <h2 style="margin: 0; color: #ef4444; font-size: 1.5rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.1em;">
            ⚔️ Command
        </h2>
    </div>
    """, unsafe_allow_html=True)
    
    with st.expander("📖 How to use"):
        st.markdown("""
        **Data Source**
        - Select which faction data to analyze (different files may contain different stats)

        **Select Stats to Display**
        - Choose which statistics to show in visualizations
        - At least 3 stats required for radar charts

        **Search & Filters**
        - Search factions by name
        - Filter by archetype or complexity level

        **Tabs Overview**
        - **⚔️ Single Faction**: View detailed stats and compare with one other faction
        - **👥 Multi-Faction**: Compare up to 8 factions using overlayed radar charts
        - **📊 All Factions Overview**: Heatmap showing all factions vs all stats
        - **🔗 Stat Relationships**: Parallel plots and scatter plots to explore stat correlations
        - **📈 Stat Distributions**: Box plots, rankings, and histograms
        - **ℹ️ Background Info**: Lore, hobby, and narrative information
        """)
    
    st.markdown("---")
    
    # Data source selector
    if available_data_files:
        # Filter out files that couldn't load
        valid_files = {k: v for k, v in available_data_files.items() if not k.endswith("(could not load)")}
        invalid_files = {k: v for k, v in available_data_files.items() if k.endswith("(could not load)")}
        
        if valid_files:
            data_source = st.radio(
                "Data Source",
                list(valid_files.keys()),
                index=list(valid_files.keys()).index(st.session_state.data_source) if st.session_state.data_source in valid_files else 0,
                key="data_source_selector"
            )
        else:
            st.error("No valid data files found")
            data_source = None
        
        if invalid_files:
            st.warning(f"Could not load: {', '.join(invalid_files.keys())}")
    else:
        st.warning("No data files found in data directory")
        data_source = None
    
    # Clear session state when data source changes
    if data_source and data_source != st.session_state.data_source:
        st.session_state.data_source = data_source
        st.session_state.selected_faction = None
        st.session_state.parallel_visibility = {}
        st.session_state.compare_factions = []
        st.session_state.data_source_changed = True
        st.rerun()
    
    st.markdown("---")
    
    # Stat selector
    if numeric_fields:
        st.subheader("Select Stats to Display")
        
        # Individual stat selection with checkboxes
        selected_stats = []
        for stat in numeric_fields:
            label = stat.replace("_", " ").title()
            is_checked = st.checkbox(
                label,
                value=stat in st.session_state.selected_stats,
                key=f"stat_{stat}"
            )
            if is_checked:
                selected_stats.append(stat)
        
        # Update session state
        if set(selected_stats) != set(st.session_state.selected_stats):
            st.session_state.selected_stats = selected_stats
        
        # Use selected stats for visualizations (allow empty selection)
        display_stats = selected_stats
    else:
        display_stats = numeric_fields
    
    # Warning if no stats selected
    if not display_stats:
        st.warning("At least 1 stat must be selected to view visualizations")
    
    st.markdown("---")
    
    search_term = st.text_input("Search factions", "")
    
    selected_archetype = st.selectbox(
        "Archetype",
        ["All"] + archetypes,
        index=0
    )
    
    selected_complexity = st.selectbox(
        "Complexity",
        ["All"] + complexity_levels,
        index=0
    )

# Filter factions
filtered_factions = filter_factions(
    factions,
    search_term=search_term,
    archetype=selected_archetype,
    complexity=selected_complexity
)

# Show warning if no factions match filters
if not filtered_factions:
    st.warning("⚠️ No factions match the current filters. Try adjusting your search or filter criteria.")
    st.markdown("---")

# Main content with tabs
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["⚔️ Single Faction", "👥 Multi-Faction", "📊 All Factions Overview", "🔗 Stat Relationships", "📈 Stat Distributions", "ℹ️ Background Info"])

with tab1:
    if not filtered_factions:
        st.info("No factions match the current filters. Adjust your search or filter criteria to see factions here.")
    else:
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown(f"### 🎭 Factions ({len(filtered_factions)})")
            
            # Faction group legend
            st.markdown("""
            <div style="display: flex; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 1rem; font-size: 0.75rem;">
                <span style="display: flex; align-items: center; gap: 0.25rem;">
                    <span style="width: 12px; height: 12px; background-color: #1e40af; border-radius: 50%;"></span>
                    <span style="color: #a1a1aa;">Imperium</span>
                </span>
                <span style="display: flex; align-items: center; gap: 0.25rem;">
                    <span style="width: 12px; height: 12px; background-color: #dc2626; border-radius: 50%;"></span>
                    <span style="color: #a1a1aa;">Chaos</span>
                </span>
                <span style="display: flex; align-items: center; gap: 0.25rem;">
                    <span style="width: 12px; height: 12px; background-color: #065f46; border-radius: 50%;"></span>
                    <span style="color: #a1a1aa;">Xenos</span>
                </span>
            </div>
            """, unsafe_allow_html=True)
            
            for faction in filtered_factions:
                # Get faction group color
                group_colors = {
                    "Imperium": "#1e40af",
                    "Chaos": "#dc2626", 
                    "Xenos": "#065f46"
                }
                group_color = group_colors.get(faction.faction_group, "#7f1d1d")
                
                # Display faction info
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #18181b 0%, #0c0c0e 100%); 
                            border-left: 4px solid {group_color}; border-radius: 0.5rem; padding: 0.75rem; margin-bottom: 0.5rem;
                            transition: all 0.2s ease; cursor: pointer;">
                    <div style="color: #f4f4f5; font-weight: 600; font-size: 0.95rem;">{faction.name}</div>
                    <div style="color: #71717a; font-size: 0.75rem;">{faction.archetype}</div>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"Select", key=faction.name, use_container_width=True):
                    st.session_state.selected_faction = faction
        
        with col2:
            if "selected_faction" in st.session_state and st.session_state.selected_faction:
                faction = st.session_state.selected_faction
                
                # Get faction group color
                group_colors = {
                    "Imperium": "#1e40af",
                    "Chaos": "#dc2626", 
                    "Xenos": "#065f46"
                }
                group_color = group_colors.get(faction.faction_group, "#7f1d1d")
                
                # Faction details hero card
                faction_quote = quotes.get(faction.name, "")
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, {group_color}15 0%, {group_color}08 100%); 
                            border: 2px solid {group_color}; border-radius: 0.75rem; padding: 2rem; margin-bottom: 1.5rem;
                            box-shadow: 0 4px 20px {group_color}20;">
                    <h2 style="margin: 0; color: #f4f4f5; font-size: 2rem;">{faction.name}</h2>
                    <p style="margin: 0.5rem 0 0 0; color: #a1a1aa; font-size: 1.1rem;">{faction.style}</p>
                    {f'<p style="margin: 0.75rem 0 0 0; color: #71717a; font-size: 0.95rem; font-style: italic;">"{faction_quote}"</p>' if faction_quote else ''}
                    <div style="margin-top: 1rem; display: flex; gap: 0.5rem; flex-wrap: wrap;">
                        <span style="background-color: {group_color}; color: white; padding: 0.25rem 0.75rem; 
                                     border-radius: 9999px; font-size: 0.875rem; font-weight: 600;">{faction.archetype}</span>
                        <span style="background-color: #27272a; color: #a1a1aa; padding: 0.25rem 0.75rem; 
                                     border-radius: 9999px; font-size: 0.875rem;">{faction.faction_group}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Stats with progress bars
                st.markdown("### 📊 Statistics")
                
                if display_stats:
                    for stat in display_stats:
                        value = getattr(faction, stat, 0)
                        label = stat.replace("_", " ").title()
                        st.markdown(f"**{label}**")
                        st.markdown(create_progress_bar(value), unsafe_allow_html=True)
                else:
                    st.warning("At least 1 stat must be selected to view statistics")
                
                st.markdown("---")
                
                # Radar chart
                if display_stats and len(display_stats) >= 3:
                    st.markdown("### Faction DNA")
                    fig = create_radar_chart(faction, display_stats)
                    st.plotly_chart(fig, use_container_width=True, key="main_radar")
                elif not display_stats:
                    st.warning("At least 1 stat must be selected to view radar chart")
                else:
                    st.warning("Select at least 3 stats to view radar chart")
                
                st.markdown("---")
                
                # Quick Start Guide
                st.markdown("### 🚀 Quick Start Guide")
                
                # Get starter guide data for this faction
                faction_starter_data = starter_guide.get(faction.name, {})
                
                if faction_starter_data:
                    # Key Characters
                    if 'key_characters' in faction_starter_data and faction_starter_data['key_characters']:
                        st.markdown("**Key Characters**")
                        chars_html = " ".join([
                            f'<span style="background-color: #27272a; color: #f4f4f5; padding: 0.25rem 0.75rem; '
                            f'border-radius: 9999px; font-size: 0.875rem; margin-right: 0.5rem; margin-bottom: 0.5rem; '
                            f'display: inline-block;">🎖️ {char}</span>'
                            for char in faction_starter_data['key_characters']
                        ])
                        st.markdown(f"<div style='margin-bottom: 1rem;'>{chars_html}</div>", unsafe_allow_html=True)
                    
                    # Unit Types
                    if 'unit_types' in faction_starter_data and faction_starter_data['unit_types']:
                        st.markdown("**Unit Types**")
                        types_html = " ".join([
                            f'<span style="background-color: #3f3f46; color: #d4d4d8; padding: 0.25rem 0.75rem; '
                            f'border-radius: 9999px; font-size: 0.875rem; margin-right: 0.5rem; margin-bottom: 0.5rem; '
                            f'display: inline-block;">⚔️ {unit_type}</span>'
                            for unit_type in faction_starter_data['unit_types']
                        ])
                        st.markdown(f"<div style='margin-bottom: 1rem;'>{types_html}</div>", unsafe_allow_html=True)
                    
                    # Starter Composition
                    if 'starter_composition' in faction_starter_data and faction_starter_data['starter_composition']:
                        st.markdown("**Starter Composition**")
                        st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #27272a 0%, #18181b 100%); 
                                    padding: 1.5rem; border-radius: 0.75rem; border: 1px solid #3f3f46; margin-bottom: 1rem;">
                            <div style="color: #a1a1aa; font-size: 0.875rem; margin-bottom: 0.5rem;">Recommended Starting Army</div>
                            <div style="color: #f4f4f5; font-size: 1.1rem; font-weight: 600;">📦 {faction_starter_data['starter_composition']}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                else:
                    st.info("Quick Start Guide data not available for this faction.")
                
                st.markdown("---")
                
                # Comparison
                st.markdown("### Compare with another faction")
                other_factions = [f for f in factions if f.name != faction.name]
                compare_name = st.selectbox(
                    "Select faction to compare",
                    [""] + [f.name for f in other_factions],
                    key="compare_select"
                )
                
                if compare_name:
                    compare_faction = next(f for f in other_factions if f.name == compare_name)
                    
                    if display_stats and len(display_stats) >= 3:
                        st.markdown("### Comparison")
                        fig = create_comparison_radar(faction, compare_faction, display_stats)
                        st.plotly_chart(fig, use_container_width=True, key="comparison")
                    elif not display_stats:
                        st.warning("At least 1 stat must be selected to view comparison radar")
                    else:
                        st.warning("Select at least 3 stats to view comparison radar")
                    
                    st.markdown("---")
                    
                    # Side-by-side Quick Start Guide comparison
                    st.markdown("### 🚀 Quick Start Comparison")
                    
                    # Get starter guide data for both factions
                    faction_starter_data = starter_guide.get(faction.name, {})
                    compare_starter_data = starter_guide.get(compare_faction.name, {})
                    
                    col_a, col_b = st.columns(2)
                    
                    with col_a:
                        st.markdown(f"**{faction.name}**")
                        if 'key_characters' in faction_starter_data and faction_starter_data['key_characters']:
                            chars_html = " ".join([
                                f'<span style="background-color: #27272a; color: #f4f4f5; padding: 0.25rem 0.75rem; '
                                f'border-radius: 9999px; font-size: 0.8rem; margin-right: 0.25rem; margin-bottom: 0.25rem; '
                                f'display: inline-block;">🎖️ {char}</span>'
                                for char in faction_starter_data['key_characters']
                            ])
                            st.markdown(f"<div style='margin-bottom: 0.5rem;'>{chars_html}</div>", unsafe_allow_html=True)
                        
                        if 'unit_types' in faction_starter_data and faction_starter_data['unit_types']:
                            types_html = " ".join([
                                f'<span style="background-color: #3f3f46; color: #d4d4d8; padding: 0.25rem 0.75rem; '
                                f'border-radius: 9999px; font-size: 0.8rem; margin-right: 0.25rem; margin-bottom: 0.25rem; '
                                f'display: inline-block;">⚔️ {unit_type}</span>'
                                for unit_type in faction_starter_data['unit_types']
                            ])
                            st.markdown(f"<div style='margin-bottom: 0.5rem;'>{types_html}</div>", unsafe_allow_html=True)
                        
                        if 'starter_composition' in faction_starter_data and faction_starter_data['starter_composition']:
                            st.markdown(f"""
                            <div style="background: linear-gradient(135deg, #27272a 0%, #18181b 100%); 
                                        padding: 1rem; border-radius: 0.5rem; border: 1px solid #3f3f46;">
                                <div style="color: #a1a1aa; font-size: 0.75rem; margin-bottom: 0.25rem;">Starter</div>
                                <div style="color: #f4f4f5; font-size: 0.9rem;">📦 {faction_starter_data['starter_composition']}</div>
                            </div>
                            """, unsafe_allow_html=True)
                    
                    with col_b:
                        st.markdown(f"**{compare_faction.name}**")
                        if 'key_characters' in compare_starter_data and compare_starter_data['key_characters']:
                            chars_html = " ".join([
                                f'<span style="background-color: #27272a; color: #f4f4f5; padding: 0.25rem 0.75rem; '
                                f'border-radius: 9999px; font-size: 0.8rem; margin-right: 0.25rem; margin-bottom: 0.25rem; '
                                f'display: inline-block;">🎖️ {char}</span>'
                                for char in compare_starter_data['key_characters']
                            ])
                            st.markdown(f"<div style='margin-bottom: 0.5rem;'>{chars_html}</div>", unsafe_allow_html=True)
                        
                        if 'unit_types' in compare_starter_data and compare_starter_data['unit_types']:
                            types_html = " ".join([
                                f'<span style="background-color: #3f3f46; color: #d4d4d8; padding: 0.25rem 0.75rem; '
                                f'border-radius: 9999px; font-size: 0.8rem; margin-right: 0.25rem; margin-bottom: 0.25rem; '
                                f'display: inline-block;">⚔️ {unit_type}</span>'
                                for unit_type in compare_starter_data['unit_types']
                            ])
                            st.markdown(f"<div style='margin-bottom: 0.5rem;'>{types_html}</div>", unsafe_allow_html=True)
                        
                        if 'starter_composition' in compare_starter_data and compare_starter_data['starter_composition']:
                            st.markdown(f"""
                            <div style="background: linear-gradient(135deg, #27272a 0%, #18181b 100%); 
                                        padding: 1rem; border-radius: 0.5rem; border: 1px solid #3f3f46;">
                                <div style="color: #a1a1aa; font-size: 0.75rem; margin-bottom: 0.25rem;">Starter</div>
                                <div style="color: #f4f4f5; font-size: 0.9rem;">📦 {compare_starter_data['starter_composition']}</div>
                            </div>
                            """, unsafe_allow_html=True)
            else:
                st.markdown("### Select a faction")
                st.markdown("Choose a faction from the list to view its detailed statistics")

with tab2:
    if not filtered_factions:
        st.info("No factions match the current filters. Adjust your search or filter criteria to compare factions.")
    else:
        st.markdown("### Multi-Faction Comparison")
        st.markdown("Compare up to 8 factions using overlayed radar charts.")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader(f"Select Factions ({len(filtered_factions)})")
            
            # Initialize selected factions in session state
            if "compare_factions" not in st.session_state:
                st.session_state.compare_factions = []
            
            # Checkbox selection for factions
            selected_faction_names = []
            for faction in filtered_factions:
                is_checked = st.checkbox(
                    faction.name,
                    value=faction.name in st.session_state.compare_factions,
                    key=f"compare_{faction.name}"
                )
                if is_checked:
                    selected_faction_names.append(faction.name)
        
        # Enforce 8 faction limit
        if len(selected_faction_names) > 8:
            st.warning("Maximum 8 factions allowed for comparison. Please deselect some factions.")
            # Keep only first 8
            selected_faction_names = selected_faction_names[:8]
        
        # Update session state
        st.session_state.compare_factions = selected_faction_names
        
        # Display count
        st.markdown(f"Selected: **{len(selected_faction_names)}/8**")
        
        with col2:
            if selected_faction_names:
                # Get faction objects
                compare_factions = [f for f in factions if f.name in selected_faction_names]
                
                if display_stats and len(display_stats) >= 3:
                    st.markdown("### Comparison Radar")
                    fig = create_multi_comparison_radar(compare_factions, display_stats)
                    st.plotly_chart(fig, use_container_width=True, key=f"multi_comparison_{','.join(selected_faction_names)}")
                elif not display_stats:
                    st.warning("At least 1 stat must be selected to view comparison radar")
                else:
                    st.warning("Select at least 3 stats to view comparison radar")
            else:
                st.markdown("### Select factions to compare")
                st.markdown("Choose factions from the list to view their comparison radar chart")

with tab3:
    if not filtered_factions:
        st.info("No factions match the current filters. Adjust your search or filter criteria to view the heatmap.")
    else:
        st.markdown("### Faction Statistics Heatmap")
        st.markdown("Color-coded matrix showing all factions vs all stats. Sorted by archetype.")
        if display_stats:
            fig_heatmap = create_heatmap(filtered_factions, display_stats)
            st.plotly_chart(fig_heatmap, use_container_width=True, key="heatmap")
        else:
            st.warning("At least 1 stat must be selected to view heatmap")

with tab4:
    if not filtered_factions:
        st.info("No factions match the current filters. Adjust your search or filter criteria to explore stat relationships.")
    else:
        st.markdown("### Stat Relationships")
        st.markdown("Explore how different stats relate to each other across factions.")
        
        if display_stats:
            # Visualization selector
            viz_type = st.selectbox(
                "Visualization Type",
                ["Parallel Plot", "Scatter Plot"],
                key="rel_viz_type"
            )
        
        if viz_type == "Parallel Plot":
            st.markdown("Compare all stats across multiple factions simultaneously. Lines colored by faction group.")
            
            if len(display_stats) >= 3:
                # Controls row
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("Show All", key="show_all_parallel"):
                        st.session_state.parallel_visibility = {f.name: True for f in filtered_factions}
                
                with col2:
                    if st.button("Hide All", key="hide_all_parallel"):
                        st.session_state.parallel_visibility = {f.name: "legendonly" for f in filtered_factions}
                
                # Initialize visibility state if not exists
                if "parallel_visibility" not in st.session_state:
                    st.session_state.parallel_visibility = {f.name: True for f in filtered_factions}
                
                # Update visibility for current filtered factions
                for f in filtered_factions:
                    if f.name not in st.session_state.parallel_visibility:
                        st.session_state.parallel_visibility[f.name] = True
                
                fig_parallel = create_parallel_coordinates(filtered_factions, display_stats, st.session_state.parallel_visibility)
                st.plotly_chart(fig_parallel, use_container_width=True, key="parallel")
            else:
                st.warning("Select at least 3 stats to view parallel plot")
        
        elif viz_type == "Scatter Plot":
            st.markdown("Explore relationships between different stat pairs with archetype analysis.")
            
            # Controls
            col1, col2 = st.columns(2)
            
            with col1:
                x_stat = st.selectbox(
                    "X-Axis Stat",
                    display_stats,
                    index=0,
                    format_func=lambda x: x.replace("_", " ").title(),
                    key="scatter_x"
                )
            
            with col2:
                y_stat = st.selectbox(
                    "Y-Axis Stat",
                    display_stats,
                    index=1 if len(display_stats) > 1 else 0,
                    format_func=lambda x: x.replace("_", " ").title(),
                    key="scatter_y"
                )
            
            # Archetype filter
            all_archetypes = get_archetypes(factions)
            selected_archetypes = st.multiselect(
                "Filter by Archetype (leave empty for all)",
                all_archetypes,
                default=[],
                key="scatter_archetypes"
            )
            
            # Main scatter plot
            fig_scatter = create_scatter_plot(filtered_factions, x_stat, y_stat, selected_archetypes)
            st.plotly_chart(fig_scatter, use_container_width=True, key="scatter")
            
            # Option to show full matrix
            with st.expander(f"Show Full {len(display_stats)}x{len(display_stats)} Matrix"):
                fig_matrix = create_scatter_matrix(filtered_factions, display_stats)
                st.plotly_chart(fig_matrix, use_container_width=True, key="scatter_matrix")
        else:
            st.warning("At least 1 stat must be selected to view stat relationships")

with tab5:
    if not filtered_factions:
        st.info("No factions match the current filters. Adjust your search or filter criteria to view stat distributions.")
    else:
        st.markdown("### Stat Distributions")
        st.markdown("Analyze stat distributions and rankings across all factions.")
        
        if display_stats:
            # Visualization selector
            viz_type = st.selectbox(
                "Visualization Type",
                ["Box Plot by Archetype", "Ranking Bar Charts", "Distribution Histograms"],
                key="dist_viz_type"
            )
        
        if viz_type == "Box Plot by Archetype":
            stat = st.selectbox(
                "Select Stat",
                display_stats,
                index=0,
                format_func=lambda x: x.replace("_", " ").title(),
                key="box_stat"
            )
            fig_box = create_box_plot(filtered_factions, stat)
            st.plotly_chart(fig_box, use_container_width=True, key="box_plot")
        
        elif viz_type == "Ranking Bar Charts":
            fig_ranking = create_ranking_bar_chart(filtered_factions, display_stats)
            st.plotly_chart(fig_ranking, use_container_width=True, key="ranking_chart")
        
        elif viz_type == "Distribution Histograms":
            fig_hist = create_distribution_histograms(filtered_factions, display_stats)
            st.plotly_chart(fig_hist, use_container_width=True, key="histograms")
        else:
            st.warning("At least 1 stat must be selected to view distributions")

with tab6:
    if not filtered_factions:
        st.info("No factions match the current filters. Adjust your search or filter criteria to view background info.")
    else:
        st.markdown("### Background Info")
        st.markdown("All string-based information from all data sources.")
        
        st.markdown("---")
        
        # Faction selector (same as Faction Detail - buttons)
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader(f"Factions ({len(filtered_factions)})")
            
            for faction in filtered_factions:
                if st.button(faction.name, key=f"tab6_{faction.name}", use_container_width=True):
                    st.session_state.selected_faction = faction
        
        with col2:
            if "selected_faction" in st.session_state and st.session_state.selected_faction:
                selected_faction_name = st.session_state.selected_faction.name
                
                # Load all data files
                all_data = load_all_data_files()
                
                if not all_data:
                    st.warning("No data files found.")
                else:
                    # Collect all string fields from all files
                    all_string_fields = {}
                    
                    for file_name, file_factions in all_data.items():
                        faction = next((f for f in file_factions if f.name == selected_faction_name), None)
                        if faction:
                            faction_data = faction.model_dump()
                            for field, value in faction_data.items():
                                if value is None:
                                    continue
                                if isinstance(value, str) and field not in ["name", "style", "archetype", "faction_group"]:
                                    # Track which file this came from
                                    if field not in all_string_fields:
                                        all_string_fields[field] = []
                                    all_string_fields[field].append((file_name, value))
                    
                    if not all_string_fields:
                        st.info("No string-based information available for this faction.")
                    else:
                        # Display basic info in a card
                        f = st.session_state.selected_faction
                        
                        # Hero section
                        st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #27272a 0%, #18181b 100%); 
                                    padding: 2rem; border-radius: 0.75rem; border: 1px solid #3f3f46; margin-bottom: 1.5rem;">
                            <h2 style="margin: 0; color: #f4f4f5; font-size: 2rem;">{f.name}</h2>
                            <p style="margin: 0.5rem 0 0 0; color: #a1a1aa; font-size: 1.1rem;">{f.style}</p>
                            <div style="margin-top: 1rem; display: flex; gap: 0.5rem; flex-wrap: wrap;">
                                <span style="background-color: #3f3f46; color: #d4d4d8; padding: 0.25rem 0.75rem; 
                                             border-radius: 9999px; font-size: 0.875rem;">{f.archetype}</span>
                                <span style="background-color: #3f3f46; color: #d4d4d8; padding: 0.25rem 0.75rem; 
                                             border-radius: 9999px; font-size: 0.875rem;">{f.faction_group}</span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Display all string fields in organized cards
                        st.markdown("### 📋 Detailed Information")
                        
                        # Special fields with custom formatting - handle list types specially
                        for field, sources in sorted(all_string_fields.items()):
                            label = field.replace("_", " ").title()
                            
                            # If same value in all files, show once
                            values = [v for _, v in sources]
                            if len(set(values)) == 1:
                                value = values[0]
                                
                                # Special formatting for new fields
                                if field == 'key_characters':
                                    # Check if value is a list (from FactionExhaustive)
                                    if isinstance(value, list):
                                        chars_html = " ".join([
                                            f'<span style="background-color: #27272a; color: #f4f4f5; padding: 0.25rem 0.75rem; '
                                            f'border-radius: 9999px; font-size: 0.875rem; margin-right: 0.5rem; margin-bottom: 0.5rem; '
                                            f'display: inline-block;">🎖️ {char}</span>'
                                            for char in value
                                        ])
                                        st.markdown(f"""
                                        <div style="background-color: #18181b; padding: 1rem; border-radius: 0.5rem; 
                                                    border: 1px solid #27272a; margin-bottom: 0.75rem;">
                                            <div style="color: #a1a1aa; font-size: 0.875rem; margin-bottom: 0.5rem; 
                                                       font-weight: 600;">🎖️ {label}</div>
                                            <div>{chars_html}</div>
                                        </div>
                                        """, unsafe_allow_html=True)
                                    else:
                                        st.markdown(f"""
                                        <div style="background-color: #18181b; padding: 1rem; border-radius: 0.5rem; 
                                                    border: 1px solid #27272a; margin-bottom: 0.75rem;">
                                            <div style="color: #a1a1aa; font-size: 0.875rem; margin-bottom: 0.25rem; 
                                                       font-weight: 600;">🎖️ {label}</div>
                                            <div style="color: #f4f4f5;">{value}</div>
                                        </div>
                                        """, unsafe_allow_html=True)
                                
                                elif field == 'unit_types':
                                    # Check if value is a list (from FactionExhaustive)
                                    if isinstance(value, list):
                                        types_html = " ".join([
                                            f'<span style="background-color: #3f3f46; color: #d4d4d8; padding: 0.25rem 0.75rem; '
                                            f'border-radius: 9999px; font-size: 0.875rem; margin-right: 0.5rem; margin-bottom: 0.5rem; '
                                            f'display: inline-block;">⚔️ {unit_type}</span>'
                                            for unit_type in value
                                        ])
                                        st.markdown(f"""
                                        <div style="background-color: #18181b; padding: 1rem; border-radius: 0.5rem; 
                                                    border: 1px solid #27272a; margin-bottom: 0.75rem;">
                                            <div style="color: #a1a1aa; font-size: 0.875rem; margin-bottom: 0.5rem; 
                                                       font-weight: 600;">⚔️ {label}</div>
                                            <div>{types_html}</div>
                                        </div>
                                        """, unsafe_allow_html=True)
                                    else:
                                        st.markdown(f"""
                                        <div style="background-color: #18181b; padding: 1rem; border-radius: 0.5rem; 
                                                    border: 1px solid #27272a; margin-bottom: 0.75rem;">
                                            <div style="color: #a1a1aa; font-size: 0.875rem; margin-bottom: 0.25rem; 
                                                       font-weight: 600;">⚔️ {label}</div>
                                            <div style="color: #f4f4f5;">{value}</div>
                                        </div>
                                        """, unsafe_allow_html=True)
                                
                                elif field == 'starter_composition':
                                    st.markdown(f"""
                                    <div style="background: linear-gradient(135deg, #27272a 0%, #18181b 100%); 
                                                padding: 1.5rem; border-radius: 0.75rem; border: 1px solid #3f3f46; margin-bottom: 0.75rem;">
                                        <div style="color: #a1a1aa; font-size: 0.875rem; margin-bottom: 0.5rem; 
                                                   font-weight: 600;">📦 {label}</div>
                                        <div style="color: #f4f4f5; font-size: 1.1rem; font-weight: 600;">{value}</div>
                                    </div>
                                    """, unsafe_allow_html=True)
                                
                                else:
                                    # Default formatting for other fields
                                    st.markdown(f"""
                                    <div style="background-color: #18181b; padding: 1rem; border-radius: 0.5rem; 
                                                border: 1px solid #27272a; margin-bottom: 0.75rem;">
                                        <div style="color: #a1a1aa; font-size: 0.875rem; margin-bottom: 0.25rem; 
                                                   font-weight: 600;">{label}</div>
                                        <div style="color: #f4f4f5;">{value}</div>
                                    </div>
                                    """, unsafe_allow_html=True)
                            else:
                                # Show by source if different
                                st.markdown(f"""
                                <div style="background-color: #18181b; padding: 1rem; border-radius: 0.5rem; 
                                            border: 1px solid #27272a; margin-bottom: 0.75rem;">
                                    <div style="color: #a1a1aa; font-size: 0.875rem; margin-bottom: 0.5rem; 
                                               font-weight: 600;">{label}</div>
                                """, unsafe_allow_html=True)
                                for file_name, value in sources:
                                    st.markdown(f"""
                                    <div style="margin-top: 0.25rem;">
                                        <span style="color: #71717a; font-size: 0.75rem;">{file_name.replace('_', ' ').title()}</span>
                                        <div style="color: #d4d4d8; margin-top: 0.125rem;">{value}</div>
                                    </div>
                                    """, unsafe_allow_html=True)
                                st.markdown("</div>", unsafe_allow_html=True)
        
        # All quotes viewer section
        st.markdown("---")
        st.markdown("### 📜 All Faction Quotes")
        st.markdown("Browse iconic quotes from all factions.")
        
        if quotes:
            # Group quotes by faction group
            group_colors = {
                "Imperium": "#1e40af",
                "Chaos": "#dc2626", 
                "Xenos": "#065f46"
            }
            
            # Get faction groups from current factions
            faction_groups = {}
            for faction in factions:
                if faction.name in quotes:
                    group = faction.faction_group
                    if group not in faction_groups:
                        faction_groups[group] = []
                    faction_groups[group].append((faction.name, quotes[faction.name]))
            
            # Display by group
            for group in ["Imperium", "Chaos", "Xenos"]:
                if group in faction_groups:
                    group_color = group_colors.get(group, "#7f1d1d")
                    st.markdown(f"""
                    <div style="background: linear-gradient(135deg, {group_color}15 0%, {group_color}08 100%); 
                                border-left: 4px solid {group_color}; border-radius: 0.5rem; padding: 1rem; margin-bottom: 1rem;">
                        <h3 style="margin: 0; color: #f4f4f5; font-size: 1.25rem;">{group}</h3>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    for faction_name, quote in sorted(faction_groups[group]):
                        st.markdown(f"""
                        <div style="background-color: #18181b; padding: 0.75rem 1rem; border-radius: 0.5rem; 
                                    border: 1px solid #27272a; margin-bottom: 0.5rem;">
                            <div style="color: #f4f4f5; font-weight: 600; font-size: 0.95rem;">{faction_name}</div>
                            <div style="color: #71717a; font-style: italic; font-size: 0.875rem; margin-top: 0.25rem;">"{quote}"</div>
                        </div>
                        """, unsafe_allow_html=True)
        else:
            st.info("No quotes available.")
