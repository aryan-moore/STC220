"""
All Teams Analysis Script

Generates comprehensive team statistics and rankings for all teams.
Creates a single Excel file with:
- Individual sheet for each team's summary
- Team rankings by various statistics
- Comparative analysis across all teams

Data source: FictionalSEC2026.xlsx
"""

import pandas as pd
from pathlib import Path
from typing import Optional, Dict, List
import team_stats
import summarize_team_stats


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
EXCEL_PATH = BASE_DIR.parents[1] / "Data" / "FictionalSEC2026.xlsx"


# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def get_all_teams() -> List[str]:
    """
    Get all unique teams from the database.
    
    Returns:
        List[str]: Sorted list of all team names
    """
    try:
        # Read from both Hitting and Pitching sheets
        df_hitting = pd.read_excel(EXCEL_PATH, sheet_name='Hitting')
        df_pitching = pd.read_excel(EXCEL_PATH, sheet_name='Pitching')
        
        teams_hitting = set(df_hitting['Team'].dropna().unique())
        teams_pitching = set(df_pitching['Team'].dropna().unique())
        
        all_teams = sorted(list(teams_hitting | teams_pitching))
        
        print(f"Found {len(all_teams)} teams")
        return all_teams
    
    except Exception as e:
        print(f"Error retrieving teams: {e}")
        return []


def create_team_rankings(all_teams: List[str]) -> pd.DataFrame:
    """
    Create a ranking of all teams by overall performance.
    
    Args:
        all_teams (List[str]): List of all team names
        
    Returns:
        pd.DataFrame: Teams ranked by OPS for hitters and ERA for pitchers
    """
    rankings = []
    
    for team in all_teams:
        summary = summarize_team_stats.get_team_summary_stats(team)
        
        if summary is None:
            continue
        
        rankings.append({
            'Team': team,
            'Total Players': summary['total_players'],
            'Hitters': summary['hitters'],
            'Pitchers': summary['pitchers'],
            'Total NIL Cost': summary['total_nil_cost'],
            'Avg BA': summary.get('avg_batting_average', 0),
            'Avg OBP': summary.get('avg_obp', 0),
            'Avg SLG': summary.get('avg_slg', 0),
            'Avg OPS': summary.get('avg_ops', 0),
            'Total HR': summary.get('total_home_runs', 0),
            'Total RBI': summary.get('total_rbis', 0),
            'Avg ERA': summary.get('avg_era', 0),
            'Avg WHIP': summary.get('avg_whip', 0),
            'Avg K/BB': summary.get('avg_k_bb', 0),
            'Total K': summary.get('total_strikeouts', 0),
        })
    
    df = pd.DataFrame(rankings)
    return df


def create_batting_rankings(rankings_df: pd.DataFrame) -> pd.DataFrame:
    """
    Create ranking by batting statistics.
    
    Args:
        rankings_df (pd.DataFrame): Team rankings dataframe
        
    Returns:
        pd.DataFrame: Teams ranked by batting OPS
    """
    df = rankings_df[['Team', 'Hitters', 'Avg BA', 'Avg OBP', 'Avg SLG', 'Avg OPS', 'Total HR', 'Total RBI']].copy()
    df = df.sort_values('Avg OPS', ascending=False).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Team', 'Hitters', 'Avg OPS', 'Avg BA', 'Avg OBP', 'Avg SLG', 'Total HR', 'Total RBI']]


def create_pitching_rankings(rankings_df: pd.DataFrame) -> pd.DataFrame:
    """
    Create ranking by pitching statistics.
    
    Args:
        rankings_df (pd.DataFrame): Team rankings dataframe
        
    Returns:
        pd.DataFrame: Teams ranked by pitching ERA (lower is better)
    """
    df = rankings_df[['Team', 'Pitchers', 'Avg ERA', 'Avg WHIP', 'Avg K/BB', 'Total K']].copy()
    df = df.sort_values('Avg ERA', ascending=True).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Team', 'Pitchers', 'Avg ERA', 'Avg WHIP', 'Avg K/BB', 'Total K']]


def create_payroll_rankings(rankings_df: pd.DataFrame) -> pd.DataFrame:
    """
    Create ranking by total NIL payroll.
    
    Args:
        rankings_df (pd.DataFrame): Team rankings dataframe
        
    Returns:
        pd.DataFrame: Teams ranked by total NIL cost
    """
    df = rankings_df[['Team', 'Total Players', 'Total NIL Cost']].copy()
    df['Avg Cost Per Player'] = df['Total NIL Cost'] / df['Total Players']
    df = df.sort_values('Total NIL Cost', ascending=False).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Team', 'Total Players', 'Total NIL Cost', 'Avg Cost Per Player']]


def create_efficiency_rankings(all_teams: List[str]) -> pd.DataFrame:
    """
    Create ranking by efficiency (performance per dollar).
    
    Args:
        all_teams (List[str]): List of all team names
        
    Returns:
        pd.DataFrame: Teams ranked by efficiency
    """
    efficiencies = []
    
    for team in all_teams:
        df = team_stats.get_team_stats_table(team, include_raw_stats=True)
        summary = summarize_team_stats.get_team_summary_stats(team)
        
        if df is None or summary is None or summary['total_nil_cost'] == 0:
            continue
        
        hitters = df[df['Type'] == 'Hitter']
        pitchers = df[df['Type'] == 'Pitcher']
        
        # Calculate offensive efficiency (avg OPS per $1M)
        avg_ops = summary.get('avg_ops', 0)
        offensive_efficiency = (avg_ops / summary['total_nil_cost']) * 1_000_000 if summary['total_nil_cost'] > 0 else 0
        
        # Calculate pitching efficiency (lower ERA is better, so (10-ERA) per $1M)
        avg_era = summary.get('avg_era', 5)
        pitching_efficiency = ((10 - avg_era) / summary['total_nil_cost']) * 1_000_000 if summary['total_nil_cost'] > 0 else 0
        
        efficiencies.append({
            'Team': team,
            'Total NIL Cost': summary['total_nil_cost'],
            'Avg OPS': summary.get('avg_ops', 0),
            'Avg ERA': summary.get('avg_era', 0),
            'Offensive Efficiency': offensive_efficiency,
            'Pitching Efficiency': pitching_efficiency,
            'Combined Efficiency': offensive_efficiency + pitching_efficiency
        })
    
    df = pd.DataFrame(efficiencies)
    df = df.sort_values('Combined Efficiency', ascending=False).reset_index(drop=True)
    df['Rank'] = range(1, len(df) + 1)
    return df[['Rank', 'Team', 'Total NIL Cost', 'Avg OPS', 'Avg ERA', 'Offensive Efficiency', 'Pitching Efficiency', 'Combined Efficiency']]


# ============================================================
# MAIN EXPORT FUNCTION
# ============================================================

def export_all_teams_analysis(output_path: str = "all_teams_analysis.xlsx") -> bool:
    """
    Generate comprehensive analysis for all teams and export to Excel.
    
    Args:
        output_path (str): Path to save the Excel file
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        all_teams = get_all_teams()
        
        if not all_teams:
            print("No teams found")
            return False
        
        print(f"\nGenerating analysis for {len(all_teams)} teams...")
        print("=" * 80)
        
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            
            # Generate summary for each team
            print("\nGenerating individual team summaries...")
            team_count = 0
            for i, team in enumerate(all_teams, 1):
                print(f"  [{i}/{len(all_teams)}] {team}...", end=" ", flush=True)
                
                summary = summarize_team_stats.get_team_summary_stats(team)
                if summary:
                    df_summary = pd.DataFrame([summary])
                    
                    # Clean sheet name (Excel has 31 char limit)
                    sheet_name = team[:31]
                    df_summary.to_excel(writer, sheet_name=sheet_name, index=False)
                    team_count += 1
                    print("✓")
                else:
                    print("✗")
            
            print(f"\nGenerated {team_count} team summaries")
            
            # Generate rankings
            print("\nGenerating team rankings...")
            rankings_df = create_team_rankings(all_teams)
            
            # Overall rankings
            df_overall = rankings_df.sort_values('Avg OPS', ascending=False).reset_index(drop=True)
            df_overall['Rank'] = range(1, len(df_overall) + 1)
            df_overall = df_overall[['Rank', 'Team', 'Total Players', 'Hitters', 'Pitchers', 'Total NIL Cost', 'Avg OPS', 'Avg ERA']]
            df_overall.to_excel(writer, sheet_name='Overall Rankings', index=False)
            print("  ✓ Overall Rankings")
            
            # Batting rankings
            df_batting = create_batting_rankings(rankings_df)
            df_batting.to_excel(writer, sheet_name='Batting Rankings', index=False)
            print("  ✓ Batting Rankings (by OPS)")
            
            # Pitching rankings
            df_pitching = create_pitching_rankings(rankings_df)
            df_pitching.to_excel(writer, sheet_name='Pitching Rankings', index=False)
            print("  ✓ Pitching Rankings (by ERA)")
            
            # Payroll rankings
            df_payroll = create_payroll_rankings(rankings_df)
            df_payroll.to_excel(writer, sheet_name='Payroll Rankings', index=False)
            print("  ✓ Payroll Rankings")
            
            # Efficiency rankings
            df_efficiency = create_efficiency_rankings(all_teams)
            df_efficiency.to_excel(writer, sheet_name='Efficiency Rankings', index=False)
            print("  ✓ Efficiency Rankings (Performance per $)")
            
            # Full comparison table
            rankings_df.to_excel(writer, sheet_name='Full Comparison', index=False)
            print("  ✓ Full Comparison Table")
        
        print("\n" + "=" * 80)
        print(f"✓ Analysis complete! Exported to: {output_path}")
        return True
    
    except Exception as e:
        print(f"✗ Error during analysis: {e}")
        import traceback
        traceback.print_exc()
        return False


# ============================================================
# MAIN EXECUTION
# ============================================================

if __name__ == "__main__":
    import sys
    
    # Allow custom output path via command line argument
    output_file = sys.argv[1] if len(sys.argv) > 1 else "all_teams_analysis.xlsx"
    
    print("\n" + "=" * 80)
    print("ALL TEAMS ANALYSIS AND RANKINGS")
    print("=" * 80)
    
    export_all_teams_analysis(output_file)
