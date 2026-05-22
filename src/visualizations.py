import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from typing import List, Union
from src.data_loader import Faction, FactionExtended, FactionExhaustive


def get_stat_value(faction: Union[Faction, FactionExtended, FactionExhaustive], stat: str) -> float:
    """Safely get a stat value from a faction, normalizing win_rate from 0-100 to 0-10."""
    value = getattr(faction, stat, 0)
    if value is None:
        return 0
    # Normalize win_rate from 0-100 to 0-10
    if stat == "win_rate":
        return value / 10
    return value


def create_radar_chart(faction: Union[Faction, FactionExtended, FactionExhaustive], stats: List[str], color: str = "#71717a") -> go.Figure:
    """Create a radar chart for faction stats."""
    
    categories = [stat.replace("_", " ").title() for stat in stats]
    values = [get_stat_value(faction, stat) for stat in stats]
    
    # Convert hex to rgba for fill color
    hex_color = color.lstrip('#')
    rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    fill_color = f"rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, 0.25)"
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name=faction.name,
        line_color=color,
        fillcolor=fill_color
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 10],
                gridcolor="#3f3f46",
                tickcolor="#52525b"
            ),
            angularaxis=dict(
                gridcolor="#3f3f46",
                tickcolor="#52525b"
            )
        ),
        showlegend=False,
        margin=dict(l=20, r=20, t=20, b=20),
        height=600,
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#a1a1aa")
    )
    
    return fig


def create_comparison_radar(faction1: Union[Faction, FactionExtended, FactionExhaustive], faction2: Union[Faction, FactionExtended, FactionExhaustive], stats: List[str]) -> go.Figure:
    """Create a radar chart comparing two factions."""
    
    categories = [stat.replace("_", " ").title() for stat in stats]
    
    # Build hover data - for each stat and value, list all factions at that value
    hover_data = {}
    for stat in stats:
        hover_data[stat] = {}
        for faction in [faction1, faction2]:
            value = get_stat_value(faction, stat)
            if value not in hover_data[stat]:
                hover_data[stat][value] = []
            hover_data[stat][value].append(faction.name)
    
    # Convert hex to rgba for fill colors
    def hex_to_rgba(hex_color: str, alpha: float) -> str:
        hex_color = hex_color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        return f"rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, {alpha})"
    
    fig = go.Figure()
    
    # Faction 1
    hover_text1 = []
    for stat in stats:
        value = get_stat_value(faction1, stat)
        factions_at_value = hover_data[stat][value]
        factions_list = "<br>".join([f"• {f}" for f in factions_at_value])
        stat_label = stat.replace("_", " ").title()
        hover_text1.append(f"<b>{stat_label}: {value}</b><br><br>Factions at this value:<br>{factions_list}")
    
    fig.add_trace(go.Scatterpolar(
        r=[get_stat_value(faction1, stat) for stat in stats],
        theta=categories,
        fill='toself',
        name=faction1.name,
        line_color="#71717a",
        fillcolor=hex_to_rgba("#71717a", 0.1),
        text=hover_text1,
        hoverinfo="text",
        mode='lines+markers',
        marker=dict(size=8, color="#71717a"),
        hoveron='points'
    ))
    
    # Faction 2
    hover_text2 = []
    for stat in stats:
        value = get_stat_value(faction2, stat)
        factions_at_value = hover_data[stat][value]
        factions_list = "<br>".join([f"• {f}" for f in factions_at_value])
        stat_label = stat.replace("_", " ").title()
        hover_text2.append(f"<b>{stat_label}: {value}</b><br><br>Factions at this value:<br>{factions_list}")
    
    fig.add_trace(go.Scatterpolar(
        r=[get_stat_value(faction2, stat) for stat in stats],
        theta=categories,
        fill='toself',
        name=faction2.name,
        line_color="#a855f7",
        fillcolor=hex_to_rgba("#a855f7", 0.1),
        text=hover_text2,
        hoverinfo="text",
        mode='lines+markers',
        marker=dict(size=8, color="#a855f7"),
        hoveron='points'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 10],
                gridcolor="#3f3f46",
                tickcolor="#52525b"
            ),
            angularaxis=dict(
                gridcolor="#3f3f46",
                tickcolor="#52525b"
            )
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.15,
            xanchor="center",
            x=0.5,
            font=dict(color="#a1a1aa")
        ),
        margin=dict(l=20, r=20, t=20, b=80),
        height=700,
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#a1a1aa")
    )
    
    return fig


def create_multi_comparison_radar(factions: List[Union[Faction, FactionExtended, FactionExhaustive]], stats: List[str]) -> go.Figure:
    """Create a radar chart comparing multiple factions (up to 8)."""
    
    categories = [stat.replace("_", " ").title() for stat in stats]
    
    # Color palette for up to 8 factions (using hex codes)
    color_palette = [
        "#E41A1C", "#377EB8", "#4DAF4A", "#984EA3",
        "#FF7F00", "#FFFF33", "#A65628", "#F781BF"
    ]
    
    # Build hover data - for each stat and value, list all factions at that value
    hover_data = {}
    for stat in stats:
        hover_data[stat] = {}
        for faction in factions:
            value = get_stat_value(faction, stat)
            if value not in hover_data[stat]:
                hover_data[stat][value] = []
            hover_data[stat][value].append(faction.name)
    
    # Sort factions by average stat value (largest first) so smaller factions are drawn on top
    factions_sorted = sorted(factions, key=lambda f: sum(get_stat_value(f, stat) for stat in stats) / len(stats), reverse=True)
    
    fig = go.Figure()
    
    # Add a trace for each faction
    for i, faction in enumerate(factions_sorted):
        color = color_palette[i % len(color_palette)]
        # Convert hex to rgba for fill - very low opacity to minimize blocking
        hex_color = color.lstrip('#')
        rgb = tuple(int(hex_color[j:j+2], 16) for j in (0, 2, 4))
        fill_color = f"rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, 0.1)"
        
        # Build custom hover text for each point - show all factions at that value
        hover_text = []
        for stat in stats:
            value = get_stat_value(faction, stat)
            factions_at_value = hover_data[stat][value]
            factions_list = "<br>".join([f"• {f}" for f in factions_at_value])
            stat_label = stat.replace("_", " ").title()
            hover_text.append(f"<b>{stat_label}: {value}</b><br><br>Factions at this value:<br>{factions_list}")
        
        fig.add_trace(go.Scatterpolar(
            r=[get_stat_value(faction, stat) for stat in stats],
            theta=categories,
            fill='toself',
            name=faction.name,
            line_color=color,
            fillcolor=fill_color,
            text=hover_text,
            hoverinfo="text",
            mode='lines+markers',
            marker=dict(size=8, color=color),
            hoveron='points'
        ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 10],
                gridcolor="#3f3f46",
                tickcolor="#52525b"
            ),
            angularaxis=dict(
                gridcolor="#3f3f46",
                tickcolor="#52525b"
            ),
            domain=dict(x=[0, 1])
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.15,
            xanchor="center",
            x=0.5,
            font=dict(color="#a1a1aa")
        ),
        margin=dict(l=0, r=0, t=20, b=80),
        height=800,
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#a1a1aa"),
        hovermode="closest"
    )
    
    return fig


def create_progress_bar(value: int, max_value: int = 10) -> str:
    """Create HTML for a progress bar."""
    percentage = (value / max_value) * 100
    return f"""
    <div style="display: flex; align-items: center; gap: 1rem; margin: 0.5rem 0;">
        <div style="width: 6rem; font-size: 0.875rem; color: #71717a;">{value}/10</div>
        <div style="flex: 1; height: 0.5rem; background-color: #27272a; border-radius: 0.25rem; overflow: hidden;">
            <div style="width: {percentage}%; height: 100%; background-color: #52525b; border-radius: 0.25rem;"></div>
        </div>
    </div>
    """


def create_heatmap(factions: List[Union[Faction, FactionExtended, FactionExhaustive]], stats: List[str]) -> go.Figure:
    """Create a heatmap showing factions vs stats."""
    
    # Handle empty factions list
    if not factions:
        fig = go.Figure()
        fig.update_layout(
            title="No factions match the current filters",
            title_font=dict(color="#d4d4d8", size=16),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#a1a1aa"),
            height=400,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        return fig
    
    # Convert to DataFrame
    data = []
    for f in factions:
        row = {"Faction": f.name, "Archetype": f.archetype}
        for stat in stats:
            row[stat] = get_stat_value(f, stat)
        data.append(row)
    
    df = pd.DataFrame(data)
    
    # Sort by archetype for better grouping
    df = df.sort_values("Archetype")
    
    # Create heatmap
    stat_labels = [stat.replace("_", " ").title() for stat in stats]
    fig = go.Figure(data=go.Heatmap(
        z=df[stats].values,
        x=stat_labels,
        y=df["Faction"].values,
        colorscale="Viridis",
        showscale=True,
        colorbar=dict(
            title=dict(text="Stat Value", font=dict(color="#a1a1aa")),
            tickfont=dict(color="#a1a1aa")
        )
    ))
    
    fig.update_layout(
        title="Faction Statistics Heatmap",
        title_font=dict(color="#d4d4d8", size=16),
        xaxis=dict(
            title_font=dict(color="#a1a1aa"),
            tickfont=dict(color="#a1a1aa"),
            side="bottom"
        ),
        yaxis=dict(
            title_font=dict(color="#a1a1aa"),
            tickfont=dict(color="#a1a1aa"),
            autorange="reversed"
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#a1a1aa"),
        height=800,
        margin=dict(l=150, r=50, t=50, b=50)
    )
    
    return fig


def create_parallel_coordinates(factions: List[Union[Faction, FactionExtended, FactionExhaustive]], stats: List[str], visibility: dict = None) -> go.Figure:
    """Create parallel coordinates plot for multi-dimensional comparison."""
    
    if visibility is None:
        visibility = {}
    
    # Handle empty factions list
    if not factions:
        fig = go.Figure()
        fig.update_layout(
            title="No factions match the current filters",
            title_font=dict(color="#d4d4d8", size=16),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#a1a1aa"),
            height=400,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        return fig
    
    axes = stats
    axis_labels = [stat.replace("_", " ").title() for stat in stats]
    
    # Convert to DataFrame
    data = []
    for f in factions:
        row = {"Faction": f.name, "Archetype": f.archetype, "FactionGroup": f.faction_group}
        for stat in stats:
            row[stat] = get_stat_value(f, stat)
        data.append(row)
    
    df = pd.DataFrame(data)
    
    # Color mapping for faction groups (3 groups = 3 distinct colors)
    group_colors = {
        "Imperium": "#3b82f6",  # Blue
        "Chaos": "#ef4444",     # Red
        "Xenos": "#22c55e"      # Green
    }
    
    # Line pattern mapping for archetypes
    archetype_patterns = {
        "Elite Warriors": "solid",
        "Gunline": "dash",
        "Horde Swarm": "dot",
        "Psychic Masters": "dashdot",
        "Attrition": "longdash",
        "Trickster/Precision": "solid",
        "Titan/Walker Army": "dash",
        "Ambush Warfare": "dot"
    }
    
    # Build hover data for each axis point (only for currently visible factions in plot)
    # A faction is visible if visibility is True (boolean), not "legendonly" or False
    visible_factions = []
    for f in factions:
        if f.name in visibility:
            vis = visibility[f.name]
            if vis is True:  # Only include if explicitly True (boolean)
                visible_factions.append(f)
        else:
            # If not in visibility dict, assume visible (default state)
            visible_factions.append(f)
    visible_df = df[df["Faction"].isin([f.name for f in visible_factions])]
    
    # Build hover data - for each axis and value, list all visible factions
    hover_data = {}
    for axis in axes:
        hover_data[axis] = {}
        for value in visible_df[axis].unique():
            factions_at_value = visible_df[visible_df[axis] == value]["Faction"].tolist()
            hover_data[axis][value] = factions_at_value
    
    fig = go.Figure()
    
    for _, row in df.iterrows():
        is_visible = visibility.get(row["Faction"], True)
        group_color = group_colors.get(row["FactionGroup"], "#71717a")
        pattern = archetype_patterns.get(row["Archetype"], "solid")
        durability_val = get_stat_value(factions[0], "durability") if factions else 5
        line_width = 1 + (durability_val / 5)  # Width based on durability (1-3)
        
        # Get values in the selected axis order
        y_values = [row[axis] for axis in axes]
        
        # Build custom hover text for each point
        hover_text = []
        for i, axis in enumerate(axes):
            value = row[axis]
            factions_at_value = hover_data[axis].get(value, [])
            factions_list = "<br>".join([f"• {f}" for f in factions_at_value])
            hover_text.append(f"<b>{axis_labels[i]}: {value}</b><br><br>Factions at this value:<br>{factions_list}")
        
        fig.add_trace(go.Scatter(
            x=axis_labels,
            y=y_values,
            mode='lines+markers',
            name=row["Faction"],
            legendgroup=row["FactionGroup"],  # Group by faction group
            line=dict(color=group_color, width=line_width, dash=pattern),
            marker=dict(size=6, color=group_color),
            opacity=0.7,
            text=hover_text,
            hoverinfo="text",
            visible=is_visible
        ))
    
    fig.update_layout(
        title="Parallel Coordinates - Faction Comparison",
        title_font=dict(color="#d4d4d8", size=16),
        xaxis=dict(
            title_font=dict(color="#a1a1aa"),
            tickfont=dict(color="#a1a1aa")
        ),
        yaxis=dict(
            title_font=dict(color="#a1a1aa"),
            tickfont=dict(color="#a1a1aa"),
            range=[0, 10]
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#a1a1aa"),
        height=600,
        hovermode="closest",
        legend=dict(
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02,
            font=dict(color="#a1a1aa", size=10),
            groupclick="toggleitem"  # Click group to toggle all in group
        ),
        margin=dict(l=50, r=150, t=50, b=50)
    )
    
    return fig


def create_scatter_plot(factions: List[Union[Faction, FactionExtended, FactionExhaustive]], x_stat: str, y_stat: str, archetypes_filter: List[str] = None) -> go.Figure:
    """Create a detailed scatter plot for two stats with archetype analysis."""
    
    if archetypes_filter is None:
        archetypes_filter = []
    
    # Handle empty factions list
    if not factions:
        fig = go.Figure()
        fig.update_layout(
            title="No factions match the current filters",
            title_font=dict(color="#d4d4d8", size=16),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#a1a1aa"),
            height=400,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        return fig
    
    # Convert to DataFrame
    data = []
    for f in factions:
        data.append({
            "Faction": f.name,
            x_stat: get_stat_value(f, x_stat),
            y_stat: get_stat_value(f, y_stat),
            "Archetype": f.archetype,
            "FactionGroup": f.faction_group
        })
    
    df = pd.DataFrame(data)
    
    # Filter by archetype if specified
    if archetypes_filter:
        df = df[df["Archetype"].isin(archetypes_filter)]
    
    # Color mapping by archetype
    archetypes = df["Archetype"].unique()
    colors = px.colors.qualitative.Set3[:len(archetypes)]
    color_map = {arch: colors[i] for i, arch in enumerate(archetypes)}
    
    fig = go.Figure()
    
    # Add scatter points for each archetype
    for arch in archetypes:
        arch_df = df[df["Archetype"] == arch]
        fig.add_trace(go.Scatter(
            x=arch_df[x_stat],
            y=arch_df[y_stat],
            mode='markers',
            name=arch,
            marker=dict(
                size=12,
                color=color_map[arch],
                line=dict(width=2, color="#27272a")
            ),
            opacity=0.7,
            hovertemplate="<b>%{text}</b><br>%{x}: %{customdata[0]}<br>%{y}: %{customdata[1]}<extra></extra>",
            text=arch_df["Faction"],
            customdata=arch_df[[x_stat, y_stat]].values.tolist()
        ))
    
    # Add archetype centroids
    for arch in archetypes:
        arch_df = df[df["Archetype"] == arch]
        centroid_x = arch_df[x_stat].mean()
        centroid_y = arch_df[y_stat].mean()
        fig.add_trace(go.Scatter(
            x=[centroid_x],
            y=[centroid_y],
            mode='markers',
            name=f"{arch} (avg)",
            marker=dict(
                size=20,
                color=color_map[arch],
                symbol='x',
                line=dict(width=3, color="#d4d4d8")
            ),
            opacity=1.0,
            showlegend=True,
            hovertemplate=f"<b>{arch} Average</b><br>{x_stat}: {centroid_x:.1f}<br>{y_stat}: {centroid_y:.1f}<extra></extra>"
        ))
    
    # Add trend line
    x_vals = df[x_stat].values
    y_vals = df[y_stat].values
    if len(x_vals) > 1:
        z = np.polyfit(x_vals, y_vals, 1)
        p = np.poly1d(z)
        x_line = np.linspace(min(x_vals), max(x_vals), 100)
        y_line = p(x_line)
        
        # Calculate correlation
        correlation = df[[x_stat, y_stat]].corr().iloc[0, 1]
        
        fig.add_trace(go.Scatter(
            x=x_line,
            y=y_line,
            mode='lines',
            name=f"Trend (r={correlation:.2f})",
            line=dict(color="#a1a1aa", width=2, dash='dash'),
            hoverinfo="skip"
        ))
    
    # Add quadrant lines
    mid_x = (df[x_stat].min() + df[x_stat].max()) / 2
    mid_y = (df[y_stat].min() + df[y_stat].max()) / 2
    
    fig.add_hline(y=mid_y, line_dash="dot", line_color="#3f3f46", opacity=0.5)
    fig.add_vline(x=mid_x, line_dash="dot", line_color="#3f3f46", opacity=0.5)
    
    fig.update_layout(
        title=f"{x_stat} vs {y_stat}",
        title_font=dict(color="#d4d4d8", size=16),
        xaxis_title=x_stat,
        yaxis_title=y_stat,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#a1a1aa"),
        height=600,
        margin=dict(l=50, r=50, t=50, b=50),
        xaxis=dict(
            showgrid=True,
            gridcolor="#3f3f46",
            tickfont=dict(color="#a1a1aa"),
            title=dict(font=dict(color="#a1a1aa")),
            range=[0, 10]
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#3f3f46",
            tickfont=dict(color="#a1a1aa"),
            title=dict(font=dict(color="#a1a1aa")),
            range=[0, 10]
        ),
        legend=dict(
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02,
            font=dict(color="#a1a1aa", size=10)
        )
    )
    
    return fig


def create_scatter_matrix(factions: List[Union[Faction, FactionExtended, FactionExhaustive]], stats: List[str]) -> go.Figure:
    """Create scatter plot matrix showing stat relationships."""
    
    # Handle empty factions list
    if not factions:
        fig = go.Figure()
        fig.update_layout(
            title="No factions match the current filters",
            title_font=dict(color="#d4d4d8", size=16),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#a1a1aa"),
            height=400,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        return fig
    
    # Convert to DataFrame
    data = []
    for f in factions:
        row = {"Faction": f.name, "Archetype": f.archetype, "FactionGroup": f.faction_group}
        for stat in stats:
            row[stat] = get_stat_value(f, stat)
        data.append(row)
    
    df = pd.DataFrame(data)
    
    # Color mapping by faction group (same as parallel coordinates)
    group_colors = {
        "Imperium": "#3b82f6",  # Blue
        "Chaos": "#ef4444",     # Red
        "Xenos": "#22c55e"      # Green
    }
    
    stat_labels = [stat.replace("_", " ").title() for stat in stats]
    fig = px.scatter_matrix(
        df,
        dimensions=stats,
        color="FactionGroup",
        title="Scatter Plot Matrix - Stat Relationships",
        color_discrete_map=group_colors,
        hover_data=["Faction", "Archetype"],
        opacity=0.7,
        labels={stat: label for stat, label in zip(stats, stat_labels)}
    )
    
    fig.update_layout(
        title_font=dict(color="#d4d4d8", size=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#a1a1aa"),
        height=800,
        margin=dict(l=50, r=50, t=50, b=50)
    )
    
    fig.update_traces(
        marker=dict(size=10, line=dict(width=1.5, color="#27272a")),
        diagonal_visible=False,
        selector=dict(type='scatter')
    )
    
    # Update axis styling
    fig.update_xaxes(
        showgrid=True,
        gridcolor="#3f3f46",
        tickfont=dict(color="#a1a1aa"),
        title=dict(font=dict(color="#a1a1aa"))
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#3f3f46",
        tickfont=dict(color="#a1a1aa"),
        title=dict(font=dict(color="#a1a1aa"))
    )
    
    return fig


def create_box_plot(factions: List[Union[Faction, FactionExtended, FactionExhaustive]], stat: str) -> go.Figure:
    """Create box plot showing stat distribution by archetype."""
    
    # Handle empty factions list
    if not factions:
        fig = go.Figure()
        fig.update_layout(
            title="No factions match the current filters",
            title_font=dict(color="#d4d4d8", size=16),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#a1a1aa"),
            height=400,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        return fig
    
    # Convert to DataFrame
    data = []
    for f in factions:
        data.append({
            "Faction": f.name,
            stat: get_stat_value(f, stat),
            "Archetype": f.archetype,
            "FactionGroup": f.faction_group
        })
    
    df = pd.DataFrame(data)
    
    # Color mapping by faction group
    group_colors = {
        "Imperium": "#3b82f6",
        "Chaos": "#ef4444",
        "Xenos": "#22c55e"
    }
    
    fig = go.Figure()
    
    for arch in df["Archetype"].unique():
        arch_df = df[df["Archetype"] == arch]
        if len(arch_df) > 0:
            # Get faction group for this archetype
            group = arch_df.iloc[0]["FactionGroup"]
            color = group_colors.get(group, "#71717a")
            
            fig.add_trace(go.Box(
                y=arch_df[stat],
                name=arch,
                marker_color=color,
                boxpoints='all',
                jitter=0.3,
                pointpos=-1.8,
                marker=dict(
                    size=6,
                    opacity=0.7
                ),
                line=dict(color=color),
                fillcolor=color
            ))
    
    fig.update_layout(
        title=f"{stat} Distribution by Archetype",
        title_font=dict(color="#d4d4d8", size=16),
        yaxis_title=stat,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#a1a1aa"),
        height=500,
        margin=dict(l=50, r=50, t=50, b=50),
        xaxis=dict(
            tickfont=dict(color="#a1a1aa"),
            title=dict(font=dict(color="#a1a1aa"))
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#3f3f46",
            tickfont=dict(color="#a1a1aa"),
            title=dict(font=dict(color="#a1a1aa")),
            range=[0, 10]
        ),
        legend=dict(
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02,
            font=dict(color="#a1a1aa", size=10)
        )
    )
    
    return fig


def create_ranking_bar_chart(factions: List[Union[Faction, FactionExtended, FactionExhaustive]], stats: List[str]) -> go.Figure:
    """Create ranking bar charts for all stats."""
    
    # Handle empty factions list
    if not factions:
        fig = go.Figure()
        fig.update_layout(
            title="No factions match the current filters",
            title_font=dict(color="#d4d4d8", size=16),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#a1a1aa"),
            height=400,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        return fig
    
    # Convert to DataFrame
    data = []
    for f in factions:
        row = {"Faction": f.name, "Archetype": f.archetype, "FactionGroup": f.faction_group}
        for stat in stats:
            row[stat] = get_stat_value(f, stat)
        data.append(row)
    
    df = pd.DataFrame(data)
    
    # Limit to max 12 stats for readability
    stats = stats[:12]
    stat_labels = [stat.replace("_", " ").title() for stat in stats]
    
    # Color mapping by faction group
    group_colors = {
        "Imperium": "#3b82f6",
        "Chaos": "#ef4444",
        "Xenos": "#22c55e"
    }
    
    from plotly.subplots import make_subplots
    # Calculate grid dimensions
    n_stats = len(stats)
    cols = 2
    rows = (n_stats + 1) // 2
    
    # Calculate max vertical spacing based on rows
    max_v_spacing = 1 / (rows - 1) if rows > 1 else 0.15
    v_spacing = min(0.05, max_v_spacing)  # Even tighter spacing
    
    fig = make_subplots(
        rows=rows, cols=cols,
        subplot_titles=stat_labels,
        vertical_spacing=v_spacing,
        horizontal_spacing=0.1
    )
    
    for i, stat in enumerate(stats):
        row = i // 2 + 1
        col = i % 2 + 1
        
        sorted_df = df.sort_values(stat, ascending=True)
        
        for _, row_data in sorted_df.iterrows():
            color = group_colors.get(row_data["FactionGroup"], "#71717a")
            
            fig.add_trace(go.Bar(
                x=[row_data[stat]],
                y=[row_data["Faction"]],
                name=row_data["Faction"],
                orientation='h',
                marker_color=color,
                opacity=0.7,
                hovertemplate=f"<b>{row_data['Faction']}</b><br>{stat}: {row_data[stat]}<extra></extra>",
                legendgroup=row_data["FactionGroup"],
                showlegend=False
            ), row=row, col=col)
    
    fig.update_layout(
        title="Faction Rankings by Stat",
        title_font=dict(color="#d4d4d8", size=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#a1a1aa"),
        height=500 * rows + 300,  # Even taller bars - increased to 500 per row
        width=1400,  # Wider figure for wider bars
        margin=dict(l=50, r=50, t=50, b=50)
    )
    
    for i in range(1, rows + 1):
        for j in range(1, 3):
            fig.update_xaxes(
                showgrid=True,
                gridcolor="#3f3f46",
                tickfont=dict(color="#a1a1aa"),
                range=[0, 10],
                row=i, col=j
            )
            fig.update_yaxes(
                showticklabels=False,
                row=i, col=j
            )
    
    return fig


def create_distribution_histograms(factions: List[Union[Faction, FactionExtended, FactionExhaustive]], stats: List[str]) -> go.Figure:
    """Create distribution histograms for all stats."""
    
    # Handle empty factions list
    if not factions:
        fig = go.Figure()
        fig.update_layout(
            title="No factions match the current filters",
            title_font=dict(color="#d4d4d8", size=16),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#a1a1aa"),
            height=400,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        return fig
    
    # Convert to DataFrame
    data = []
    for f in factions:
        row = {"Faction": f.name, "Archetype": f.archetype, "FactionGroup": f.faction_group}
        for stat in stats:
            row[stat] = get_stat_value(f, stat)
        data.append(row)
    
    df = pd.DataFrame(data)
    
    # Limit to max 9 stats for 3x3 grid
    stats = stats[:9]
    stat_labels = [stat.replace("_", " ").title() for stat in stats]
    
    from plotly.subplots import make_subplots
    # Calculate grid dimensions
    n_stats = len(stats)
    cols = 3
    rows = (n_stats + 2) // 3
    
    fig = make_subplots(
        rows=rows, cols=cols,
        subplot_titles=stat_labels,
        vertical_spacing=0.15,
        horizontal_spacing=0.1
    )
    
    for i, stat in enumerate(stats):
        row = i // 3 + 1
        col = i % 3 + 1
        
        fig.add_trace(go.Histogram(
            x=df[stat],
            xbins=dict(start=-0.5, end=10.5, size=1),
            marker_color="#71717a",
            opacity=0.7,
            name=stat,
            showlegend=False,
            hovertemplate="Value: %{x}<br>Count: %{y}<extra></extra>"
        ), row=row, col=col)
    
    fig.update_layout(
        title="Stat Distribution Histograms",
        title_font=dict(color="#d4d4d8", size=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#a1a1aa"),
        height=800,
        margin=dict(l=50, r=50, t=50, b=50)
    )
    
    for i in range(1, 4):
        for j in range(1, 4):
            fig.update_xaxes(
                showgrid=True,
                gridcolor="#3f3f46",
                tickfont=dict(color="#a1a1aa"),
                range=[-0.5, 10.5],
                title=dict(text="Stat Value", font=dict(color="#a1a1aa")),
                row=i, col=j
            )
            fig.update_yaxes(
                showgrid=True,
                gridcolor="#3f3f46",
                tickfont=dict(color="#a1a1aa"),
                title=dict(text="Count", font=dict(color="#a1a1aa")),
                row=i, col=j
            )
    
    return fig
