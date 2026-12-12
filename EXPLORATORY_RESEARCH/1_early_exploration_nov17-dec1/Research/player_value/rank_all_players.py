"""
Overall Player Ranker

Ranks all players across all teams by various statistics.
Creates comprehensive rankings for hitters and pitchers.
Includes performance metrics and value analysis.

Data source: FictionalSEC2026.xlsx via previous modules
"""

import pandas as pd
from pathlib import Path
from typing import Optional, List, Dict
import team_stats
import player_stats
import value_players
import quality_analysis as quality
import numpy as np


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
EXCEL_PATH = BASE_DIR.parents[1] / "Data" / "FictionalSEC2026.xlsx"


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
    """Compatibility wrapper: metric must now be a 0-100 quality score."""
    try:
        cost = float(str(nil_cost).strip().replace('$', '').replace(',', ''))
    except (TypeError, ValueError):
        return float('nan')
    return float(quality.draft_value(pd.Series([metric]), pd.Series([cost])).iloc[0])


# ============================================================
# HITTER RANKINGS
# ============================================================

def create_hitter_rankings() -> pd.DataFrame:
    """
    Create comprehensive rankings for all hitters.
    
    Returns:
        pd.DataFrame: All hitters ranked by various metrics
    """
    return quality.load_analysis(EXCEL_PATH)[1]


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
    """Rank quality with a bounded affordability adjustment."""
    df = df_hitters.copy()
    df["Draft Value"] = quality.draft_value(df["Hitter Score"], df["NIL Cost"])
    df["Value Score"] = df["Draft Value"]
    df = df.dropna(subset=["Draft Value"]).sort_values("Draft Value", ascending=False).reset_index(drop=True)
    df["Rank"] = df["Draft Value"].rank(ascending=False, method="min").astype(int)
    return df.head(50)


# ============================================================
# PITCHER RANKINGS
# ============================================================

def create_pitcher_rankings() -> pd.DataFrame:
    """
    Create comprehensive rankings for all pitchers.
    
    Returns:
        pd.DataFrame: All pitchers ranked by various metrics
    """
    return quality.load_analysis(EXCEL_PATH)[2]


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
    """Rank quality with a bounded affordability adjustment."""
    df = df_pitchers.copy()
    df["Draft Value"] = quality.draft_value(df["Pitcher Score"], df["NIL Cost"])
    df["Value Score"] = df["Draft Value"]
    df = df.dropna(subset=["Draft Value"]).sort_values("Draft Value", ascending=False).reset_index(drop=True)
    df["Rank"] = df["Draft Value"].rank(ascending=False, method="min").astype(int)
    return df.head(50)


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

def validate_analysis(hitters, pitchers, sheets):
    for frame, score in [(hitters, 'Hitter Score'), (pitchers, 'Pitcher Score')]:
        if not np.isfinite(frame[score]).all():
            raise ValueError(f'Nonfinite {score}')
        for col in frame.select_dtypes(include='number'):
            if np.isinf(frame[col]).any():
                raise ValueError(f'Infinite values in {col}')
    if (hitters.loc[hitters.Qualified, 'At Bats'] < quality.HITTER_MIN_AB).any():
        raise ValueError('Unqualified hitter in main leaderboard')
    if (pitchers.loc[pitchers.Qualified, 'IP Decimal'] < quality.PITCHER_MIN_IP).any():
        raise ValueError('Unqualified pitcher in main leaderboard')
    teams = sheets['Team Depth and Resilience']
    if not teams['Roster Valid (36)'].all() or not teams['Remaining Players'].eq(18).all():
        raise ValueError('Assignment requires 36 original players and 18 retained players')
    if not np.isfinite(teams.select_dtypes(include='number')).all().all():
        raise ValueError('Missing or infinite team metrics')


def print_verification(hitters, pitchers, sheets):
    for label, frame, columns in [
        ('QUALIFIED HITTERS', hitters, ['Player Name','Team','At Bats','OPS','Adjusted OPS','Hitter Score']),
        ('QUALIFIED PITCHERS', pitchers, ['Player Name','Team','IP Decimal','ERA','Adjusted ERA','Pitcher Score'])]:
        print('\nTOP 20 ' + label)
        print(frame[frame.Qualified].sort_values(columns[-1], ascending=False)[columns].head(20).to_string(index=False))
    print('\nTEAM MANAGEMENT RANKINGS AND ELITE / TOP-QUARTILE COUNTS')
    print(sheets['Team Management Rankings'].to_string(index=False))
    teams = sheets['Team Depth and Resilience']
    print('\nDATA COVERAGE: missing-stat players by team')
    print(teams[['Team','Missing Stats','Elite Hitters','Elite Pitchers',
                 'Top 25% Hitters','Top 25% Pitchers']].to_string(index=False))


def with_playing_time(leaderboard, full):
    columns = [c for c in ['At Bats','Innings Pitched','Qualified','Reliability']
               if c in full and c not in leaderboard]
    return leaderboard.merge(full[['Player Name', *columns]], on='Player Name', how='left', validate='one_to_one')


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
        roster, df_hitters, df_pitchers = quality.load_analysis(EXCEL_PATH)
        print(f"✓ ({len(df_hitters)} hitters found)")
        
        print("Collecting pitcher data...", end=" ", flush=True)
        # Pitchers were loaded in the same bulk read as hitters.
        print(f"✓ ({len(df_pitchers)} pitchers found)")
        
        improved = quality.improved_sheets(roster, df_hitters, df_pitchers)
        validate_analysis(df_hitters, df_pitchers, improved)
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            for name, frame in improved.items():
                frame.to_excel(writer, sheet_name=name, index=False)
            print("\nGenerating ranking sheets...")
            
            # Hitter rankings
            print("  Generating hitter rankings...", end=" ", flush=True)
            with_playing_time(rank_hitters_by_ops(df_hitters), df_hitters).to_excel(writer, sheet_name='Hitters by OPS', index=False)
            with_playing_time(rank_hitters_by_ba(df_hitters), df_hitters).to_excel(writer, sheet_name='Hitters by BA', index=False)
            with_playing_time(rank_hitters_by_hr(df_hitters), df_hitters).to_excel(writer, sheet_name='Hitters by HR', index=False)
            with_playing_time(rank_hitters_by_rbi(df_hitters), df_hitters).to_excel(writer, sheet_name='Hitters by RBI', index=False)
            rank_hitters_by_value(df_hitters).to_excel(writer, sheet_name='Best Value Hitters', index=False)
            print("✓")
            
            # Pitcher rankings
            print("  Generating pitcher rankings...", end=" ", flush=True)
            with_playing_time(rank_pitchers_by_era(df_pitchers), df_pitchers).to_excel(writer, sheet_name='Pitchers by ERA', index=False)
            with_playing_time(rank_pitchers_by_whip(df_pitchers), df_pitchers).to_excel(writer, sheet_name='Pitchers by WHIP', index=False)
            with_playing_time(rank_pitchers_by_k_bb(df_pitchers), df_pitchers).to_excel(writer, sheet_name='Pitchers by K-BB', index=False)
            with_playing_time(rank_pitchers_by_k(df_pitchers), df_pitchers).to_excel(writer, sheet_name='Pitchers by K', index=False)
            rank_pitchers_by_value(df_pitchers).to_excel(writer, sheet_name='Best Value Pitchers', index=False)
            print("✓")
            
            # Full data
            print("  Exporting full player data...", end=" ", flush=True)
            df_hitters.to_excel(writer, sheet_name='All Hitters', index=False)
            df_pitchers.to_excel(writer, sheet_name='All Pitchers', index=False)
            # Keep the existing exporter; make every data sheet navigable.
            for sheet in writer.book.worksheets:
                sheet.freeze_panes = 'C2'
                sheet.auto_filter.ref = sheet.dimensions
                for column in sheet.columns:
                    header = str(column[0].value or '')
                    longest = max(len(str(cell.value or '')) for cell in column[:100])
                    sheet.column_dimensions[column[0].column_letter].width = min(42, max(14, longest + 2))
                    for cell in column[1:]:
                        if isinstance(cell.value, float):
                            cell.number_format = ('$#,##0' if header in ('NIL Cost', 'Final Budget')
                                                  else '0.0%' if header in ('Reliability', 'K%', 'BB%', 'HR Rate',
                                                                                 'Star Concentration', 'Top 5 Concentration')
                                                  else '0.000' if header in ('OPS', 'Adjusted OPS', 'BA', 'OBP', 'SLG', 'ISO')
                                                  else '0.00')
                if sheet.title == 'Algorithm Notes':
                    sheet.column_dimensions['A'].width = 105
                    sheet.freeze_panes = 'A2'
            print("✓")
        
        print(f"\n{'='*80}")
        print_verification(df_hitters, df_pitchers, improved)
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
    
    # Collect once; print and export the same analysis.
    sys.exit(0 if export_player_rankings(output_file) else 1)
