"""
Team Summary Statistics Module

Provides high-level team analysis including:
- Overall team statistics (averages, totals, counts)
- Top performers by key metrics
- Summary reports and visualizations

Data source: FictionalSEC2026.xlsx via team_stats.py
"""

import pandas as pd
from pathlib import Path
from typing import Optional, Dict, List
import team_stats
import player_stats
import value_players


def safe_value_score(metric: float, nil_cost) -> float:
    """Return a value score while avoiding division-by-zero for $0 players."""
    if nil_cost is None or pd.isna(nil_cost):
        return 0.0

    cost_text = str(nil_cost).strip()
    if cost_text.lower() in {'n/a', 'nan', 'na'}:
        return 0.0

    try:
        cost = float(cost_text.replace('$', '').replace(',', ''))
    except (TypeError, ValueError):
        return 0.0

    if cost <= 0:
        return float('inf')

    return metric / (cost / 1_000_000)


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
EXCEL_PATH = BASE_DIR.parents[1] / "Data" / "FictionalSEC2026.xlsx"


# ============================================================
# TEAM SUMMARY FUNCTIONS
# ============================================================

def get_team_summary_stats(team_name: str) -> Optional[Dict]:
    """
    Calculate overall team statistics.
    
    Args:
        team_name (str): Team name
        
    Returns:
        Dict: Dictionary containing team-level statistics
    """
    df = team_stats.get_team_stats_table(team_name, include_raw_stats=True)
    
    if df is None or df.empty:
        return None
    
    # Separate hitters and pitchers
    hitters = df[df['Type'] == 'Hitter']
    pitchers = df[df['Type'] == 'Pitcher']
    
    summary = {
        'team': team_name,
        'total_players': len(df),
        'hitters': len(hitters),
        'pitchers': len(pitchers),
        'total_nil_cost': df['NIL Cost'].apply(lambda x: float(x.replace('$', '').replace(',', '')) if x != 'N/A' else 0).sum(),
    }
    
    # Batting stats (hitters only)
    if not hitters.empty:
        summary.update({
            'avg_batting_average': hitters['BA'].apply(lambda x: float(x) if x != 'N/A' else None).mean(),
            'avg_obp': hitters['OBP'].apply(lambda x: float(x) if x != 'N/A' else None).mean(),
            'avg_slg': hitters['SLG'].apply(lambda x: float(x) if x != 'N/A' else None).mean(),
            'avg_ops': hitters['OPS'].apply(lambda x: float(x) if x != 'N/A' else None).mean(),
            'total_home_runs': hitters['HR'].sum(),
            'total_rbis': hitters['RBI'].sum(),
            'total_hits': hitters['H'].sum(),
        })
    
    # Pitching stats (pitchers only)
    if not pitchers.empty:
        summary.update({
            'avg_era': pitchers['ERA'].apply(lambda x: float(x) if x != 'N/A' else None).mean(),
            'avg_whip': pitchers['WHIP'].apply(lambda x: float(x) if x != 'N/A' else None).mean(),
            'avg_k_bb': pitchers['K/BB'].apply(lambda x: float(x) if x != 'N/A' else None).mean(),
            'total_strikeouts': pitchers['K'].sum(),
            'total_walks': pitchers['BB'].sum(),
        })
    
    return summary


def get_top_hitters(team_name: str, metric: str = 'OPS', limit: int = 5) -> Optional[pd.DataFrame]:
    """
    Get top hitters on a team by a specified metric.
    
    Args:
        team_name (str): Team name
        metric (str): Metric to rank by ('BA', 'OBP', 'SLG', 'OPS', 'HR', 'RBI')
        limit (int): Number of top players to return
        
    Returns:
        pd.DataFrame: Top hitters ranked by metric
    """
    df = team_stats.get_team_stats_table(team_name, include_raw_stats=True)
    
    if df is None or df.empty:
        return None
    
    hitters = df[df['Type'] == 'Hitter'].copy()
    
    if hitters.empty:
        return None
    
    # Convert metric to numeric for sorting
    if metric in ['BA', 'OBP', 'SLG', 'OPS']:
        hitters[metric] = hitters[metric].apply(lambda x: float(x) if x != 'N/A' else 0)
    else:
        hitters[metric] = pd.to_numeric(hitters[metric], errors='coerce').fillna(0)
    
    return hitters.nlargest(limit, metric)[['Player Name', metric, 'BA', 'OPS', 'HR', 'RBI']]


def get_top_pitchers(team_name: str, metric: str = 'ERA', limit: int = 5) -> Optional[pd.DataFrame]:
    """
    Get top pitchers on a team by a specified metric.
    
    Args:
        team_name (str): Team name
        metric (str): Metric to rank by ('ERA', 'WHIP', 'K/BB', 'K')
        limit (int): Number of top players to return
        
    Returns:
        pd.DataFrame: Top pitchers ranked by metric
    """
    df = team_stats.get_team_stats_table(team_name, include_raw_stats=True)
    
    if df is None or df.empty:
        return None
    
    pitchers = df[df['Type'] == 'Pitcher'].copy()
    
    if pitchers.empty:
        return None
    
    # Convert metric to numeric and handle ERA/WHIP sorting (lower is better)
    if metric == 'ERA':
        pitchers[metric] = pitchers[metric].apply(lambda x: float(x) if x != 'N/A' else float('inf'))
        result = pitchers.nsmallest(limit, metric)
    elif metric == 'WHIP':
        pitchers[metric] = pitchers[metric].apply(lambda x: float(x) if x != 'N/A' else float('inf'))
        result = pitchers.nsmallest(limit, metric)
    elif metric == 'K/BB':
        pitchers[metric] = pitchers[metric].apply(lambda x: float(x) if x != 'N/A' else 0)
        result = pitchers.nlargest(limit, metric)
    else:  # K (strikeouts)
        pitchers[metric] = pd.to_numeric(pitchers[metric], errors='coerce').fillna(0)
        result = pitchers.nlargest(limit, metric)
    
    return result[['Player Name', metric, 'ERA', 'WHIP', 'K/BB', 'K']]


def get_most_expensive_players(team_name: str, limit: int = 5) -> Optional[pd.DataFrame]:
    """
    Get highest-paid (NIL) players on a team.
    
    Args:
        team_name (str): Team name
        limit (int): Number of top players to return
        
    Returns:
        pd.DataFrame: Top players by NIL cost
    """
    df = team_stats.get_team_stats_table(team_name, include_raw_stats=True)
    
    if df is None or df.empty:
        return None
    
    df_sorted = df.copy()
    df_sorted['NIL_Numeric'] = df_sorted['NIL Cost'].apply(lambda x: float(x.replace('$', '').replace(',', '')) if x != 'N/A' else 0)
    
    return df_sorted.nlargest(limit, 'NIL_Numeric')[['Player Name', 'Type', 'NIL Cost']]


def get_best_value_players(team_name: str, limit: int = 5, player_type: str = 'Hitter') -> Optional[pd.DataFrame]:
    """
    Get best value players (high performance relative to cost).
    
    Args:
        team_name (str): Team name
        limit (int): Number of players to return
        player_type (str): 'Hitter' or 'Pitcher'
        
    Returns:
        pd.DataFrame: Best value players
    """
    df = team_stats.get_team_stats_table(team_name, include_raw_stats=True)
    
    if df is None or df.empty:
        return None
    
    players = df[df['Type'] == player_type].copy()
    
    if players.empty:
        return None
    
    # Calculate value score based on player type
    players['NIL_Numeric'] = players['NIL Cost'].apply(lambda x: float(x.replace('$', '').replace(',', '')) if x != 'N/A' else 1)
    
    if player_type == 'Hitter':
        # OPS is a good overall hitter metric
        players['OPS_Numeric'] = players['OPS'].apply(lambda x: float(x) if x != 'N/A' else 0)
        players['Value_Score'] = players.apply(
            lambda row: safe_value_score(row['OPS_Numeric'], row['NIL Cost']),
            axis=1,
        )
        return players.nlargest(limit, 'Value_Score')[['Player Name', 'OPS', 'NIL Cost', 'Value_Score']]
    else:
        # For pitchers, lower ERA is better
        players['ERA_Numeric'] = players['ERA'].apply(lambda x: float(x) if x != 'N/A' else 10)
        players['Value_Score'] = players.apply(
            lambda row: safe_value_score(10 - row['ERA_Numeric'], row['NIL Cost']),
            axis=1,
        )
        return players.nlargest(limit, 'Value_Score')[['Player Name', 'ERA', 'NIL Cost', 'Value_Score']]


# ============================================================
# DISPLAY FUNCTIONS
# ============================================================

def display_team_summary(team_name: str) -> None:
    """
    Display a comprehensive team summary report.
    
    Args:
        team_name (str): Team name
    """
    summary = get_team_summary_stats(team_name)
    
    if summary is None:
        print(f"Could not retrieve summary for team '{team_name}'")
        return
    
    print(f"\n{'='*100}")
    print(f"TEAM SUMMARY: {team_name.upper()}")
    print(f"{'='*100}\n")
    
    # Team Overview
    print(f"{'TEAM OVERVIEW':-^100}")
    print(f"Total Players: {summary['total_players']}")
    print(f"  - Hitters: {summary['hitters']}")
    print(f"  - Pitchers: {summary['pitchers']}")
    print(f"Total NIL Cost: ${summary['total_nil_cost']:,.2f}")
    print()
    
    # Batting Statistics
    if summary['hitters'] > 0:
        print(f"{'BATTING STATISTICS (Hitters)':-^100}")
        print(f"Average Batting Average: {summary.get('avg_batting_average', 0):.3f}")
        print(f"Average OBP: {summary.get('avg_obp', 0):.3f}")
        print(f"Average SLG: {summary.get('avg_slg', 0):.3f}")
        print(f"Average OPS: {summary.get('avg_ops', 0):.3f}")
        print(f"Team Home Runs: {int(summary.get('total_home_runs', 0))}")
        print(f"Team RBIs: {int(summary.get('total_rbis', 0))}")
        print(f"Team Hits: {int(summary.get('total_hits', 0))}")
        print()
    
    # Pitching Statistics
    if summary['pitchers'] > 0:
        print(f"{'PITCHING STATISTICS (Pitchers)':-^100}")
        print(f"Average ERA: {summary.get('avg_era', 0):.2f}")
        print(f"Average WHIP: {summary.get('avg_whip', 0):.3f}")
        print(f"Average K/BB: {summary.get('avg_k_bb', 0):.2f}")
        print(f"Team Strikeouts: {int(summary.get('total_strikeouts', 0))}")
        print(f"Team Walks: {int(summary.get('total_walks', 0))}")
        print()
    
    # Top Hitters
    print(f"{'TOP 5 HITTERS (by OPS)':-^100}")
    top_hitters = get_top_hitters(team_name, 'OPS', 5)
    if top_hitters is not None:
        print(top_hitters.to_string(index=False))
    else:
        print("No hitters found")
    print()
    
    # Top Pitchers
    print(f"{'TOP 5 PITCHERS (by ERA)':-^100}")
    top_pitchers = get_top_pitchers(team_name, 'ERA', 5)
    if top_pitchers is not None:
        print(top_pitchers.to_string(index=False))
    else:
        print("No pitchers found")
    print()
    
    # Most Expensive
    print(f"{'TOP 5 MOST EXPENSIVE PLAYERS':-^100}")
    expensive = get_most_expensive_players(team_name, 5)
    if expensive is not None:
        print(expensive.to_string(index=False))
    print()
    
    # Best Value
    print(f"{'TOP 5 BEST VALUE HITTERS':-^100}")
    value_hitters = get_best_value_players(team_name, 5, 'Hitter')
    if value_hitters is not None:
        print(value_hitters.to_string(index=False))
    print()
    
    print(f"{'TOP 5 BEST VALUE PITCHERS':-^100}")
    value_pitchers = get_best_value_players(team_name, 5, 'Pitcher')
    if value_pitchers is not None:
        print(value_pitchers.to_string(index=False))
    print()
    
    print(f"{'='*100}\n")


def export_team_summary_to_excel(team_name: str, output_path: str) -> bool:
    """
    Export comprehensive team summary to Excel with multiple sheets.
    
    Args:
        team_name (str): Team name
        output_path (str): Path to save Excel file
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            # Full team stats
            df_team = team_stats.get_team_stats_table(team_name, include_raw_stats=True)
            if df_team is not None:
                df_team.to_excel(writer, sheet_name='All Players', index=False)
            
            # Summary statistics
            summary = get_team_summary_stats(team_name)
            if summary:
                df_summary = pd.DataFrame([summary])
                df_summary.to_excel(writer, sheet_name='Summary', index=False)
            
            # Top hitters
            top_hitters = get_top_hitters(team_name, 'OPS', 10)
            if top_hitters is not None:
                top_hitters.to_excel(writer, sheet_name='Top Hitters', index=False)
            
            # Top pitchers
            top_pitchers = get_top_pitchers(team_name, 'ERA', 10)
            if top_pitchers is not None:
                top_pitchers.to_excel(writer, sheet_name='Top Pitchers', index=False)
            
            # Most expensive
            expensive = get_most_expensive_players(team_name, 20)
            if expensive is not None:
                expensive.to_excel(writer, sheet_name='Most Expensive', index=False)
            
            # Best value hitters
            value_hitters = get_best_value_players(team_name, 20, 'Hitter')
            if value_hitters is not None:
                value_hitters.to_excel(writer, sheet_name='Value Hitters', index=False)
            
            # Best value pitchers
            value_pitchers = get_best_value_players(team_name, 20, 'Pitcher')
            if value_pitchers is not None:
                value_pitchers.to_excel(writer, sheet_name='Value Pitchers', index=False)
        
        print(f"✓ Team summary exported to {output_path}")
        return True
    
    except Exception as e:
        print(f"✗ Error exporting to Excel: {e}")
        return False


# ============================================================
# MAIN EXECUTION
# ============================================================

if __name__ == "__main__":
    # Example usage
    team_name = "Alabama"  # Change this to any team name
    
    # Display summary in terminal
    display_team_summary(team_name)
    
    # Export to Excel
    output_file = f"{team_name.replace(' ', '_')}_summary.xlsx"
    export_team_summary_to_excel(team_name, output_file)
