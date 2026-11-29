import pandas as pd
from pathlib import Path
from player_stats import normalized_name_matches


# Excel file path
EXCEL_PATH = Path(__file__).resolve().parents[2] / "Data" / "FictionalSEC2026.xlsx"


def get_player_salary(player_name: str) -> float | None:
    """
    Query the Excel file to find the NIL (salary) of a given player.
    
    Args:
        player_name (str): The name of the player (e.g., "Kade Snell")
    
    Returns:
        float | None: The player's NIL cost in dollars, or None if not found
    
    Example:
        >>> salary = get_player_salary("Andreas Alvarez")
        >>> print(f"Andreas Alvarez costs ${salary:,.2f}")
    """
    try:
        # Read the All2026 sheet from the Excel file
        df = pd.read_excel(EXCEL_PATH, sheet_name='All2026')
        
        # Match the NCAA name used by the Hitting and Pitching sheets.
        matches = df[normalized_name_matches(df['NCAAName'], player_name)]
        
        if matches.empty:
            print(f"Player '{player_name}' not found in database.")
            return None
        
        if len(matches) > 1:
            print(f"Multiple players matching '{player_name}' found. Returning first match.")
        
        # Get the NIL value (first match)
        nil_value = matches.iloc[0]['NIL']
        
        if pd.isna(nil_value):
            print(f"No NIL value found for {matches.iloc[0]['NCAAName']}")
            return None
            
        return float(nil_value)
            
    except FileNotFoundError:
        print(f"Excel file not found at {EXCEL_PATH}")
        return None
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return None


if __name__ == "__main__":
    # Example usage with different players
    test_players = ["Andreas Alvarez", "Alex Petrovic", "LJ Cormier", "Unknown Player"]
    
    print("=== Player NIL Values ===\n")
    for player in test_players:
        salary = get_player_salary(player)
        if salary is not None:
            print(f"✓ {player}: ${salary:,.2f}")
        else:
            print(f"✗ {player}: Not found")
