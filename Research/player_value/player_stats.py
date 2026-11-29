"""
Player Statistics Module

Provides methods to retrieve and calculate comprehensive baseball statistics
for hitters and pitchers, including batting average, on-base percentage,
slugging percentage, ERA, strikeout rates, and many other metrics.

Data source: FictionalSEC2026.xlsx
"""

import pandas as pd
from pathlib import Path
from typing import Dict, Optional


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
EXCEL_PATH = BASE_DIR.parents[1] / "Data" / "FictionalSEC2026.xlsx"


# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def normalized_name_matches(names: pd.Series, name: str) -> pd.Series:
    """Match a complete name literally, ignoring case and surrounding whitespace."""
    return names.astype('string').str.strip().str.casefold().eq(name.strip().casefold()).fillna(False)


def read_stats_sheet(sheet_name: str, excel_path=None) -> pd.DataFrame:
    """Read the 2026 season that corresponds to the All2026 NIL roster."""
    df = pd.read_excel(EXCEL_PATH if excel_path is None else excel_path, sheet_name=sheet_name)
    return df.loc[pd.to_numeric(df['Season'], errors='coerce').eq(2026)]


def _innings_as_decimal(value) -> Optional[float]:
    """Convert baseball IP notation (.1/.2 outs) to fractional innings."""
    ip = safe_float(value)
    if ip is None:
        return None
    whole = int(ip)
    outs = round((ip - whole) * 10)
    return whole + outs / 3


def safe_float(value) -> Optional[float]:
    """
    Safely convert a value to float, handling strings with commas and NaN.
    
    Args:
        value: Value to convert
        
    Returns:
        float or None if the value is NaN or cannot be converted
    """
    if pd.isna(value):
        return None
    try:
        if isinstance(value, str):
            return float(value.replace(',', ''))
        return float(value)
    except (ValueError, AttributeError):
        return None


def safe_int(value) -> Optional[int]:
    """
    Safely convert a value to int, handling strings with commas and NaN.
    
    Args:
        value: Value to convert
        
    Returns:
        int or None if the value is NaN or cannot be converted
    """
    if pd.isna(value):
        return None
    try:
        if isinstance(value, str):
            return int(value.replace(',', ''))
        return int(value)
    except (ValueError, AttributeError):
        return None


# ============================================================
# BATTING STATISTICS METHODS
# ============================================================

def get_batting_stats(player_name: str) -> Optional[Dict]:
    """
    Retrieve comprehensive batting statistics for a player.
    
    Args:
        player_name (str): Player name as it appears in the database
        
    Returns:
        Dict: Dictionary containing all batting statistics, or None if not found
    """
    try:
        df = read_stats_sheet('Hitting')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            print(f"Player '{player_name}' not found in hitting statistics.")
            return None
        
        player = player.iloc[0]
        
        stats = {
            'name': player['NCAAName'],
            'team': player['Team'],
            'year': player['Yr'],
            'position': player['Pos'],
            'bats_throws': player['B/T'],
            'raw': player.to_dict()
        }
        
        return stats
    except Exception as e:
        print(f"Error retrieving batting stats: {e}")
        return None


def calculate_batting_average(player_name: str) -> Optional[float]:
    """
    Calculate batting average (H / AB) for a player.
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: Batting average (e.g., 0.325 for .325), or None if calculation not possible
    """
    try:
        df = read_stats_sheet('Hitting')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            return None
        
        player = player.iloc[0]
        hits = safe_float(player['H'])
        at_bats = safe_float(player['AB'])
        
        if hits is None or at_bats is None or at_bats == 0:
            return None
        
        return round(hits / at_bats, 3)
    except Exception as e:
        print(f"Error calculating batting average: {e}")
        return None


def calculate_on_base_percentage(player_name: str) -> Optional[float]:
    """
    Calculate on-base percentage (OBP).
    OBP = (H + BB + HBP) / (AB + BB + HBP + SF)
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: On-base percentage, or None if calculation not possible
    """
    try:
        df = read_stats_sheet('Hitting')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            return None
        
        player = player.iloc[0]
        
        hits = safe_float(player['H']) or 0
        walks = safe_float(player['BB']) or 0
        hbp = safe_float(player['HBP']) or 0
        at_bats = safe_float(player['AB']) or 0
        sf = safe_float(player['SF']) or 0
        
        denominator = at_bats + walks + hbp + sf
        
        if denominator == 0:
            return None
        
        obp = (hits + walks + hbp) / denominator
        return round(obp, 3)
    except Exception as e:
        print(f"Error calculating OBP: {e}")
        return None


def calculate_slugging_percentage(player_name: str) -> Optional[float]:
    """
    Calculate slugging percentage (SLG).
    SLG = TB / AB (Total Bases / At Bats)
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: Slugging percentage, or None if calculation not possible
    """
    try:
        df = read_stats_sheet('Hitting')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            return None
        
        player = player.iloc[0]
        
        tb = safe_float(player['TB']) or 0
        at_bats = safe_float(player['AB']) or 0
        
        if at_bats == 0:
            return None
        
        slg = tb / at_bats
        return round(slg, 3)
    except Exception as e:
        print(f"Error calculating slugging percentage: {e}")
        return None


def calculate_ops(player_name: str) -> Optional[float]:
    """
    Calculate OPS (On-Base Plus Slugging).
    OPS = OBP + SLG
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: OPS, or None if calculation not possible
    """
    try:
        obp = calculate_on_base_percentage(player_name)
        slg = calculate_slugging_percentage(player_name)
        
        if obp is None or slg is None:
            return None
        
        return round(obp + slg, 3)
    except Exception as e:
        print(f"Error calculating OPS: {e}")
        return None


def calculate_strikeout_rate(player_name: str) -> Optional[float]:
    """
    Calculate strikeout rate (K / AB).
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: Strikeout rate, or None if calculation not possible
    """
    try:
        df = read_stats_sheet('Hitting')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            return None
        
        player = player.iloc[0]
        
        strikeouts = safe_float(player['K']) or 0
        at_bats = safe_float(player['AB']) or 0
        
        if at_bats == 0:
            return None
        
        k_rate = strikeouts / at_bats
        return round(k_rate, 3)
    except Exception as e:
        print(f"Error calculating strikeout rate: {e}")
        return None


def calculate_walk_rate(player_name: str) -> Optional[float]:
    """
    Calculate walk rate (BB / AB).
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: Walk rate, or None if calculation not possible
    """
    try:
        df = read_stats_sheet('Hitting')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            return None
        
        player = player.iloc[0]
        
        walks = safe_float(player['BB']) or 0
        at_bats = safe_float(player['AB']) or 0
        
        if at_bats == 0:
            return None
        
        bb_rate = walks / at_bats
        return round(bb_rate, 3)
    except Exception as e:
        print(f"Error calculating walk rate: {e}")
        return None


def calculate_isolated_power(player_name: str) -> Optional[float]:
    """
    Calculate isolated power (ISO).
    ISO = SLG - BA (Slugging Percentage - Batting Average)
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: Isolated power, or None if calculation not possible
    """
    try:
        ba = calculate_batting_average(player_name)
        slg = calculate_slugging_percentage(player_name)
        
        if ba is None or slg is None:
            return None
        
        iso = slg - ba
        return round(iso, 3)
    except Exception as e:
        print(f"Error calculating isolated power: {e}")
        return None


def calculate_home_run_rate(player_name: str) -> Optional[float]:
    """
    Calculate home run rate (HR / AB).
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: Home run rate, or None if calculation not possible
    """
    try:
        df = read_stats_sheet('Hitting')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            return None
        
        player = player.iloc[0]
        
        hrs = safe_float(player['HR']) or 0
        at_bats = safe_float(player['AB']) or 0
        
        if at_bats == 0:
            return None
        
        hr_rate = hrs / at_bats
        return round(hr_rate, 3)
    except Exception as e:
        print(f"Error calculating home run rate: {e}")
        return None


def get_all_batting_stats(player_name: str) -> Optional[Dict]:
    """
    Get all calculated batting statistics for a player.
    
    Args:
        player_name (str): Player name
        
    Returns:
        Dict: Dictionary with all batting stats, or None if player not found
    """
    try:
        df = read_stats_sheet('Hitting')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            print(f"Player '{player_name}' not found.")
            return None
        
        player = player.iloc[0]
        
        return {
            'name': player['NCAAName'],
            'team': player['Team'],
            'year': player['Yr'],
            'position': player['Pos'],
            'games_played': safe_int(player['GP']),
            'at_bats': safe_int(player['AB']),
            'hits': safe_int(player['H']),
            'doubles': safe_int(player['2B']),
            'triples': safe_int(player['3B']),
            'home_runs': safe_int(player['HR']),
            'rbis': safe_int(player['RBI']),
            'runs': safe_int(player['R']),
            'walks': safe_int(player['BB']),
            'strikeouts': safe_int(player['K']),
            'stolen_bases': safe_int(player['SB']),
            'batting_average': calculate_batting_average(player_name),
            'on_base_percentage': calculate_on_base_percentage(player_name),
            'slugging_percentage': calculate_slugging_percentage(player_name),
            'ops': calculate_ops(player_name),
            'isolated_power': calculate_isolated_power(player_name),
            'strikeout_rate': calculate_strikeout_rate(player_name),
            'walk_rate': calculate_walk_rate(player_name),
            'home_run_rate': calculate_home_run_rate(player_name),
        }
    except Exception as e:
        print(f"Error retrieving all batting stats: {e}")
        return None


# ============================================================
# PITCHING STATISTICS METHODS
# ============================================================

def get_pitching_stats(player_name: str) -> Optional[Dict]:
    """
    Retrieve comprehensive pitching statistics for a player.
    
    Args:
        player_name (str): Player name
        
    Returns:
        Dict: Dictionary containing pitching statistics, or None if not found
    """
    try:
        df = read_stats_sheet('Pitching')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            print(f"Player '{player_name}' not found in pitching statistics.")
            return None
        
        player = player.iloc[0]
        
        stats = {
            'name': player['NCAAName'],
            'team': player['Team'],
            'year': player['Yr'],
            'bats_throws': player['B/T'],
            'raw': player.to_dict()
        }
        
        return stats
    except Exception as e:
        print(f"Error retrieving pitching stats: {e}")
        return None


def calculate_era(player_name: str) -> Optional[float]:
    """
    Retrieve ERA (Earned Run Average) for a pitcher.
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: ERA, or None if not found
    """
    try:
        df = read_stats_sheet('Pitching')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            return None
        
        player = player.iloc[0]
        era = player['ERA']
        
        if pd.isna(era):
            return None
        
        return round(float(era), 2)
    except Exception as e:
        print(f"Error retrieving ERA: {e}")
        return None


def calculate_strikeout_to_walk_ratio(player_name: str) -> Optional[float]:
    """
    Calculate K/BB ratio for a pitcher.
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: K/BB ratio, or None if calculation not possible
    """
    try:
        df = read_stats_sheet('Pitching')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            return None
        
        player = player.iloc[0]
        
        strikeouts = safe_float(player['SO']) or 0
        walks = safe_float(player['BB']) or 0
        
        if walks == 0:
            return None
        
        k_bb_ratio = strikeouts / walks
        return round(k_bb_ratio, 2)
    except Exception as e:
        print(f"Error calculating K/BB ratio: {e}")
        return None


def calculate_whip(player_name: str) -> Optional[float]:
    """
    Calculate WHIP (Walks + Hits per Innings Pitched).
    WHIP = (H + BB) / IP
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: WHIP, or None if calculation not possible
    """
    try:
        df = read_stats_sheet('Pitching')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            return None
        
        player = player.iloc[0]
        
        hits = safe_float(player['H']) or 0
        walks = safe_float(player['BB']) or 0
        ip = _innings_as_decimal(player['IP']) or 0
        
        if ip == 0:
            return None
        
        whip = (hits + walks) / ip
        return round(whip, 2)
    except Exception as e:
        print(f"Error calculating WHIP: {e}")
        return None


def calculate_strikeout_rate_pitching(player_name: str) -> Optional[float]:
    """
    Calculate strikeout rate for pitcher (SO / BF, strikeouts per batter faced).
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: Strikeout rate, or None if calculation not possible
    """
    try:
        df = read_stats_sheet('Pitching')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            return None
        
        player = player.iloc[0]
        
        strikeouts = safe_float(player['SO']) or 0
        batters_faced = safe_float(player['BF']) or 0
        
        if batters_faced == 0:
            return None
        
        k_rate = strikeouts / batters_faced
        return round(k_rate, 3)
    except Exception as e:
        print(f"Error calculating strikeout rate: {e}")
        return None


def calculate_walk_rate_pitching(player_name: str) -> Optional[float]:
    """
    Calculate walk rate for pitcher (BB / BF, walks per batter faced).
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: Walk rate, or None if calculation not possible
    """
    try:
        df = read_stats_sheet('Pitching')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            return None
        
        player = player.iloc[0]
        
        walks = safe_float(player['BB']) or 0
        batters_faced = safe_float(player['BF']) or 0
        
        if batters_faced == 0:
            return None
        
        bb_rate = walks / batters_faced
        return round(bb_rate, 3)
    except Exception as e:
        print(f"Error calculating walk rate: {e}")
        return None


def calculate_home_run_rate_pitching(player_name: str) -> Optional[float]:
    """
    Calculate home run rate for pitcher (HR-A / BF).
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: Home run rate, or None if calculation not possible
    """
    try:
        df = read_stats_sheet('Pitching')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            return None
        
        player = player.iloc[0]
        
        hrs_allowed = safe_float(player['HR-A']) or 0
        batters_faced = safe_float(player['BF']) or 0
        
        if batters_faced == 0:
            return None
        
        hr_rate = hrs_allowed / batters_faced
        return round(hr_rate, 3)
    except Exception as e:
        print(f"Error calculating home run rate: {e}")
        return None


def calculate_innings_per_appearance(player_name: str) -> Optional[float]:
    """
    Calculate innings pitched per appearance (IP / App).
    
    Args:
        player_name (str): Player name
        
    Returns:
        float: Innings per appearance, or None if calculation not possible
    """
    try:
        df = read_stats_sheet('Pitching')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            return None
        
        player = player.iloc[0]
        
        ip = _innings_as_decimal(player['IP']) or 0
        appearances = safe_float(player['App']) or 0
        
        if appearances == 0:
            return None
        
        ip_per_app = ip / appearances
        return round(ip_per_app, 2)
    except Exception as e:
        print(f"Error calculating innings per appearance: {e}")
        return None


def get_all_pitching_stats(player_name: str) -> Optional[Dict]:
    """
    Get all calculated pitching statistics for a player.
    
    Args:
        player_name (str): Player name
        
    Returns:
        Dict: Dictionary with all pitching stats, or None if player not found
    """
    try:
        df = read_stats_sheet('Pitching')
        player = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if player.empty:
            print(f"Player '{player_name}' not found.")
            return None
        
        player = player.iloc[0]
        
        return {
            'name': player['NCAAName'],
            'team': player['Team'],
            'year': player['Yr'],
            'appearances': safe_int(player['App']),
            'starts': safe_int(player['GS']),
            'innings_pitched': safe_float(player['IP']),
            'earned_run_average': calculate_era(player_name),
            'wins': safe_int(player['W']),
            'losses': safe_int(player['L']),
            'saves': safe_int(player['SV']),
            'complete_games': safe_int(player['CG']),
            'shutouts': safe_int(player['SHO']),
            'hits_allowed': safe_int(player['H']),
            'runs_allowed': safe_int(player['R']),
            'earned_runs': safe_int(player['ER']),
            'walks': safe_int(player['BB']),
            'strikeouts': safe_int(player['SO']),
            'home_runs_allowed': safe_int(player['HR-A']),
            'batters_faced': safe_int(player['BF']),
            'wild_pitches': safe_int(player['WP']),
            'hit_by_pitch': safe_int(player['HB']),
            'pitches_thrown': safe_int(player['Pitches']),
            'whip': calculate_whip(player_name),
            'k_bb_ratio': calculate_strikeout_to_walk_ratio(player_name),
            'strikeout_rate': calculate_strikeout_rate_pitching(player_name),
            'walk_rate': calculate_walk_rate_pitching(player_name),
            'home_run_rate': calculate_home_run_rate_pitching(player_name),
            'innings_per_appearance': calculate_innings_per_appearance(player_name),
        }
    except Exception as e:
        print(f"Error retrieving all pitching stats: {e}")
        return None


# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def compare_batting_stats(player1: str, player2: str) -> Optional[Dict]:
    """
    Compare batting statistics between two players.
    
    Args:
        player1 (str): First player name
        player2 (str): Second player name
        
    Returns:
        Dict: Comparison dictionary, or None if either player not found
    """
    stats1 = get_all_batting_stats(player1)
    stats2 = get_all_batting_stats(player2)
    
    if stats1 is None or stats2 is None:
        return None
    
    return {
        'player1': stats1,
        'player2': stats2,
    }


def compare_pitching_stats(player1: str, player2: str) -> Optional[Dict]:
    """
    Compare pitching statistics between two players.
    
    Args:
        player1 (str): First player name
        player2 (str): Second player name
        
    Returns:
        Dict: Comparison dictionary, or None if either player not found
    """
    stats1 = get_all_pitching_stats(player1)
    stats2 = get_all_pitching_stats(player2)
    
    if stats1 is None or stats2 is None:
        return None
    
    return {
        'player1': stats1,
        'player2': stats2,
    }


if __name__ == "__main__":
    # Example usage
    print("=== Player Stats Module ===\n")
    
    # Test batting stats
    print("BATTING STATS EXAMPLE:")
    batting = get_all_batting_stats("Brandon McCraine")
    if batting:
        print(f"\n{batting['name']} ({batting['team']})")
        print(f"  Batting Average: {batting['batting_average']}")
        print(f"  On-Base %: {batting['on_base_percentage']}")
        print(f"  Slugging %: {batting['slugging_percentage']}")
        print(f"  OPS: {batting['ops']}")
        print(f"  Isolated Power: {batting['isolated_power']}")
    
    # Test pitching stats
    print("\n\nPITCHING STATS EXAMPLE:")
    pitching = get_all_pitching_stats("Alex Petrovic")
    if pitching:
        print(f"\n{pitching['name']} ({pitching['team']})")
        print(f"  ERA: {pitching['earned_run_average']}")
        print(f"  WHIP: {pitching['whip']}")
        print(f"  K/BB Ratio: {pitching['k_bb_ratio']}")
        print(f"  Strikeout Rate: {pitching['strikeout_rate']}")
        print(f"  Innings Per Appearance: {pitching['innings_per_appearance']}")
