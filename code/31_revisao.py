"""Computations added after an independent review of the draft (21 November 2026). Exploratory except where
noted: items 6 to 8 report registered analyses that the draft had left out.

1. Predicted and received VAAT money: totals, by dose group, the top decile, and the slope of the received dose
   on the predicted dose (specification of P1).
2. Spending per student in logs: long differences to 2025 from 2019, 2017 and the mean of 2015-2018, next to
   the same differences in reais.
3. Revenue lines of the municipal accounts in logs, 2019 to 2025 (script 29 components).
4. The school census behind the enrollment of the 2021 VAAT: the annex's census enrollment against the
   enrollment of 2019 and 2020.
5. The pre-registered linear-trend correction of the learning event studies, split into the level of the
   fitted line in 2019 and its slope; and the same correction with the line forced through zero in 2019.
6. Concurrent money (plan, Section 8): correlation of the 2025 VAAR with the dose.
7. Municipalities never habilitated in 2021 (plan, Section 3): their number and characteristics.
8. Implied learning per R$ 1,000 of predicted dose per weighted student (plan, interpretation rules).
Inputs: results/13_vaat_redes.csv, 22_base.csv, 26_p2.csv, 26_evento.csv, 26_evento_V_*.csv, 29_receitas.csv,
        08_vaar_2025.csv, 02_matriculas.csv; data/ibge_municipios.json, pop_2020.json, siconfi/dca_2019.csv,
        inep Ideb and INSE files
Outputs: results/31_revisao.json, results/31_gasto_niveis_logs.csv, results/31_tendencia.csv,
         results/31_nunca_habilitadas.csv
"""
import os, json, importlib.util, warnings
import numpy as np
import pandas as pd
from config import DADOS, RES

AQUI = os.path.dirname(os.path.abspath(__file__))
warnings.simplefilter('ignore')


def modulo(nome, arquivo):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(AQUI, arquivo))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


e26 = modulo('e26', '26_etapa4.py'); e30 = modulo('e30', '30_aprendizagem_publica.py')
e22, est, g03 = e26.e22, e26.est, e26.g03
W, ld, P75 = e22.W_COLS, e22.ld, e22.P75
ANOS_VAAT = range(2021, 2026)


def grupos(a):
    pos = a['D'] > 0
    terc = pd.qcut(a.loc[pos, 'D'], 3, labels=['low', 'middle', 'high'])
    g = pd.Series('zero', index=a.index); g[pos] = terc.astype(str)
    return g


def decompor(es, alvo=2025, ref=2019, anos=(2009, 2011, 2013, 2015, 2017)):
    """Linear-trend correction of script 20 split into level and slope, and the line through zero at ref."""
    anos_es = es['anos']; b = es['tabela']['beta'].values; V = es['V']
    i = [anos_es.index(k) for k in anos]; j = anos_es.index(alvo); x = np.array(anos) - ref
    X = np.column_stack([np.ones(len(x)), x]); A = np.linalg.solve(X.T @ X, X.T)
    nivel, incl = A @ b[i]
    L0 = np.zeros(len(anos_es)); L0[j] = 1.0; L0[i] -= x * (alvo - ref) / (x @ x)    # line through zero
    return dict(beta=b[j], nivel_2019=nivel, inclinacao=incl, correcao=nivel + incl * (alvo - ref),
                liquido=b[j] - nivel - incl * (alvo - ref), liquido_origem=float(L0 @ b), se_origem=float(np.sqrt(L0 @ V @ L0)))


if __name__ == '__main__':
    out = {}
    b = pd.read_csv(os.path.join(RES, '22_base.csv'), sep=';')
    a = b[b['habilitado_tarde'] == 0].copy()
    a['D'] = a['dose_previsto_2025']; a['grupo'] = grupos(a)
    ip = g03.ipca_medio(); f25 = {t: ip[2025] / ip[t] for t in ANOS_VAAT}

    # 1. predicted and received money, at 2025 prices, per weighted student and in total
    a['prev5'] = sum(a[f'previsto_{t}'] * f25[t] for t in ANOS_VAAT)
    a['rec5'] = sum(a[f'recebido_ajustado_{t}'].fillna(0) * f25[t] for t in ANOS_VAAT)
    pos = a['D'] > 0
    a['decil'] = pd.qcut(a.loc[pos, 'D'], 10, labels=False)
    out['previsto_recebido'] = dict(
        total_previsto_bi=float((a['prev5'] * a['mat_vaat']).sum() / 1e9), total_recebido_bi=float((a['rec5'] * a['mat_vaat']).sum() / 1e9),
        por_grupo={g: [float(s['prev5'].mean()), float(s['rec5'].mean())] for g, s in a.groupby('grupo')},
        decil_mais_alto=[float(a.loc[a['decil'] == 9, 'prev5'].mean()), float(a.loc[a['decil'] == 9, 'rec5'].mean())],
        dose_zero_que_recebem_2025=int(((a['D'] == 0) & (a['recebido_ajustado_2025'].fillna(0) > 0)).sum()),
        inclinacao=[float(ld(a, 'dose_recebido_ajustado_2025', 'D')['beta']), float(ld(a, 'dose_recebido_ajustado_2025', 'D')['se'])],
        inclinacao_so_uf=[float(ld(a, 'dose_recebido_ajustado_2025', 'D', W=[])['beta']), float(ld(a, 'dose_recebido_ajustado_2025', 'D', W=[])['se'])])

    # 2. spending per student, reais and logs
    a['base_1518'] = a[[f'gasto_aluno_{t}' for t in range(2015, 2019)]].mean(axis=1, skipna=False)
    linhas = []
    for nome, base in (('2019 to 2025 (plan)', 'gasto_aluno_2019'), ('2017 to 2025', 'gasto_aluno_2017'), ('mean of 2015-2018 to 2025', 'base_1518')):
        a['dy'] = a['gasto_aluno_2025'] - a[base]
        a['dl'] = 100 * (np.log(a['gasto_aluno_2025']) - np.log(a[base]))
        r1, r2 = ld(a, 'dy', 'D'), ld(a, 'dl', 'D')
        linhas.append(dict(base=nome, beta_reais=r1['beta'], se_reais=r1['se'], beta_log=r2['beta'], se_log=r2['se'], n=r2['n']))
    pd.DataFrame(linhas).to_csv(os.path.join(RES, '31_gasto_niveis_logs.csv'), sep=';', index=False, float_format='%.4f')
    out['gasto_por_grupo'] = {g: [float(s['gasto_aluno_2019'].mean()), float(s['gasto_aluno_2025'].mean())] for g, s in a.groupby('grupo')}

    # 3. revenue lines in logs, 2019 to 2025, deflated
    c = pd.read_csv(os.path.join(RES, '29_receitas.csv'), sep=';')
    out['receitas_log'] = {}
    for s_ in ('receita_corrente', 'impostos', 'icms', 'fpm', 'fundeb_recebido', 'fundeb_liquido', 'complementacao_uniao'):
        w = c.pivot_table(index='cod_ibge', columns='ano', values=s_)
        a['dl'] = 100 * (np.log(a['ibge'].map(w[2025]).where(lambda v: v > 0)) - np.log(a['ibge'].map(w[2019]).where(lambda v: v > 0))
                         - np.log(ip[2025] / ip[2019]))
        r = ld(a, 'dl', 'D')
        out['receitas_log'][s_] = [float(r['beta']), float(r['se']), int(r['n'])]
    a['dl'] = 100 * (np.log(a['gasto_aluno_2025'] * a['matriculas_2025']) - np.log(a['gasto_aluno_2019'] * a['matriculas_2019']))
    r = ld(a, 'dl', 'D'); out['receitas_log']['gasto_educacao'] = [float(r['beta']), float(r['se']), int(r['n'])]

    # 4. which census the 2021 VAAT enrollment comes from
    out['censo_vaat_2021'] = {t: [float(((a['mat_censo'] / a[f'matriculas_{t}'] - 1).abs() < k).mean()) for k in (0.01, 0.05)] for t in (2019, 2020)}

    # 5. trend correction, level and slope
    ideb = e30.ideb_redes()
    a2 = a.join(ideb, on='ibge')
    linhas = []
    for g in (5, 9):
        for sig, rede in (('mun', 'Municipal network'), ('pub', 'All public schools')):
            tab, es = e26.evento(a2, f'N_{g}_{sig}', f'{rede}, {g}th grade')
            d = decompor(es)
            linhas.append(dict(serie=f'{rede}, {g}th grade', grade=g, **d,
                               liquido_dp=d['liquido'] * P75 * e26.SD_N[g], liquido_origem_dp=d['liquido_origem'] * P75 * e26.SD_N[g],
                               se_origem_dp=d['se_origem'] * P75 * e26.SD_N[g]))
    pd.DataFrame(linhas).to_csv(os.path.join(RES, '31_tendencia.csv'), sep=';', index=False, float_format='%.6f')

    # 6. VAAR of 2025 and the dose
    v = pd.read_csv(os.path.join(RES, '08_vaar_2025.csv'), sep=';').groupby('cod_ibge')['vaar_devida'].sum()
    a['vaar_aluno'] = a['ibge'].map(v).fillna(0) / a['matriculas_2025']
    out['vaar'] = dict(corr_dose=float(a[['D', 'vaar_aluno']].corr().iloc[0, 1]),
                       recebe_dose_positiva=float((a.loc[a['D'] > 0, 'vaar_aluno'] > 0).mean()),
                       recebe_dose_zero=float((a.loc[a['D'] == 0, 'vaar_aluno'] > 0).mean()))

    # 7. municipalities never habilitated in 2021
    mun = json.load(open(os.path.join(DADOS, 'ibge_municipios.json')))
    todos = pd.DataFrame({'ibge': [m['id'] for m in mun], 'uf': [m['regiao-imediata']['regiao-intermediaria']['UF']['sigla'] for m in mun]})
    # no municipal network in 2021: Brasília (the Federal District), Fernando de Noronha (a state district of Pernambuco)
    # and Boa Esperança do Norte (created in 2025)
    todos = todos[~todos['ibge'].isin([5300108, 2605459, 5101837])]
    r13 = pd.read_csv(os.path.join(RES, '13_vaat_redes.csv'), sep=';')
    todos['grupo'] = np.where(todos['ibge'].isin(a['ibge']), 'main sample', np.where(todos['ibge'].isin(r13['ibge']), 'habilitated later', 'never habilitated in 2021'))
    pop = json.load(open(os.path.join(DADOS, 'pop_2020.json')))[1:]
    todos['pop_2020'] = todos['ibge'].map({int(p['D1C']): pd.to_numeric(p['V'], errors='coerce') for p in pop})
    mat = pd.read_csv(os.path.join(RES, '02_matriculas.csv'), sep=';').pivot(index='cod_ibge', columns='ano', values='matriculas')
    gs = g03.gasto(2019)['gasto']
    todos['gasto_aluno_2019'] = todos['ibge'].map(gs / mat[2019].where(mat[2019] > 0) * ip[2025] / ip[2019])
    todos['reporta_dca_2019'] = todos['ibge'].isin(gs.index).astype(float)
    todos['inse_2019'] = todos['ibge'].map(g03.inse(2019))
    todos['N_5_2019'] = todos['ibge'].map(ideb['N_5_mun_2019'])
    todos['nordeste'] = todos['uf'].isin(e22.NORDESTE).astype(float)
    tab = todos.groupby('grupo').agg(municipios=('ibge', 'size'), nordeste=('nordeste', 'mean'), pop_mediana_mil=('pop_2020', lambda s: s.median() / 1000),
                                     reporta_dca_2019=('reporta_dca_2019', 'mean'), gasto_aluno_2019=('gasto_aluno_2019', 'mean'),
                                     inse_2019=('inse_2019', 'mean'), N_5_2019=('N_5_2019', 'mean'))
    tab.to_csv(os.path.join(RES, '31_nunca_habilitadas.csv'), sep=';', float_format='%.4f')
    out['nunca_habilitadas_por_uf'] = todos[todos['grupo'] == 'never habilitated in 2021']['uf'].value_counts().head(8).to_dict()

    # 8. implied learning per R$ 1,000 of predicted dose per weighted student, in student SD
    p2 = pd.read_csv(os.path.join(RES, '26_p2.csv'), sep=';')
    out['aprendizagem_por_mil'] = {int(r['grade']): [float(r['beta_p75_dp'] / P75), float(r['lo_p75_dp'] / P75), float(r['hi_p75_dp'] / P75)]
                                   for _, r in p2.iterrows()}
    json.dump(out, open(os.path.join(RES, '31_revisao.json'), 'w'), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))
    with pd.option_context('display.width', 250):
        print(pd.read_csv(os.path.join(RES, '31_gasto_niveis_logs.csv'), sep=';').round(3).to_string(index=False))
        print(pd.read_csv(os.path.join(RES, '31_tendencia.csv'), sep=';').round(5).to_string(index=False))
        print(tab.round(3).to_string())
