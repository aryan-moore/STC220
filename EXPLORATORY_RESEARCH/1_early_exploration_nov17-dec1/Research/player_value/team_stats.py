"""
Team Statistics Module

Combines player stats and NIL values to create comprehensive team reports.
Outputs player information in a formatted table.

Data source: FictionalSEC2026.xlsx
"""

import pandas as pd
from pathlib import Path
from typing import Optional, List, Dict
import player_stats
import value_players


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
EXCEL_PATH = BASE_DIR.parents[1] / "Data" / "FictionalSEC2026.xlsx"


# ============================================================
# MAIN FUNCTIONS
# ============================================================

def get_team_players(team_name: str) -> Optional[List[str]]:
    """
    Get all players from a specific team.
    
    Args:
        team_name (str): Team name (e.g., "Alabama")
        
    Returns:
        List[str]: List of player names on the team, or None if team not found
    """
    try:
        # Try Hitting sheet first
        df_hitting = player_stats.read_stats_sheet('Hitting', EXCEL_PATH)
        hitting_players = df_hitting[df_hitting['Team'].str.contains(team_name, case=False, na=False)]['NCAAName'].tolist()
        
        # Try Pitching sheet
        df_pitching = player_stats.read_stats_sheet('Pitching', EXCEL_PATH)
        pitching_players = df_pitching[df_pitching['Team'].str.contains(team_name, case=False, na=False)]['NCAAName'].tolist()
        
        # Combine and remove duplicates
        all_players = list(set(hitting_players + pitching_players))
        
        if not all_players:
            print(f"No players found for team '{team_name}'")
            return None
        
        return sorted(all_players)
    
    except Exception as e:
        print(f"Error retrieving team players: {e}")
        return None


def get_player_type(player_name: str) -> str:
    """
    Determine if a player is a hitter or pitcher.
    
    Args:
        player_name (str): Player name
        
    Returns:
        str: "Hitter", "Pitcher", or "Unknown"
    """
    try:
        df_hitting = player_stats.read_stats_sheet('Hitting', EXCEL_PATH)
        # Pitchers have placeholder rows in Hitting; these are not hitter records.
        if (player_stats.normalized_name_matches(df_hitting['NCAAName'], player_name)
                & df_hitting['Pos'].ne('P')).any():
            return "Hitter"
        
        df_pitching = player_stats.read_stats_sheet('Pitching', EXCEL_PATH)
        if player_stats.normalized_name_matches(df_pitching['NCAAName'], player_name).any():
            return "Pitcher"
        
        return "Unknown"
    except:
        return "Unknown"


def get_team_stats_table(team_name: str, include_raw_stats: bool = True) -> Optional[pd.DataFrame]:
    """
    Generate a comprehensive team statistics table.
    
    Args:
        team_name (str): Team name
        include_raw_stats (bool): Whether to include raw stats (default: True)
        
    Returns:
        pd.DataFrame: Table with player info, stats, and costs, or None if error
    """
    players = get_team_players(team_name)
    
    if not players:
        return None
    
    rows = []
    
    for player_name in players:
        player_type = get_player_type(player_name)
        nil_cost = value_players.get_player_salary(player_name)
        
        row = {
            'Player Name': player_name,
            'Type': player_type,
            'NIL Cost': f"${nil_cost:,.2f}" if nil_cost is not None else "N/A"
        }
        
        # Add stats based on player type
        if player_type == "Hitter":
            stats = player_stats.get_all_batting_stats(player_name)
            if stats:
                if include_raw_stats:
                    row.update({
                        'GP': stats.get('games_played'),
                        'AB': stats.get('at_bats'),
                        'H': stats.get('hits'),
                        'HR': stats.get('home_runs'),
                        'RBI': stats.get('rbis'),
                    })
                row.update({
                    'BA': f"{stats.get('batting_average'):.3f}" if stats.get('batting_average') is not None else "N/A",
                    'OBP': f"{stats.get('on_base_percentage'):.3f}" if stats.get('on_base_percentage') is not None else "N/A",
                    'SLG': f"{stats.get('slugging_percentage'):.3f}" if stats.get('slugging_percentage') is not None else "N/A",
                    'OPS': f"{stats.get('ops'):.3f}" if stats.get('ops') is not None else "N/A",
                })
        
        elif player_type == "Pitcher":
            stats = player_stats.get_all_pitching_stats(player_name)
            if stats:
                if include_raw_stats:
                    row.update({
                        'GP': stats.get('appearances'),
                        'IP': stats.get('innings_pitched'),
                        'ER': stats.get('earned_runs'),
                        'BB': stats.get('walks'),
                        'K': stats.get('strikeouts'),
                    })
                row.update({
                    'ERA': f"{stats.get('earned_run_average'):.2f}" if stats.get('earned_run_average') is not None else "N/A",
                    'WHIP': f"{stats.get('whip'):.3f}" if stats.get('whip') is not None else "N/A",
                    'K/BB': f"{stats.get('k_bb_ratio'):.2f}" if stats.get('k_bb_ratio') is not None else "N/A",
                })
        
        rows.append(row)
    
    return pd.DataFrame(rows)


def display_team_stats(team_name: str, include_raw_stats: bool = True) -> None:
    """
    Display team statistics in a formatted table.
    
    Args:
        team_name (str): Team name
        include_raw_stats (bool): Whether to include raw stats
    """
    df = get_team_stats_table(team_name, include_raw_stats)
    
    if df is None:
        print(f"Could not retrieve stats for team '{team_name}'")
        return
    
    print(f"\n{'='*120}")
    print(f"Team Statistics: {team_name}")
    print(f"{'='*120}\n")
    
    # Display with pandas formatting
    pd.set_option('display.max_columns', None)
    pd.set_option('display.max_rows', None)
    pd.set_option('display.width', None)
    pd.set_option('display.max_colwidth', None)
    
    print(df.to_string(index=False))
    print(f"\n{'='*120}\n")


def export_team_stats_to_excel(team_name: str, output_path: str, include_raw_stats: bool = True) -> bool:
    """
    Export team statistics to an Excel file.
    
    Args:
        team_name (str): Team name
        output_path (str): Path to save Excel file
        include_raw_stats (bool): Whether to include raw stats
        
    Returns:
        bool: True if successful, False otherwise
    """
    df = get_team_stats_table(team_name, include_raw_stats)
    
    if df is None:
        print(f"Could not retrieve stats for team '{team_name}'")
        return False
    
    try:
        df.to_excel(output_path, index=False, sheet_name=team_name)
        print(f"✓ Team stats exported to {output_path}")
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
    
    print(f"\nRetrieving statistics for {team_name}...")
    
    # Display in terminal
    display_team_stats(team_name, include_raw_stats=True)
    
    # Export to Excel
    output_file = f"{team_name.replace(' ', '_')}_stats.xlsx"
    export_team_stats_to_excel(team_name, output_file, include_raw_stats=True)
