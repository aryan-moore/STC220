"""
Overall Player Ranker

Ranks all players across all teams by various statistics.
Creates comprehensive rankings for hitters and pitchers.
Includes performance metrics and value analysis.

Data source: FictionalSEC2026.xlsx via previous modules
"""

import pandas as pd
import math
from pathlib import Path
from typing import Optional, List, Dict
import team_stats
import summarize_team_stats
import player_stats
import value_players


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
EXCEL_PATH = BASE_DIR.parent / "Data" / "FictionalSEC2026.xlsx"


# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def get_all_teams() -> List[str]:
    """Get all unique teams from the database."""
    try:
        df_hitting = pd.read_excel(EXCEL_PATH, sheet_name='Hitting')
        df_pitching = pd.read_excel(EXCEL_PATH, sheet_name='Pitching')
        
        teams_hitting = set(df_hitting['Team'].dropna().unique())
        teams_pitching = set(df_pitching['Team'].dropna().unique())
        
        return sorted(list(teams_hitting | teams_pitching))
    except Exception as e:
        print(f"Error retrieving teams: {e}")
        return []


def get_all_players() -> Dict[str, List[str]]:
    """
    Get all players organized by team.
    
    Returns:
        Dict: Dictionary with team names as keys and player lists as values
    """
    all_teams = get_all_teams()
    all_players = {}
    
    for team in all_teams:
        players = team_stats.get_team_players(team)
        if players:
            all_players[team] = players
    
    return all_players


def safe_value_score(metric: float, nil_cost) -> float:
    """Return performance per $1M, or NaN when a valid ratio is unavailable."""
    if nil_cost is None or pd.isna(nil_cost):
        return float('nan')

    cost_text = str(nil_cost).strip()
    if cost_text.lower() in {'n/a', 'nan', 'na'}:
        return float('nan')

    try:
        cost = float(cost_text.replace('$', '').replace(',', ''))
        metric = float(metric)
    except (TypeError, ValueError):
        return float('nan')

    if cost <= 0 or not math.isfinite(cost) or not math.isfinite(metric):
        return float('nan')

    score = metric / cost * 1_000_000
    return score if math.isfinite(score) else float('nan')


# ============================================================
# HITTER RANKINGS
# ============================================================

def create_hitter_rankings() -> pd.DataFrame:
    """
    Create comprehensive rankings for all hitters.
    
    Returns:
        pd.DataFrame: All hitters ranked by various metrics
    """
    all_players_dict = get_all_players()
    hitters = []
    
    for team, players in all_players_dict.items():
        for player_name in players:
            if team_stats.get_player_type(player_name) == "Hitter":
                stats = player_stats.get_all_batting_stats(player_name)
                nil_cost = value_players.get_player_salary(player_name)
                
                if stats:
                    hitters.append({
                        'Player Name': player_name,
                        'Team': team,
                        'Position': stats.get('position', 'N/A'),
                        'Games Played': stats.get('games_played', 0),
                        'At Bats': stats.get('at_bats', 0),
                        'Hits': stats.get('hits', 0),
                        'Home Runs': stats.get('home_runs', 0),
                        'RBIs': stats.get('rbis', 0),
                        'Runs': stats.get('runs', 0),
                        'Walks': stats.get('walks', 0),
                        'Strikeouts': stats.get('strikeouts', 0),
                        'Stolen Bases': stats.get('stolen_bases', 0),
                        'BA': stats.get('batting_average', 0),
                        'OBP': stats.get('on_base_percentage', 0),
                        'SLG': stats.get('slugging_percentage', 0),
                        'OPS': stats.get('ops', 0),
                        'ISO': stats.get('isolated_power', 0),
                        'K%': stats.get('strikeout_rate', 0),
                        'BB%': stats.get('walk_rate', 0),
                        'HR Rate': stats.get('home_run_rate', 0),
                        'NIL Cost': nil_cost,
                    })
    
    return pd.DataFrame(hitters)


def rank_hitters_by_ops(df_hitters: pd.DataFrame) -> pd.DataFrame:
    """Rank hitters by OPS (On-base Plus Slugging)."""
    df = df_hitters[['Player Name', 'Team', 'Position', 'OPS', 'BA', 'OBP', 'SLG', 'Home Runs', 'RBIs', 'NIL Cost']].copy()
    df = df.sort_values('OPS', ascending=False).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Player Name', 'Team', 'Position', 'OPS', 'BA', 'OBP', 'SLG', 'Home Runs', 'RBIs', 'NIL Cost']]


def rank_hitters_by_ba(df_hitters: pd.DataFrame) -> pd.DataFrame:
    """Rank hitters by Batting Average."""
    df = df_hitters[['Player Name', 'Team', 'Position', 'BA', 'OPS', 'Hits', 'At Bats', 'NIL Cost']].copy()
    df = df.sort_values('BA', ascending=False).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Player Name', 'Team', 'Position', 'BA', 'OPS', 'Hits', 'At Bats', 'NIL Cost']]


def rank_hitters_by_hr(df_hitters: pd.DataFrame) -> pd.DataFrame:
    """Rank hitters by Home Runs."""
    df = df_hitters[['Player Name', 'Team', 'Position', 'Home Runs', 'RBIs', 'OPS', 'BA', 'NIL Cost']].copy()
    df = df.sort_values('Home Runs', ascending=False).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Player Name', 'Team', 'Position', 'Home Runs', 'RBIs', 'OPS', 'BA', 'NIL Cost']]


def rank_hitters_by_rbi(df_hitters: pd.DataFrame) -> pd.DataFrame:
    """Rank hitters by RBIs."""
    df = df_hitters[['Player Name', 'Team', 'Position', 'RBIs', 'Home Runs', 'OPS', 'BA', 'NIL Cost']].copy()
    df = df.sort_values('RBIs', ascending=False).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Player Name', 'Team', 'Position', 'RBIs', 'Home Runs', 'OPS', 'BA', 'NIL Cost']]


def rank_hitters_by_value(df_hitters: pd.DataFrame) -> pd.DataFrame:
    """Rank hitters by value (OPS per $1M)."""
    df = df_hitters[['Player Name', 'Team', 'Position', 'OPS', 'BA', 'NIL Cost']].copy()
    df['Value Score'] = df.apply(lambda row: safe_value_score(row['OPS'], row['NIL Cost']), axis=1)
    df = df.dropna(subset=['Value Score'])
    df = df.sort_values('Value Score', ascending=False).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Player Name', 'Team', 'Position', 'OPS', 'NIL Cost', 'Value Score']].head(50)


# ============================================================
# PITCHER RANKINGS
# ============================================================

def create_pitcher_rankings() -> pd.DataFrame:
    """
    Create comprehensive rankings for all pitchers.
    
    Returns:
        pd.DataFrame: All pitchers ranked by various metrics
    """
    all_players_dict = get_all_players()
    pitchers = []
    
    for team, players in all_players_dict.items():
        for player_name in players:
            if team_stats.get_player_type(player_name) == "Pitcher":
                stats = player_stats.get_all_pitching_stats(player_name)
                nil_cost = value_players.get_player_salary(player_name)
                
                if stats:
                    pitchers.append({
                        'Player Name': player_name,
                        'Team': team,
                        'Games Played': stats.get('appearances', 0),
                        'Innings Pitched': stats.get('innings_pitched', 0),
                        'Earned Runs': stats.get('earned_runs', 0),
                        'Walks': stats.get('walks', 0),
                        'Strikeouts': stats.get('strikeouts', 0),
                        'Hits Allowed': stats.get('hits_allowed', 0),
                        'Home Runs Allowed': stats.get('home_runs_allowed', 0),
                        'Wins': stats.get('wins', 0),
                        'Losses': stats.get('losses', 0),
                        'Saves': stats.get('saves', 0),
                        'ERA': stats.get('earned_run_average', 0),
                        'WHIP': stats.get('whip', 0),
                        'K/BB': stats.get('k_bb_ratio', 0),
                        'K%': stats.get('strikeout_rate', 0),
                        'BB%': stats.get('walk_rate', 0),
                        'HR Rate': stats.get('home_run_rate', 0),
                        'IP/App': stats.get('innings_per_appearance', 0),
                        'NIL Cost': nil_cost,
                    })
    
    return pd.DataFrame(pitchers)


def rank_pitchers_by_era(df_pitchers: pd.DataFrame) -> pd.DataFrame:
    """Rank pitchers by ERA (lower is better)."""
    df = df_pitchers[['Player Name', 'Team', 'ERA', 'WHIP', 'K/BB', 'Strikeouts', 'Wins', 'NIL Cost']].copy()
    df = df.sort_values('ERA', ascending=True).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Player Name', 'Team', 'ERA', 'WHIP', 'K/BB', 'Strikeouts', 'Wins', 'NIL Cost']]


def rank_pitchers_by_whip(df_pitchers: pd.DataFrame) -> pd.DataFrame:
    """Rank pitchers by WHIP (lower is better)."""
    df = df_pitchers[['Player Name', 'Team', 'WHIP', 'ERA', 'K/BB', 'Strikeouts', 'NIL Cost']].copy()
    df = df.sort_values('WHIP', ascending=True).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Player Name', 'Team', 'WHIP', 'ERA', 'K/BB', 'Strikeouts', 'NIL Cost']]


def rank_pitchers_by_k_bb(df_pitchers: pd.DataFrame) -> pd.DataFrame:
    """Rank pitchers by K/BB ratio (higher is better)."""
    df = df_pitchers[['Player Name', 'Team', 'K/BB', 'ERA', 'WHIP', 'Strikeouts', 'NIL Cost']].copy()
    df = df.sort_values('K/BB', ascending=False).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Player Name', 'Team', 'K/BB', 'ERA', 'WHIP', 'Strikeouts', 'NIL Cost']]


def rank_pitchers_by_k(df_pitchers: pd.DataFrame) -> pd.DataFrame:
    """Rank pitchers by Strikeouts."""
    df = df_pitchers[['Player Name', 'Team', 'Strikeouts', 'ERA', 'WHIP', 'K/BB', 'Innings Pitched', 'NIL Cost']].copy()
    df = df.sort_values('Strikeouts', ascending=False).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Player Name', 'Team', 'Strikeouts', 'ERA', 'WHIP', 'K/BB', 'Innings Pitched', 'NIL Cost']]


def rank_pitchers_by_value(df_pitchers: pd.DataFrame) -> pd.DataFrame:
    """Rank pitchers by value ((10-ERA) per $1M)."""
    df = df_pitchers[['Player Name', 'Team', 'ERA', 'WHIP', 'NIL Cost']].copy()
    df['Value Score'] = df.apply(lambda row: safe_value_score((10 - row['ERA']), row['NIL Cost']), axis=1)
    df = df.dropna(subset=['Value Score'])
    df = df.sort_values('Value Score', ascending=False).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Player Name', 'Team', 'ERA', 'WHIP', 'NIL Cost', 'Value Score']].head(50)


# ============================================================
# DISPLAY FUNCTIONS
# ============================================================

def display_top_hitters(df_hitters: pd.DataFrame, limit: int = 10) -> None:
    """Display top hitters by OPS."""
    print(f"\n{'='*120}")
    print(f"{'TOP HITTERS (by OPS)':-^120}")
    print(f"{'='*120}\n")
    df_top = rank_hitters_by_ops(df_hitters).head(limit)
    print(df_top.to_string(index=False))
    print()


def display_top_pitchers(df_pitchers: pd.DataFrame, limit: int = 10) -> None:
    """Display top pitchers by ERA."""
    print(f"\n{'='*120}")
    print(f"{'TOP PITCHERS (by ERA - Lower is Better)':-^120}")
    print(f"{'='*120}\n")
    df_top = rank_pitchers_by_era(df_pitchers).head(limit)
    print(df_top.to_string(index=False))
    print()


# ============================================================
# MAIN EXPORT FUNCTION
# ============================================================

def export_player_rankings(output_path: str = "player_rankings.xlsx") -> bool:
    """
    Generate comprehensive player rankings and export to Excel.
    
    Args:
        output_path (str): Path to save the Excel file
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        print(f"\n{'='*80}")
        print("GENERATING COMPREHENSIVE PLAYER RANKINGS")
        print(f"{'='*80}\n")
        
        print("Collecting hitter data...", end=" ", flush=True)
        df_hitters = create_hitter_rankings()
        print(f"✓ ({len(df_hitters)} hitters found)")
        
        print("Collecting pitcher data...", end=" ", flush=True)
        df_pitchers = create_pitcher_rankings()
        print(f"✓ ({len(df_pitchers)} pitchers found)")
        
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            print("\nGenerating ranking sheets...")
            
            # Hitter rankings
            print("  Generating hitter rankings...", end=" ", flush=True)
            rank_hitters_by_ops(df_hitters).to_excel(writer, sheet_name='Hitters by OPS', index=False)
            rank_hitters_by_ba(df_hitters).to_excel(writer, sheet_name='Hitters by BA', index=False)
            rank_hitters_by_hr(df_hitters).to_excel(writer, sheet_name='Hitters by HR', index=False)
            rank_hitters_by_rbi(df_hitters).to_excel(writer, sheet_name='Hitters by RBI', index=False)
            rank_hitters_by_value(df_hitters).to_excel(writer, sheet_name='Best Value Hitters', index=False)
            print("✓")
            
            # Pitcher rankings
            print("  Generating pitcher rankings...", end=" ", flush=True)
            rank_pitchers_by_era(df_pitchers).to_excel(writer, sheet_name='Pitchers by ERA', index=False)
            rank_pitchers_by_whip(df_pitchers).to_excel(writer, sheet_name='Pitchers by WHIP', index=False)
            rank_pitchers_by_k_bb(df_pitchers).to_excel(writer, sheet_name='Pitchers by K-BB', index=False)
            rank_pitchers_by_k(df_pitchers).to_excel(writer, sheet_name='Pitchers by K', index=False)
            rank_pitchers_by_value(df_pitchers).to_excel(writer, sheet_name='Best Value Pitchers', index=False)
            print("✓")
            
            # Full data
            print("  Exporting full player data...", end=" ", flush=True)
            df_hitters.to_excel(writer, sheet_name='All Hitters', index=False)
            df_pitchers.to_excel(writer, sheet_name='All Pitchers', index=False)
            print("✓")
        
        print(f"\n{'='*80}")
        print(f"✓ Player rankings exported to: {output_path}")
        print(f"{'='*80}\n")
        return True
    
    except Exception as e:
        print(f"✗ Error during ranking generation: {e}")
        import traceback
        traceback.print_exc()
        return False


def display_player_rankings() -> None:
    """Display top rankings in terminal."""
    print(f"\n{'='*80}")
    print("PLAYER RANKINGS SUMMARY")
    print(f"{'='*80}")
    
    print("\nCollecting player data...", end=" ", flush=True)
    df_hitters = create_hitter_rankings()
    df_pitchers = create_pitcher_rankings()
    print("✓")
    
    display_top_hitters(df_hitters, 10)
    display_top_pitchers(df_pitchers, 10)


# ============================================================
# MAIN EXECUTION
# ============================================================

if __name__ == "__main__":
    import sys
    
    # Allow custom output path via command line argument
    output_file = sys.argv[1] if len(sys.argv) > 1 else "player_rankings.xlsx"
    
    # Display summary
    display_player_rankings()
    
    # Export to Excel
    export_player_rankings(output_file)
