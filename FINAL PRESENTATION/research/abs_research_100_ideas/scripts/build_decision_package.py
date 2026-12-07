"""Assemble the full decision ledger without additional hypothesis tests."""
from common import *
weights=np.array([.20,.25,.20,.15,.10,.10])
cols=['originality','contribution','statistical_feasibility','data_readiness','baseball_usefulness','scope_fit']
evidence={
 'INV':('results/abs_inventory_discovery_2026_12_01/challenge_models.csv;results/abs_inventory_discovery_2026_12_01/challenge_robustness.csv;results/abs_inventory_discovery_2026_12_01/accuracy_robustness.csv','L01;L02;L03','Direct inventory/context overlap verified; narrower defensive selectivity extension only'),
 'VALUE':('Research/abs/exploration/results/chronological_run_value_table.csv;Research/abs/exploration/research_findings.md;results/longitudinal_abs/literature_audit.md','L03;L11;L15','Direct policy/value overlap verified; any narrower gap provisional'),
 'BOUNDARY':('results/abs_boundary_exploratory/report.md;results/abs_boundary_exploratory/literature_audit.md;results/abs_boundary_exploratory/two_sided_band_models.csv','L01;L02;L11','Broad spatial comparison has verified direct/adjacent prior art'),
 'HEIGHT':('results/abs_equity_feasibility/preliminary_results.md;Research/abs/final_paper_v1_2026_11_29/instructor_summary.md','L01;L02;L11','No exact profile decomposition found in bounded prior audit; priority unverified'),
 'SCORE':('Research/abs/score_role_phase2/results.md','L01;L02;L03','Score/context overlap verified; exact role interaction extension only'),
 'HOME':('results/four_new_candidates_2026_11_29/effects.csv','L01;L07','Adjacent calling/context prior art; broad novelty weak'),
 'LATE':('results/abs_research_candidates/preliminary_results.md;results/abs_research_candidates/H3_bounded_standardized_contrasts.csv','L02;L03;L06','Broad late-inning pattern and strategic setting already public'),
 'SEASON':('results/abs_research_candidates/time_adjusted_associations.csv;Research/abs/exploration/results/idea56_observed_experience.csv;results/longitudinal_abs/literature_audit.md','L01;L11','Direct broad season learning/value overlap verified'),
 'RELIABILITY':('results/abs_research_candidates/H4_repeatability_correlations.csv;results/abs_research_candidates/H4_EB_priors.csv;results/abs_research_candidates/H4_predictive_comparisons.csv','L04;L14','Direct reliability/leaderboard prior art verified'),
 'TRANSFER':('results/abs_research_candidates/H1_correlations.csv;results/abs_research_candidates/H1_predictive_comparisons.csv;results/abs_research_candidates/aaa_source_summary.csv','L04','Direct public cross-league/trait overlap verified; exact extensions unverified'),
 'DYAD':('results/four_new_candidates_2026_11_29/effects.csv;results/four_new_candidates_2026_11_29/C2_model_metadata.json','L01','Specific dyad gap provisional, not established novel'),
 'COORDINATION':('results/early_abs_coordination_2026_11_28/B_combined_adjusted_associations.csv;results/early_abs_coordination_2026_11_28/feasibility_report.txt','L01;L03','Behavioral feedback gap provisional; general inventory setting overlaps'),
 'PITCH':('abs_research_100_ideas/logs/portfolio_support.csv;results/trajectory_audit_v2/sensitivity_appendix.md','L02;L05','Pitch-characteristic blocks already studied; individual contrasts not all directly tested'),
 'FRAMING':('results/abs_research_candidates/literature_review.md;abs_research_100_ideas/logs/data_manifest.json','L04;L09','Direct framing/challenge overlap verified; no new own estimate'),
 'SEQUENCE':('abs_research_100_ideas/logs/missing_screen_results.csv;abs_research_100_ideas/logs/missing_screen_support.csv','L02;L08','No exact family-switch opportunity study located; provisional gap only'),
 'PAIRED':('abs_research_100_ideas/logs/missing_screen_results.csv;abs_research_100_ideas/logs/paired_role_player_support.csv;abs_research_100_ideas/logs/paired_role_raw.csv','L13;L14','Broad role gap verified prior art; within-same-initiator extension not located, not proven novel'),
 'FEEDBACK':('abs_research_100_ideas/logs/missing_screen_results.csv;abs_research_100_ideas/logs/feedback_role_support.csv','L01;L03','Own-player fixed-bank feedback gap provisional; observational learning not identified'),
 'TEAM':('abs_research_100_ideas/logs/team_persistence.csv;abs_research_100_ideas/logs/team_profiles.csv','L12;L14','General team-style persistence already public; final-bank chronological extension narrower'),
 'CORNER':('abs_research_100_ideas/logs/missing_screen_results.csv;abs_research_100_ideas/logs/corner_support.csv','L01;L02;L11','Corner-aware geometry already used; exact role-specific residual selection gap provisional'),
 'ENV':('abs_research_100_ideas/logs/missing_screen_results.csv;abs_research_100_ideas/logs/game_metadata.csv','L01;L07','No exact environmental challenge study located; novelty unverified'),
 'RECENT':('abs_research_100_ideas/logs/missing_screen_results.csv;abs_research_100_ideas/logs/missing_screen_support.csv','L01;L07','No exact lagged-PA opportunity study located; novelty unverified'),
 'SUPPORT':('abs_research_100_ideas/logs/portfolio_support.csv;abs_research_100_ideas/logs/field_coverage.csv','L01;L02','Specific novelty not independently established; ordinary context/model extensions'),
 'TIMING':('abs_research_100_ideas/logs/field_coverage.csv;abs_research_100_ideas/logs/query_ledger.json','L01;L07','Measurement gate unresolved; novelty cannot rescue absent measurement'),
 'UMPIRE':('results/umpire_early_late_2026_11_30/decision.json;abs_research_100_ideas/logs/field_coverage.csv','L01;L07','Umpire-edge work exists; local identity data fail'),
 'EXTERNAL':('abs_research_100_ideas/logs/data_manifest.json;results/abs_research_candidates/AAA_feed_pilot_audit.json','L04','Cross-league comparability/data gate unresolved; no priority claim'),
 'POST':('abs_research_100_ideas/logs/nonregular_abs_support.csv','L01;L03','Playoff contrast gap provisional; selected small sample and denominator gate'),
 'ID':('Research/abs/exploration/research_findings.md;results/longitudinal_abs/literature_audit.md','L03;L11','Counterfactual/private-information question not identified; direct strategy prior art')}
r=pd.read_csv(OUT/'logs/registry_before_tests.csv');assert sha(OUT/'logs/registry_before_tests.csv')=='eb96189d117f83a1b1a84f352c798228f721136edc65fe131770bdbca9ecfaf7'
annotations=[]
for line in (HERE/'portfolio_decisions.txt').read_text().splitlines():
 i,ss,status,key,note=line.split('|');v=np.array(list(map(float,ss.split(','))));files,lit,nov=evidence[key]
 annotations.append(dict(idea_id=int(i),**dict(zip(cols,v)),weighted_score=float(v@weights),empirical_status={'new':'targeted preliminary association','reused':'existing empirical results reused','support':'support/data/identification assessment only','blocked':'original question blocked'}[status],evidence_kind=status,evidence_key=key,evidence_file=files,literature_ids=lit,novelty_verdict=nov,screen_finding=note))
a=pd.DataFrame(annotations);assert len(a)==100 and set(a.idea_id)==set(range(1,101))
r=r.drop(columns=['empirical_status','evidence_file']).merge(a,on='idea_id',validate='one_to_one')
r['triage_final']=r.triage_initial
for i in [19,29,46,96,98]:r.loc[r.idea_id.eq(i),'triage_final']='GREEN'
for i in [3,6,20,41,42,49,52,57,59,60,64,68,73,76]:r.loc[r.idea_id.eq(i),'triage_final']='YELLOW'
r.loc[r.evidence_kind.eq('blocked'),'triage_final']='RED'
r['ranking_target']='Bounded observable association/replication described in screen_finding; original causal, perceptual and optimality wording is not silently accepted'
r['current_support']='188289 positive-bank exploration opportunities; 5707 official requests; see role/feature support table'
for i,key in [(3,'3_53_own_feedback'),(29,'29_Batter'),(46,'46_paired'),(96,'96_97_Batter'),(98,'98_prior_PA')]:
 s=pd.read_csv(OUT/'logs/missing_screen_support.csv').query('screen==@key').iloc[0]
 r.loc[r.idea_id.eq(i),'current_support']=f'{int(s.n)} rows; {int(s.games)} games; {int(s.actors)} actors; {int(s.attempts)} requests; additional role/sensitivity support in linked tables'
r.loc[r.idea_id.eq(19),'current_support']='Defense 29921 calls within3in, 5698 corners/170 corner requests; buffered estimated corner errors209/requests33'
r.loc[r.idea_id.eq(64),'current_support']='62904 ordinary exploration calls within3in; buffered sample52345'
r.loc[r.evidence_key.eq('TRANSFER'),'current_support']='Cached AAA2025 aggregates881 batters/179 receivers; cross-league initiators207 batters/71 receivers at >=1 request each'
r.loc[r.evidence_key.eq('UMPIRE'),'current_support']='0 observed umpire IDs and0 sv_id in local opportunity cache'
r.loc[r.evidence_key.eq('POST'),'current_support']='39 postseason games/187 review rows; opportunity denominators not yet assembled'
r['deeper_work']='Not shortlisted; retain as replication/support or defer at stated gate'
r.loc[r.idea_id.isin([19,29,46]),'deeper_work']='One targeted precommitment gate recommended; do not use protected outcomes'
r.loc[r.idea_id.isin([98,3]),'deeper_work']='Realistic reserve proposal; current evidence does not justify priority'
r['hard_gate']=r.triage_final.eq('RED')
r=r.sort_values(['hard_gate','weighted_score','baseball_usefulness','idea_id'],ascending=[True,False,False,True]).reset_index(drop=True);r['rank']=np.arange(1,101)
# Scope-heavy and novelty-heavy judgments are sensitivity summaries, not statistical uncertainty.
for label,w in [('novelty_heavy',[.30,.25,.15,.10,.10,.10]),('feasibility_heavy',[.10,.20,.25,.20,.10,.15])]:
 scores=r[cols].to_numpy()@np.array(w)
 tmp=pd.DataFrame({'idea_id':r.idea_id,'hard_gate':r.hard_gate,'s':scores}).sort_values(['hard_gate','s','idea_id'],ascending=[True,False,True]);r[label+'_rank']=r.idea_id.map(dict(zip(tmp.idea_id,range(1,101))))
save('research_ranking.csv',r);save('idea_registry.csv',r.sort_values('idea_id'));save('evidence_coverage.csv',r.sort_values('idea_id')[['idea_id','question','triage_initial','triage_final','empirical_status','current_support','screen_finding','evidence_file','literature_ids','novelty_verdict','deeper_work']])
def md_table(z):
 z=z[['rank','idea_id','question']+cols+['weighted_score','triage_final','evidence_kind']].copy()
 z.columns=['Rank','ID','Original question','Originality','Contribution','Statistics','Data','Use','Scope','Score','Gate','Evidence'];z.Score=z.Score.round(2)
 return z.to_markdown(index=False)
header='''# Complete ranking of all 100 ABS ideas

December 1, 2026. Scores are reasoned judgments on a 1–10 scale, not measured quantities or probabilities of discovery. Higher scope score means better fit for a bounded STC220 project. Weighted score: originality20%, contribution25%, statistical feasibility20%, data readiness15%, baseball usefulness10%, scope10%. The first three are effectively tied; hundredths only reproduce arithmetic. RED original-question gates sort below usable projects regardless of theoretical appeal. GREEN means a bounded observable project is feasible, not that a causal/perceptual/optimal-policy interpretation is identified. YELLOW requires narrowing, precision caution or a data gate.

Evidence: `new`=limited missing screening association; `reused`=existing results directly or partially inform the assessment; `support`=measurement/support/identification assessment, no dedicated effect estimate; `blocked`=original question not identified with present measurements. Neither `support` nor `blocked` means a null effect. A reused neighboring result does not count as a direct test of every wording. See the row-by-row ledger below and CSV for exact qualification. Closely related ideas remain separate IDs but are not independent project opportunities (#19/#64; #3/#53; #1/#2/#85).

'''
(OUT/'full_ranking.md').write_text(header+md_table(r)+'\n\n## Evidence and feasibility ledger\n\n'+ '\n\n'.join(f"### {int(z.rank)}. #{int(z.idea_id)} — {z.question}\n\n{z.screen_finding}\n\n**Evidence:** {z.empirical_status}. **Support:** {z.current_support}. **Novelty:** {z.novelty_verdict}. **Sources:** {z.evidence_file}. Literature {z.literature_ids}." for z in r.itertuples())+'\n')
(OUT/'top_10_candidates.md').write_text('# Ten highest-ranked ideas\n\n'+md_table(r.head(10))+'\n\n'+ '\n\n'.join(f'**#{int(z.idea_id)}:** {z.screen_finding}' for z in r.head(10).itertuples())+'\n\n#64 is a companion outcome for #19, not a sixth independent finalist. Inventory #1 is retained here for an explicit fair comparison; it is not automatically developed. Scoring is sensitive to research priorities; see the two alternative-weight rank columns in the CSV.\n')
counts=r.evidence_kind.value_counts().to_dict();dump('logs/portfolio_completion.json',dict(ideas=100,unique_ids=100,ranking_rows=100,evidence_counts=counts,final_triage=r.triage_final.value_counts().to_dict(),top10_ids=r.head(10).idea_id.tolist(),finalist_ids=[19,29,46,98,3],recommended_gate_ids=[19,29,46],protected_games=483,protected_outcomes_accessed=False,preserved_files=preserve()))
print(r.head(15)[['rank','idea_id','weighted_score','novelty_heavy_rank','feasibility_heavy_rank']].to_string(index=False));print(counts)

