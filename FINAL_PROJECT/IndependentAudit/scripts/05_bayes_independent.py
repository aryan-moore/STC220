"""Independent recomputation of the 'Bayesian hierarchical' team analysis.

Codex's model is a TWO-STAGE normal approximation: stage 1 = 30 team-specific log OR-ratio
estimates b with game-clustered covariance S from one penalized logistic fit; stage 2 =
b ~ N(theta, S), theta_j ~ N(mu, tau^2), mu ~ N(0,1), tau ~ HalfNormal(0.5) on a grid [0,2].
Here: my own deterministic quadrature (no sampling) over a finer/wider tau grid, alternative
tau priors, and diagnostics of the stage-1 inputs.
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm, halfcauchy
ROOT = Path(__file__).resolve().parents[3]; OUT = ROOT / 'FINAL_PROJECT/IndependentAudit/results'
z = np.load(ROOT / 'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/team_meta_inputs.npz', allow_pickle=True)
b, S, teams = z['b'], z['covariance'], z['teams']
J = len(b); se = np.sqrt(np.diag(S))
ev = np.linalg.eigvalsh(S)
stage1 = dict(J=J, b_mean=float(b.mean()), b_sd=float(b.std(ddof=1)), b_min=float(b.min()), b_max=float(b.max()),
              se_min=float(se.min()), se_median=float(np.median(se)), se_max=float(se.max()),
              S_min_eig=float(ev.min()), S_max_offdiag_corr=float(np.max(np.abs((S / np.outer(se, se))[~np.eye(J, dtype=bool)]))),
              precision_weighted_mean_ignoring_corr=float((b / se**2).sum() / (1 / se**2).sum()),
              teams_with_b_above_0=int((b > 0).sum()), Q_heterogeneity_GLS=None)
Si = np.linalg.inv(S); one = np.ones(J); m_gls = one @ Si @ b / (one @ Si @ one)
stage1['GLS_fixed_effect_mean'] = float(m_gls); stage1['GLS_fixed_effect_ratio'] = float(np.exp(m_gls))
Q = float((b - m_gls) @ Si @ (b - m_gls)); stage1['Q_heterogeneity_GLS'] = Q; stage1['Q_df'] = J - 1

def posterior(tau_logprior, mu_sd=1.0, grid=np.linspace(0, 5, 5001)):
    # p(tau | b) ∝ p(tau) ∫ N(b | mu 1, S + tau^2 I) N(mu | 0, mu_sd^2) dmu  (closed form in mu)
    lw = []; means = []; vars_ = []
    for tau in grid:
        C = S + tau**2 * np.eye(J); Ci = np.linalg.inv(C); sign, logdet = np.linalg.slogdet(C)
        prec = one @ Ci @ one + 1 / mu_sd**2; m = (one @ Ci @ b) / prec; v = 1 / prec
        ll = -.5 * (logdet + b @ Ci @ b - m**2 * prec + np.log(mu_sd**2 * prec))
        lw.append(ll + tau_logprior(tau)); means.append(m); vars_.append(v)
    lw = np.array(lw); w = np.exp(lw - lw.max()); w /= w.sum(); means = np.array(means); sds = np.sqrt(vars_)
    # mixture-of-normals CDF for mu -> quantiles of exp(mu) by root search on a fine x grid
    xs = np.linspace(-1.5, .5, 20001); cdf = (w[:, None] * norm.cdf((xs[None, :] - means[:, None]) / sds[:, None])).sum(0)
    q = lambda p: float(np.exp(np.interp(p, cdf, xs)))
    tau_cdf = np.cumsum(w)
    return dict(ratio_median=q(.5), ratio_low=q(.025), ratio_high=q(.975), P_ratio_below_1=float(np.interp(0, xs, cdf)),
                P_ratio_below_0_8=float(np.interp(np.log(.8), xs, cdf)), tau_median=float(np.interp(.5, tau_cdf, grid)),
                tau_975=float(np.interp(.975, tau_cdf, grid)), mass_tau_above_2=float(w[grid > 2].sum()))
priors = {
 'HalfNormal(0.5) [Codex primary]': (lambda t: norm.logpdf(t, scale=.5), 1.0),
 'HalfNormal(0.25) [Codex tighter], mu_sd .5': (lambda t: norm.logpdf(t, scale=.25), .5),
 'HalfNormal(1) [Codex wider], mu_sd 2': (lambda t: norm.logpdf(t, scale=1), 2.0),
 'HalfCauchy(0.5)': (lambda t: halfcauchy.logpdf(t, scale=.5), 1.0),
 'Uniform(0,5)': (lambda t: 0.0, 1.0),
 'tau fixed ~0 (fixed effect)': (lambda t: 0.0 if t < 1e-3 else -1e9, 1.0),
}
rows = []
for name, (lp, msd) in priors.items():
    r = posterior(lp, msd); rows.append(dict(prior=name, **r)); print(name, r, flush=True)
pd.DataFrame(rows).to_csv(OUT / 'indep_bayes_prior_sensitivity.csv', index=False)
# Check Codex's saved posterior draws
d = np.load(ROOT / 'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/role_bayes_primary.npz'); mu = d['mu']
codex = dict(n_draws=len(mu), median=float(np.median(np.exp(mu))), low=float(np.quantile(np.exp(mu), .025)), high=float(np.quantile(np.exp(mu), .975)),
             mc_se_of_median_logscale=float(1.2533 * mu.std() / np.sqrt(len(mu))))
team = pd.DataFrame(dict(team=teams, b=b, se=se, ratio=np.exp(b))).sort_values('b')
team.to_csv(OUT / 'indep_team_stage1.csv', index=False)
out = dict(stage1=stage1, codex_draw_summary=codex, priors=rows,
           note='Not MCMC: grid-mixture posterior; R-hat/ESS not applicable. Draws are iid given grid weights.')
(OUT / 'indep_bayes.json').write_text(json.dumps(out, indent=2, default=str)); print(json.dumps(out['stage1'], indent=2)); print(codex)
