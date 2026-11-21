"""Exploratory, not in the pre-analysis plan, run after stage 4 at a referee-style review: learning in all
public schools of the municipality.

Students moved from state to municipal schools in the municipalities with a higher dose (script 25), which
changes who takes the test in each network. Inep's Ideb files also report the Saeb mean of all public
schools of the municipality (REDE == 'Pública': state, municipal and federal schools together), which this
reallocation does not change. For each grade: the long difference of N from 2019 to 2025 with the
specification of P2, on the main sample; the same for the municipal network on the same municipalities;
the event study with its wild-bootstrap pre-trend test; and the 2025 coefficient net of the linear trend
fitted to 2009 to 2017, as in script 26.
Inputs: results/22_base.csv, data/inep/divulgacao_anos_{iniciais,finais}_municipios_2025/*.xlsx
Output: results/30_publica.csv, results/30_publica_evento.csv
"""
import os, importlib.util, warnings
import numpy as np
import pandas as pd
from scipy import stats
from config import DADOS, RES

AQUI = os.path.dirname(os.path.abspath(__file__))
warnings.simplefilter('ignore')


def modulo(nome, arquivo):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(AQUI, arquivo))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


e26 = modulo('e26', '26_etapa4.py')
est, ld, linha = e26.est, e26.ld, e26.linha


def ideb_redes():
    """N by grade, network ('mun', 'pub') and year."""
    partes = []
    for g, nome in e26.ARQ.items():
        x = pd.read_excel(os.path.join(DADOS, 'inep', nome, nome + '.xlsx'), header=9)
        x['ibge'] = pd.to_numeric(x['CO_MUNICIPIO'], errors='coerce')
        for rede, sig in (('Municipal', 'mun'), ('Pública', 'pub')):
            s = x[x['REDE'] == rede].set_index('ibge')
            partes.append(pd.DataFrame({f'N_{g}_{sig}_{a}': pd.to_numeric(s[f'VL_NOTA_MEDIA_{a}'], errors='coerce') for a in e26.ANOS}))
    return pd.concat(partes, axis=1)


if __name__ == '__main__':
    r = pd.read_csv(os.path.join(RES, '22_base.csv'), sep=';')
    r = r.join(ideb_redes(), on='ibge')
    a = r[r['habilitado_tarde'] == 0].copy()
    a['D'] = a['dose_previsto_2025']
    out, ev = [], []
    for g in (5, 9):
        sd = e26.SD_N[g]
        for sig in ('pub', 'mun'):
            a[f'dN_{g}_{sig}'] = a[f'N_{g}_{sig}_2025'] - a[f'N_{g}_{sig}_2019']
        comum = a[a[f'dN_{g}_pub'].notna() & a[f'dN_{g}_mun'].notna()]
        for nome, s, dy in ((f'All public schools, {g}th grade', a, f'dN_{g}_pub'),
                            (f'All public schools, same municipalities as the municipal network, {g}th grade', comum, f'dN_{g}_pub'),
                            (f'Municipal network, same municipalities, {g}th grade', comum, f'dN_{g}_mun')):
            l = linha(nome, ld(s, dy, 'D'))
            l.update(grade=g, beta_p75_dp=l['beta_p75'] * sd, lo_p75_dp=l['lo_p75'] * sd, hi_p75_dp=l['hi_p75'] * sd)
            out.append(l)
        tab, es = e26.evento(a, f'N_{g}_pub', f'All public schools, {g}th grade')
        ev.append(tab)
        b, se = tab['beta2025_menos_tendencia'].iloc[0], tab['se_menos_tendencia'].iloc[0]
        z = stats.norm.ppf(0.975)
        out.append(dict(especificacao=f'All public schools, 2025 net of the 2009-2017 linear trend, {g}th grade', grade=g, beta=b, se=se,
                        lo=b - z * se, hi=b + z * se, p=2 * stats.norm.sf(abs(b / se)),
                        p_pre_wild=tab['p_pre_wild'].iloc[0], unidades=tab['unidades'].iloc[0]))
    t = pd.DataFrame(out)
    p75 = e26.e22.P75
    for c in ('beta', 'lo', 'hi'):
        t[f'{c}_p75_dp'] = t[c] * p75 * t['grade'].map(e26.SD_N)
    t['p_pre_wild'] = t['p_pre_wild'] if 'p_pre_wild' in t else np.nan
    t.to_csv(os.path.join(RES, '30_publica.csv'), sep=';', index=False, float_format='%.5f')
    pd.concat(ev).to_csv(os.path.join(RES, '30_publica_evento.csv'), sep=';', index=False, float_format='%.5f')
    with pd.option_context('display.width', 250):
        print(t[['especificacao', 'beta', 'se', 'p', 'beta_p75_dp', 'lo_p75_dp', 'hi_p75_dp', 'n', 'p_pre_wild']].round(4).to_string(index=False))
        print(pd.concat(ev)[['analise', 'ano', 'beta', 'se']].round(4).to_string(index=False))
