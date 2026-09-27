"""Assignment-specific, price-independent quality and roster robustness analysis.

All constants are transparent heuristics, not fitted MLB/college projections.
See RANKING_ALGORITHMS.md for assumptions and limitations.
"""
from pathlib import Path
import re
import numpy as np
import pandas as pd

SOURCE = Path(__file__).resolve().parents[1] / 'Data' / 'FictionalSEC2026.xlsx'
HITTER_MIN_AB = 100
PITCHER_MIN_IP = 30
HITTER_PRIOR_AB = 100
PITCHER_PRIOR_IP = 30
SALARY_FLOOR = 10000
SIMULATIONS = 1000
SEED = 220


def number(df, column, default=np.nan):
    return pd.to_numeric(df[column], errors='coerce') if column in df else pd.Series(default, index=df.index)


def ratio(a, b):
    return a / b.where(b > 0)


def percentile(values, higher=True):
    # Missing observations get no demonstrated contribution, not a median bonus.
    return values.rank(pct=True, ascending=higher, method='average').fillna(0)


def adjusted(values, exposure, prior):
    valid = values.notna() & exposure.gt(0)
    mean = np.average(values[valid], weights=exposure[valid]) if valid.any() else 0.0
    reliability = exposure.fillna(0).clip(lower=0) / (exposure.fillna(0).clip(lower=0) + prior)
    return (reliability * values.fillna(mean) + (1 - reliability) * mean).where(valid), reliability


def draft_value(quality, salary):
    """Bounded quality-weighted affordability; zero never produces infinity.

    75% quality plus up to 25% additional quality-weighted affordability.
    Unknown/negative/nonfinite price is unranked, never treated as free.
    """
    quality = pd.to_numeric(quality, errors='coerce')
    salary = pd.to_numeric(salary, errors='coerce')
    affordable = 1 / (1 + np.log1p(salary.clip(lower=SALARY_FLOOR) / SALARY_FLOOR))
    return (quality * (0.75 + 0.25 * affordable)).where(
        np.isfinite(salary) & salary.ge(0) & np.isfinite(quality))


def tiers(scores, qualified, hitter):
    # Reference distribution is qualified players, separately for each discipline.
    ref = scores[qualified]
    labels = ['Weak', 'Replacement Level', 'Average / Useful' if hitter else 'Useful',
              'Strong Starter' if hitter else 'Strong', 'Elite']
    result = pd.Series('Unqualified / Limited Evidence', index=scores.index)
    if len(ref):
        cuts = ref.quantile([.25, .5, .75, .9]).to_numpy()
        result.loc[qualified] = [labels[np.searchsorted(cuts, x, side='right')] for x in ref]
    return result


def score_hitters(df):
    df = df.copy()
    ab = number(df, 'At Bats').fillna(0).clip(lower=0)
    df['Adjusted OPS'], df['Reliability'] = adjusted(number(df, 'OPS'), ab, HITTER_PRIOR_AB)
    obp, _ = adjusted(number(df, 'OBP'), ab, HITTER_PRIOR_AB)
    slg, _ = adjusted(number(df, 'SLG'), ab, HITTER_PRIOR_AB)
    contact, _ = adjusted(number(df, 'K%'), ab, HITTER_PRIOR_AB)
    # OPS dominates; correlated OBP/SLG receive only small supplementary weights.
    blend = (.50 * percentile(df['Adjusted OPS']) + .10 * percentile(obp)
             + .10 * percentile(slg) + .10 * percentile(number(df, 'Home Runs'))
             + .05 * percentile(number(df, 'RBIs')) + .05 * percentile(contact, False)
             + .10 * percentile(ab))
    complete = df[['OPS', 'OBP', 'SLG', 'K%', 'Home Runs', 'RBIs']].notna().all(axis=1)
    df['Qualified'] = ab.ge(HITTER_MIN_AB) & complete
    # Additional evidence multiplier makes a tiny-sample star speculative.
    df['Hitter Score'] = (100 * blend * np.sqrt(df['Reliability'])).where(ab.gt(0) & complete, 0)
    df['Hitter Rank'] = df['Hitter Score'].rank(ascending=False, method='min').astype(int)
    df['Quality Tier'] = tiers(df['Hitter Score'], df['Qualified'], True)
    df['Position Rank'] = df.groupby('Position')['Hitter Score'].rank(ascending=False, method='min')
    df['Draft Value'] = draft_value(df['Hitter Score'], number(df, 'NIL Cost'))
    return df


def score_pitchers(df):
    df = df.copy()
    ip = number(df, 'IP Decimal').fillna(0).clip(lower=0)
    df['Adjusted ERA'], df['Reliability'] = adjusted(number(df, 'ERA'), ip, PITCHER_PRIOR_IP)
    df['Adjusted WHIP'], _ = adjusted(number(df, 'WHIP'), ip, PITCHER_PRIOR_IP)
    # Pooled pseudo-counts avoid infinite K/BB for pitchers with zero walks.
    k, bb = number(df, 'Strikeouts').fillna(0), number(df, 'Walks').fillna(0)
    total_ip = ip.sum()
    k_prior = PITCHER_PRIOR_IP * k.sum() / total_ip if total_ip else 0
    bb_prior = PITCHER_PRIOR_IP * bb.sum() / total_ip if total_ip else 0
    df['Adjusted K/BB'] = ratio(k + k_prior, bb + bb_prior)
    k_rate, _ = adjusted(number(df, 'K%'), ip, PITCHER_PRIOR_IP)
    blend = (.35 * percentile(df['Adjusted ERA'], False)
             + .25 * percentile(df['Adjusted WHIP'], False)
             + .20 * percentile(df['Adjusted K/BB'])
             + .05 * percentile(k_rate) + .05 * percentile(k)
             + .10 * percentile(ip))
    complete = df[['ERA', 'WHIP', 'K%', 'Strikeouts', 'Walks']].notna().all(axis=1)
    df['Qualified'] = ip.ge(PITCHER_MIN_IP) & complete
    df['Pitcher Score'] = (100 * blend * np.sqrt(df['Reliability'])).where(ip.gt(0) & complete, 0)
    df['Pitcher Rank'] = df['Pitcher Score'].rank(ascending=False, method='min').astype(int)
    df['Quality Tier'] = tiers(df['Pitcher Score'], df['Qualified'], False)
    df['Role Rank'] = df.groupby('Role')['Pitcher Score'].rank(ascending=False, method='min')
    df['Draft Value'] = draft_value(df['Pitcher Score'], number(df, 'NIL Cost'))
    return df


def load_analysis(path=SOURCE):
    """Three bulk reads, exact normalized names, current-season stats only."""
    sheets = pd.read_excel(path, sheet_name=['All2026', 'Hitting', 'Pitching'])
    roster = sheets['All2026'].copy()
    for label, frame in sheets.items():
        if 'Season' in frame:
            frame = frame.loc[number(frame, 'Season').eq(2026)].copy()
        frame['Name Key'] = frame['NCAAName'].astype('string').str.strip().str.casefold()
        if frame['Name Key'].isna().any() or frame['Name Key'].duplicated().any():
            raise ValueError(f'{label}: missing or duplicate player names; resolve before ranking')
        sheets[label] = frame
    roster = sheets['All2026']
    meta = roster.set_index('Name Key')
    def base(raw):
        out = pd.DataFrame(index=raw.index)
        out['Name Key'] = raw['Name Key']
        out['Player Name'] = raw.NCAAName
        out['Stats Team'] = raw.Team
        out['Team'] = raw['Name Key'].map(meta.Team).fillna(raw.Team)
        out['On Current Roster'] = raw['Name Key'].isin(meta.index)
        out['NIL Cost'] = raw['Name Key'].map(meta.NIL)
        out['Positions Played'] = raw['Name Key'].map(meta.PositionsPlayed)
        return out
    h = sheets['Hitting']
    # Pitcher placeholders are not hitters; retain genuine two-way batting rows.
    h = h.loc[h.Pos.ne('P') | number(h, 'AB').gt(0)].copy()
    hitters = base(h)
    hitters['Position'] = h.Pos
    for target, source in {'Games Played':'GP', 'At Bats':'AB', 'Hits':'H', 'Home Runs':'HR',
                           'RBIs':'RBI', 'Runs':'R', 'Walks':'BB', 'Strikeouts':'K', 'Stolen Bases':'SB'}.items():
        hitters[target] = number(h, source).fillna(0)
    ab = hitters['At Bats']
    pa = ab + number(h, 'BB').fillna(0) + number(h, 'HBP').fillna(0) + number(h, 'SF').fillna(0)
    hitters['BA'] = ratio(number(h, 'H'), ab).round(3)
    hitters['OBP'] = ratio(number(h, 'H').fillna(0) + number(h, 'BB').fillna(0)
                            + number(h, 'HBP').fillna(0), pa).round(3)
    hitters['SLG'] = ratio(number(h, 'TB'), ab).round(3)
    hitters['OPS'] = (hitters.OBP + hitters.SLG).round(3)
    hitters['ISO'] = hitters.SLG - hitters.BA
    hitters['K%'] = ratio(hitters.Strikeouts, pa)
    hitters['BB%'] = ratio(hitters.Walks, pa)
    hitters['HR Rate'] = ratio(hitters['Home Runs'], ab)
    p = sheets['Pitching']
    pitchers = base(p)
    pitchers['Position'] = 'P'
    for target, source in {'Games Played':'App', 'Starts':'GS', 'Innings Pitched':'IP',
                           'Earned Runs':'ER', 'Walks':'BB', 'Strikeouts':'SO', 'Hits Allowed':'H',
                           'Home Runs Allowed':'HR-A', 'Wins':'W', 'Losses':'L', 'Saves':'SV',
                           'Batters Faced':'BF', 'ERA':'ERA'}.items():
        pitchers[target] = number(p, source)
    for col in ['Starts', 'Earned Runs', 'Walks', 'Strikeouts', 'Hits Allowed', 'Home Runs Allowed',
                'Wins', 'Losses', 'Saves']:
        pitchers[col] = pitchers[col].fillna(0)
    raw_ip = pitchers['Innings Pitched']
    outs = ((raw_ip % 1) * 10).round()
    if (~outs.dropna().isin([0, 1, 2])).any():
        raise ValueError('Invalid baseball innings notation')
    pitchers['IP Decimal'] = np.floor(raw_ip) + outs / 3
    ip = pitchers['IP Decimal']
    pitchers['WHIP'] = ratio(pitchers['Hits Allowed'] + pitchers.Walks, ip).round(2)
    pitchers['K/BB'] = ratio(pitchers.Strikeouts, pitchers.Walks).round(2)
    pitchers['K%'] = ratio(pitchers.Strikeouts, pitchers['Batters Faced']).round(3)
    pitchers['BB%'] = ratio(pitchers.Walks, pitchers['Batters Faced']).round(3)
    pitchers['HR Rate'] = ratio(pitchers['Home Runs Allowed'], pitchers['Batters Faced']).round(3)
    pitchers['IP/App'] = ratio(ip, pitchers['Games Played']).round(2)
    pitchers['Role'] = np.where(ratio(pitchers.Starts, pitchers['Games Played']).ge(.5), 'Starter',
                                 np.where(pitchers.Starts.ge(3), 'Swingman', 'Reliever'))
    hitters, pitchers = score_hitters(hitters), score_pitchers(pitchers)
    return roster, hitters, pitchers


def team_players(roster, hitters, pitchers):
    """One row per roster player. Two-way players use their stronger discipline."""
    frames = []
    for frame, kind, score in [(hitters, 'Hitter', 'Hitter Score'), (pitchers, 'Pitcher', 'Pitcher Score')]:
        f = frame.copy()
        f['Type'] = kind
        f['Player Quality Score'] = f[score]
        frames.append(f)
    stats = pd.concat(frames, ignore_index=True).sort_values('Player Quality Score', ascending=False)
    stats = stats.drop_duplicates('Name Key').set_index('Name Key')
    out = roster[['Name Key', 'NCAAName', 'Team', 'RosterPosition', 'PositionsPlayed', 'NIL']].copy()
    out = out.rename(columns={'NCAAName':'Player Name', 'RosterPosition':'Position',
                              'PositionsPlayed':'Positions Played', 'NIL':'NIL Cost'})
    columns = ['Type', 'At Bats', 'Innings Pitched', 'IP Decimal', 'OPS', 'ERA', 'WHIP', 'K/BB',
               'Home Runs', 'Role', 'Player Quality Score', 'Qualified', 'Quality Tier', 'Reliability']
    for col in columns:
        out[col] = out['Name Key'].map(stats[col])
    out['Stats Available'] = out['Name Key'].isin(stats.index)
    out['Type'] = out.Type.fillna(out.Position.map(lambda x: 'Pitcher' if x == 'P' else 'Hitter'))
    out['Player Quality Score'] = out['Player Quality Score'].fillna(0)
    out['Qualified'] = out.Qualified.eq(True)
    out['Quality Tier'] = out['Quality Tier'].fillna('No Current Stats')
    out['Role'] = out.Role.fillna('Unknown')
    out['Reliability'] = out.Reliability.fillna(0)
    out['Team Rank'] = out.groupby('Team')['Player Quality Score'].rank(ascending=False, method='min').astype(int)
    out['League Rank'] = out['Player Quality Score'].rank(ascending=False, method='min').astype(int)
    out['Primary Position'] = out['Positions Played'].fillna('').str.extract(r'^([A-Z0-9]+)', expand=False).fillna(out.Position)
    # Relative replacement proxy, not a recommendation to cut without role review.
    out['Cut Review'] = np.where(out['Stats Available'],
        np.where(out['Team Rank'].gt(28), 'Low quality: review role before cutting', ''),
        'Missing stats: investigate before cutting')
    return out.sort_values(['Team', 'Player Quality Score', 'Player Name'], ascending=[True, False, True])


def roster_analysis(players, simulations=SIMULATIONS, seed=SEED):
    summaries, coverage_rows = [], []
    required_positions = ['C', '1B', '2B', '3B', 'SS', 'LF', 'CF', 'RF']
    for team, f in players.groupby('Team', sort=True):
        f = f.sort_values(['Player Quality Score', 'Player Name'], ascending=[False, True]).reset_index(drop=True)
        q = f['Player Quality Score'].to_numpy(float)
        n = len(f)
        total = q.sum()
        h, p = f[f.Type.eq('Hitter')], f[f.Type.eq('Pitcher')]
        # Cut bottom eight for this stress test only, then remove ten of the 28.
        core = f.iloc[:max(n - 8, 0)]
        cq = core['Player Quality Score'].to_numpy(float)
        remove = min(10, len(core))
        rng = np.random.default_rng(seed)  # same random stream per sorted team
        weights = 1 + 3 * cq / 100  # stronger players up to 4x as likely per draw
        probabilities = weights / weights.sum() if len(weights) else weights
        outcomes, retained_h, retained_p = [], [], []
        for _ in range(simulations):
            removed = rng.choice(len(core), size=remove, replace=False, p=probabilities)
            keep = np.ones(len(core), dtype=bool)
            keep[removed] = False
            outcomes.append(cq[keep].sum())
            retained_h.append(cq[keep & core.Type.eq('Hitter').to_numpy()].sum())
            retained_p.append(cq[keep & core.Type.eq('Pitcher').to_numpy()].sum())
        covered = set()
        for _, row in f.iterrows():
            if row.Type == 'Hitter' and row.Qualified:
                covered.update(re.findall(r'\b(C|1B|2B|3B|SS|LF|CF|RF)\s+\d', str(row['Positions Played'])))
        slots = len(set(required_positions) & covered)
        starter = ((f.Role == 'Starter') & f.Qualified).sum()
        reliever = ((f.Role == 'Reliever') & f.Qualified).sum()
        balance = 100 * (slots / 8 * .7 + min(starter / 3, 1) * .2 + min(reliever / 3, 1) * .1)
        row = {'Team':team, 'Roster Players':n, 'Roster Valid (36)':n == 36,
               'Missing Stats':int((~f['Stats Available']).sum()),
               'Original Team Quality':total, 'Quality After Top 5 Loss':q[5:].sum(),
               'Quality After Top 10 Loss':q[10:].sum(),
               'Quality After 8 Cuts':cq.sum(), 'Worst Core After 8 Cuts + Top 10 Loss':cq[10:].sum(),
               'Simulated Retained Quality':float(np.mean(outcomes)),
               'Portal 10th Percentile':float(np.quantile(outcomes, .1)),
               'Retained Hitter Strength':float(np.mean(retained_h)),
               'Retained Pitching Strength':float(np.mean(retained_p)),
               'Remaining Players':len(core) - remove, 'Redraft Players':18,
               'Final Budget':3000000, 'Quality Std Dev':float(np.std(q)),
               'Star Concentration':q[:3].sum() / total if total else 0,
               'Top 5 Concentration':q[:5].sum() / total if total else 0,
               'Top 10 Player Average':float(np.mean(q[:10])) if n else 0,
               'Position Balance':balance, 'Qualified Positions Covered':slots}
        for label, group in [('Hitter', h), ('Pitcher', p)]:
            qs = group['Player Quality Score']
            row[f'Median {label} Score'] = qs.median() if len(qs) else 0
            row[f'Top 5 {label} Average'] = qs.nlargest(5).mean() if len(qs) else 0
            row[f'{label} Quality'] = qs.mean() if len(qs) else 0
            row[f'Elite {label}s'] = int(group['Quality Tier'].eq('Elite').sum())
            row[f'Top 25% {label}s'] = int(group['Quality Tier'].isin(['Elite', 'Strong', 'Strong Starter']).sum())
            for tier in ['Elite', 'Strong Starter' if label == 'Hitter' else 'Strong',
                         'Average / Useful' if label == 'Hitter' else 'Useful', 'Replacement Level',
                         'Weak', 'Unqualified / Limited Evidence', 'No Current Stats']:
                row[f'{label}: {tier}'] = int(group['Quality Tier'].eq(tier).sum())
        row['Top-25%-Quality Players'] = row['Top 25% Hitters'] + row['Top 25% Pitchers']
        summaries.append(row)
        for kind, group in f.groupby('Type'):
            field = 'Primary Position' if kind == 'Hitter' else 'Role'
            expected = required_positions if kind == 'Hitter' else ['Starter', 'Swingman', 'Reliever']
            for role in sorted(set(group[field]) | set(expected)):
                g = group[group[field].eq(role)]
                coverage_rows.append({'Team':team, 'Type':kind, 'Position / Role':role, 'Players':len(g),
                                     'Qualified':int(g.Qualified.sum()), 'Average Quality':g['Player Quality Score'].mean() if len(g) else 0,
                                     'Top Quartile':int(g['Quality Tier'].isin(['Elite','Strong','Strong Starter']).sum())})
    teams = pd.DataFrame(summaries)
    teams['Hitting Score'] = 100 * percentile(teams['Hitter Quality'])
    teams['Pitching Score'] = 100 * percentile(teams['Pitcher Quality'])
    teams['Depth Score'] = 100 * percentile(teams['Top-25%-Quality Players'])
    teams['Resilience Score'] = 100 * (.5 * percentile(teams['Simulated Retained Quality'])
                                      + .5 * percentile(teams['Portal 10th Percentile']))
    teams['Balance Score'] = .5 * teams['Position Balance'] + 50 * percentile(teams['Star Concentration'], False)
    teams['Team Management Score'] = (.25 * teams['Hitting Score'] + .25 * teams['Pitching Score']
        + .20 * teams['Depth Score'] + .20 * teams['Resilience Score'] + .10 * teams['Balance Score'])
    components = ['Hitting Score', 'Pitching Score', 'Depth Score', 'Resilience Score', 'Balance Score']
    teams['Key Strength'] = teams[components].idxmax(axis=1).str.replace(' Score', '', regex=False)
    teams['Key Weakness'] = teams[components].idxmin(axis=1).str.replace(' Score', '', regex=False)
    teams = teams.sort_values(['Team Management Score', 'Team'], ascending=[False, True]).reset_index(drop=True)
    teams.insert(0, 'Rank', teams['Team Management Score'].rank(ascending=False, method='min').astype(int))
    return teams, pd.DataFrame(coverage_rows)


def improved_sheets(roster, hitters, pitchers):
    players = team_players(roster, hitters, pitchers)
    teams, coverage = roster_analysis(players)
    first = ['Rank','Team','Team Management Score','Hitting Score','Pitching Score','Depth Score',
             'Resilience Score','Star Concentration','Elite Hitters','Elite Pitchers',
             'Top-25%-Quality Players','Key Strength','Key Weakness']
    sheets = {'Team Management Rankings':teams[first], 'Team Depth and Resilience':teams,
              'Position and Role Depth':coverage}
    for label, frame, score in [('Hitter', hitters, 'Hitter Score'), ('Pitcher', pitchers, 'Pitcher Score')]:
        order = frame.sort_values([score, 'Player Name'], ascending=[False, True])
        sheets[f'Qualified {label} Rankings'] = order[order.Qualified]
        # Excel sheet names cannot exceed 31 characters or contain '/'.
        sheets[f'Unqualified {label}s'] = order[~order.Qualified]
    sheets['Team Player Detail'] = players
    audit = []
    for label, f in [('Hitting', hitters), ('Pitching', pitchers)]:
        for _, row in f[~f['On Current Roster']].iterrows():
            audit.append({'Player':row['Player Name'], 'Team':row.Team, 'Issue':f'{label}: no current roster match; excluded from team strength'})
    for _, row in players[~players['Stats Available']].iterrows():
        audit.append({'Player':row['Player Name'], 'Team':row.Team, 'Issue':'No current stats; quality 0 means unproven, not proven weak'})
    sheets['Data Quality'] = pd.DataFrame(audit, columns=['Player','Team','Issue'])
    notes = Path(__file__).with_name('RANKING_ALGORITHMS.md').read_text()
    sheets['Algorithm Notes'] = pd.DataFrame({'Notes':notes.splitlines()})
    return sheets
