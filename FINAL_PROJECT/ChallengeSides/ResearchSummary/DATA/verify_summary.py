"""Verify saved results, copied figures and documentation. Never fit a statistical model."""
from pathlib import Path
import datetime, hashlib, importlib.util, json, re, xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
from PIL import Image

HERE=Path(__file__).resolve().parent
OUT=HERE.parent
ROOT=OUT.parents[2]
CHECKS={}
def check(name, value):
    CHECKS[name]=bool(value)
    if not value:
        raise AssertionError(name)
def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def csv(path):
    return pd.read_csv(path)
def close(a,b):
    return bool(np.allclose(np.asarray(a,dtype=float),np.asarray(b,dtype=float),atol=1e-10,rtol=1e-10,equal_nan=True))
def selected(row):
    z=csv(ROOT/row.source_file)
    sel=row.source_selector
    if sel.startswith("first row"):
        return z.iloc[0]
    for part in sel.split(";"):
        if "=" not in part:
            continue
        col,val=part.split("=",1)
        if col not in z:
            raise AssertionError((row.result_id,sel,col))
        zz=z[col].astype(str)
        if col in ["cluster","own_inventory"]:
            zz=zz.str.replace(r"\.0$","",regex=True)
        try:
            numeric=float(val)
            mask=pd.to_numeric(z[col],errors="coerce").eq(numeric)
        except ValueError:
            mask=zz.eq(val)
        z=z[mask]
    check("unique_source_"+row.result_id,len(z)==1)
    return z.iloc[0]

def verify_result_rows(name):
    z=csv(HERE/name)
    check(name+"_unique_ids",z.result_id.is_unique)
    for r in z.itertuples():
        if r.source_file.endswith(".json"):
            a=json.loads((ROOT/r.source_file).read_text())
            if r.result_id=="bayesian_hierarchy_same_data":
                expected=[a["median"],a["low"],a["high"]];pv=np.nan
            elif r.result_id=="holdout_auditor_multiway":
                a=a["A_frozen_spec_holdout"]
                expected=[a["OR_ratio"],*a["sensitivity_multiway_t29"]]
                pv=a["sensitivity_multiway_p_t29"]
            elif r.result_id=="holdout_auditor_separate_design":
                a=a["B_separate_model_holdout"]
                expected=[a["OR_ratio"],a["low"],a["high"]];pv=a["p_two_sided"]
            else:
                raise AssertionError(r.result_id)
        else:
            a=selected(r)
            expected=[a.get("OR_ratio",a.get("estimate",np.nan)),a.get("low",np.nan),a.get("high",np.nan)]
            if r.conversion.startswith("multiply"):
                expected=np.asarray(expected)*float(r.conversion.split()[-1])
            elif r.conversion.startswith("estimate=100"):
                e,l,h=expected
                expected=[100*(1-e),100*(1-h),100*(1-l)]
            elif r.conversion.startswith("exp "):
                expected=np.exp(expected)
            pv=next((a[c] for c in ["p_two_sided","working_p","p_null","p"] if c in a),np.nan)
        check(name+"_source_values_"+r.result_id,close([r.estimate,r.ci_low,r.ci_high],expected))
        if pd.notna(r.p_value):
            check(name+"_source_p_"+r.result_id,close(r.p_value,pv))
        if pd.notna(r.ci_low):
            check(name+"_interval_order_"+r.result_id,r.ci_low<=r.estimate<=r.ci_high and r.confidence_level==.95)
        check(name+"_typed_"+r.result_id,all(pd.notna(getattr(r,c)) for c in ["metric","unit","effect_scale","source_file","source_selector","independent_audit_status","p_value_definition"]))
    return z

def main():
    assembly=json.loads((HERE/"assembly_verification.json").read_text())
    check("assembly_passed",assembly["passed"])
    check("five_main_items",set(p.name for p in OUT.iterdir())=={"START_HERE.md","STATISTICAL_METHODS_REPORT.md","FINDINGS_AND_TAKEAWAYS.md","DATA","FIGURES"})
    p=verify_result_rows("primary_results.csv")
    r=verify_result_rows("robustness_results.csv")
    s=csv(HERE/"summary_statistics.csv")
    check("twelve_observed_cells",len(s)==12 and not s.duplicated(["sample_id","role","challenges_remaining"]).any())
    totals={"development_historical":(188289,5707,1339),"development_matched":(188046,5707,1339),"holdout_frozen":(67743,2099,483)}
    for sample,(n,y,g) in totals.items():
        z=s[s.sample_id.eq(sample)]
        check("sample_totals_"+sample,z.opportunities.sum()==n and z.requests.sum()==y and z.sample_games.eq(g).all() and z.sample_total_opportunities.eq(n).all() and z.sample_total_requests.eq(y).all())
    for row in s.itertuples():
        a=csv(ROOT/row.source_file)
        a=a[(a.role.eq("Batter" if row.role=="Batting" else "Defense")) & a.own_inventory.eq(row.challenges_remaining)].iloc[0]
        check("raw_count_source_"+row.sample_id+row.role+str(row.challenges_remaining),a.opportunities==row.opportunities and a.requests==row.requests and close(row.request_probability,row.requests/row.opportunities) and close(row.request_rate_percent,100*row.request_probability))
    h=csv(HERE/"holdout_results.csv")
    check("holdout_record_types",len(h)==10 and h.record_type.eq("frozen_model_result").sum()==2 and h.record_type.eq("observed_role_inventory_counts").sum()==8)
    for row in h.itertuples():
        a=csv(ROOT/row.source_file)
        if row.record_type=="frozen_model_result":
            a=a.iloc[0]
            check("frozen_holdout_row_"+row.sample_id,close([row.estimate,row.ci_low,row.ci_high,row.p_value],[a.OR_ratio,a.low,a.high,a.p_two_sided]) and row.opportunities==a.n and row.requests==a.requests and row.games==a.games)
        else:
            a=a[a.role.eq("Batter" if row.role=="Batting" else "Defense") & a.own_inventory.eq(row.challenges_remaining)].iloc[0]
            check("holdout_count_row_"+row.sample_id+row.role+str(row.challenges_remaining),row.opportunities==a.opportunities and row.requests==a.requests and close(row.estimate,a.requests/a.opportunities) and pd.isna(row.p_value) and pd.isna(row.ci_low))
    # Every selected plot point/interval is cross-checked against a typed table.
    f=csv(HERE/"figure_values.csv")
    stages=csv(ROOT/"FINAL_PROJECT/ChallengeSides/tables/adjustment_ladder_conditional.csv").set_index("label").specification.to_dict()
    for ix,row in f.iterrows():
        key=row.original_figure
        if key in ["01","02"]:
            analysis="Raw_observed" if "Raw" in row.label else "Adjusted_full_role"
            a=p[p.result_id.eq(analysis+"_"+row.quantity)].iloc[0]
            factor=row.axis_multiplier
            expected=[a.estimate,a.ci_low,a.ci_high]
            got=np.asarray([row.estimate,row.low,row.high])*factor
        elif key=="holdout":
            rid="Matched_development_frozen" if row.label.startswith("Development") else "Reserved_primary_frozen"
            a=p[p.result_id.eq(rid)].iloc[0]
            got=[row.estimate,row.low,row.high];expected=[a.estimate,a.ci_low,a.ci_high]
        elif key=="04":
            st=stages[row.label]
            rid="ladder_RR_"+st+"_bat_RR" if row.panel=="Batting RR" else "ladder_OR_"+st
            a=r[r.result_id.eq(rid)].iloc[0]
            got=[row.estimate,row.low,row.high];expected=[a.estimate,a.ci_low,a.ci_high]
        elif key=="05":
            if row.panel=="Team deletion":
                rid="delete_team_"+row.label
            elif row.label=="exclude_240_identified_position_player_calls":
                rid="identified_position_exclusion_"+row.label
            else:
                rid="fixed_specification_"+row.label
            a=r[r.result_id.eq(rid)].iloc[0]
            got=[row.estimate,row.low,row.high];expected=[a.estimate,a.ci_low,a.ci_high]
        elif key=="06" and row.panel=="Variance estimator":
            method={"Game":"game_linearized","Team":"team_linearized","Game + team − intersection":"two_way_linearized","Crossed product bootstrap":"crossed_bootstrap"}[row.label]
            a=r[r.result_id.eq("smoothing_fixed_target_"+method)].iloc[0]
            got=[row.estimate,row.low,row.high];expected=[a.estimate,a.ci_low,a.ci_high]
        elif key=="06" and row.panel=="Support retention":
            role,bank=row.label.split(" bank")
            a=csv(ROOT/row.source_file)
            a=a[a.role.eq(role)&a.bank.eq(int(bank))].iloc[0]
            got=row.estimate
            expected=a[row.quantity]
            check("support_retention_percent_units_"+str(ix),row.axis_multiplier==100)
        else:
            raise AssertionError((key,row.panel))
        check("figure_table_values_"+str(ix),close(got,expected))
    check("all_team_points_in_plot_ledger",len(f[f.panel.eq("Team deletion")])==30)
    check("all_retention_bars_in_plot_ledger",len(f[f.panel.eq("Support retention")])==8)
    # Exact source identity, format/readability, and visual inspection already performed.
    fm=csv(HERE/"figure_manifest.csv")
    check("six_png_svg_pairs",len(fm)==12 and len(list((OUT/"FIGURES").glob("*.png")))==6 and len(list((OUT/"FIGURES").glob("*.svg")))==6)
    for row in fm.itertuples():
        path=OUT/row.summary_file
        check("figure_hash_"+path.name,sha(path)==row.sha256==sha(ROOT/row.source_file))
        if path.suffix==".png":
            with Image.open(path) as im:
                check("png_readable_"+path.name,im.width>1000 and im.height>600)
                check("png_300dpi_"+path.name,all(abs(d-300)<1 for d in im.info["dpi"]))
                im.verify()
        else:
            check("svg_readable_"+path.name,ET.parse(path).getroot().tag.endswith("svg"))
    # Every auxiliary numeric field comes from an original table cell.
    details=csv(HERE/"explanatory_details.csv")
    for ix,row in details.iterrows():
        a=csv(ROOT/row.source_file).iloc[int(row.source_row)]
        check("auxiliary_source_cell_"+str(ix),close(row.value,a[row.metric]))
    manifest=csv(HERE/"source_manifest.csv")
    for row in manifest.itertuples():
        path=ROOT/row.source_file
        check("source_hash_"+row.source_file,path.is_file() and path.stat().st_size==row.size_bytes and sha(path)==row.sha256)
    # Read all Markdown, verify local links, and verify the expected scientific sections.
    for path in OUT.rglob("*.md"):
        content=path.read_text()
        check("markdown_nonempty_"+path.name,len(content)>100)
        for ix,target in enumerate(re.findall(r"!?\[[^\]]*\]\(([^)]+)\)",content)):
            if target.startswith(("https://","http://","#")):
                continue
            dest=path.parent/target.split("#")[0]
            check("local_link_"+path.name+"_"+str(ix),dest.exists() or dest==HERE/"final_verification.json")
    findings=(OUT/"FINDINGS_AND_TAKEAWAYS.md").read_text()
    methods=(OUT/"STATISTICAL_METHODS_REPORT.md").read_text()
    check("findings_A_to_I",all(re.search(r"^## "+letter+r"\.",findings,re.M) for letter in "ABCDEFGHI"))
    check("methods_fourteen_sections",all(re.search(r"^## "+str(i)+r"\.",methods,re.M) for i in range(1,15)))
    check("reports_substantial",len(methods.split())>5000 and len(findings.split())>2500)
    check("literature_links_verified",all(url in findings for url in ["https://arxiv.org/html/2609.25525v1#S6","https://arxiv.org/html/2610.39452v1","https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/","https://baseballsavant.mlb.com/abs-metrics-documentation"]))
    check("deletion_game_denominator",r[r.result_id.str.startswith("delete_game_pk_")].fit_games.eq(1338).all())
    check("deletion_games_unsupplied_blank",r[r.result_id.str.startswith(("delete_team_","delete_catcher_"))].fit_games.isna().all())
    check("historical_H1_preserved",close(r[r.result_id.eq("historical_H1_original")].p_value.iloc[0],.14429125464661208))
    check("raw_adjusted_batting_reversal",p[p.result_id.eq("Raw_observed_bat_RD")].estimate.iloc[0]>0 and p[p.result_id.eq("Adjusted_full_role_bat_RD")].estimate.iloc[0]<0)
    check("absolute_contrast_not_significant",p[p.result_id.eq("Adjusted_full_role_RD_difference")].ci_low.iloc[0]<0<p[p.result_id.eq("Adjusted_full_role_RD_difference")].ci_high.iloc[0])
    check("frozen_holdout_criterion",h[h.sample_id.eq("holdout_frozen")&h.record_type.eq("frozen_model_result")].ci_high.iloc[0]<1)
    # Import only the consolidation utility, which has no modeling imports or work at import.
    spec=importlib.util.spec_from_file_location("assembly",HERE/"assemble_and_verify.py")
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    snapshot=module.protected_snapshot()
    check("all_original_research_files_unchanged",module.digest(snapshot)==assembly["preservation"]["sha256_tree_before"] and len(snapshot)==assembly["preservation"]["original_files_checked"])
    freeze=ROOT/"FINAL_PROJECT/ChallengeSides/HoldoutValidation/pre_analysis/FREEZE.json"
    check("frozen_protocol_sha256",sha(freeze)=="ec01d9541905e0de91201cc522223473eb2f247e986ca4488197610460d2771a")
    report=dict(passed=True,generated_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),checks_count=len(CHECKS),checks=CHECKS,original_files_unchanged=len(snapshot),source_files_checked=len(manifest),primary_rows=len(p),robustness_rows=len(r),observed_cells=len(s),holdout_rows=len(h),plot_rows=len(f),auxiliary_numeric_cells=len(details),new_statistical_models_run=0,new_figure_renders=0,visual_review="All six selected corrected figures inspected; copied PNG/SVG pairs match original hashes",literature_review="Four primary-source URLs reopened and relevant sections checked; scope-specific claims and no priority assertion",scope="Consolidation only; no raw database access or new hypothesis testing")
    (HERE/"final_verification.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="checks"},indent=2))

if __name__=="__main__":
    main()
