"""Figures and tables of the paper, from the results files of scripts 13 to 27. Reads no raw data except the
Ideb files and the enrollment by network (script 25) for the descriptive table. Tables t7 (revenue lines, script 29)
and t8 (all public schools, script 30) report exploratory analyses added after a referee-style review; t9 to t14 and
f10 report registered and exploratory results added after an independent review (script 31).

Outputs: paper/figuras/f1 to f10 (.pdf and .png), paper/tabelas/t1 to t14 (.tex), results/28_numeros.json (every
number quoted in the text that is not in a table).
"""
import os, json, importlib.util, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from config import DADOS, RES

AQUI = os.path.dirname(os.path.abspath(__file__))
PAPER = os.path.join(AQUI, '..', 'paper')
FIG, TAB = os.path.join(PAPER, 'figuras'), os.path.join(PAPER, 'tabelas')
for d in (FIG, TAB):
    os.makedirs(d, exist_ok=True)
warnings.simplefilter('ignore')

# palette: first three categorical slots of the reference palette (validated all-pairs, light mode), neutral grays
AZUL, LARANJA, AQUA = '#2a78d6', '#eb6834', '#1baf7a'
TINTA, TINTA2, CINZA, GRADE = '#0b0b0b', '#52514e', '#8a8984', '#e4e3df'
P75 = 5.0130
SD_N = {5: 0.5069, 9: 0.5740}
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': CINZA, 'axes.labelcolor': TINTA2, 'xtick.color': TINTA2,
                     'ytick.color': TINTA2, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
                     'grid.color': GRADE, 'grid.linewidth': 0.6, 'axes.axisbelow': True, 'legend.frameon': False,
                     'lines.linewidth': 1.6, 'savefig.bbox': 'tight', 'pdf.fonttype': 42})


def ler(nome):
    return pd.read_csv(os.path.join(RES, nome), sep=';')


def salvar(fig, nome):
    fig.savefig(os.path.join(FIG, nome + '.pdf'))
    fig.savefig(os.path.join(FIG, nome + '.png'), dpi=200)
    plt.close(fig)


def evento(ax, t, cor, rotulo, marcador='o', deslocamento=0.0, escala=1.0, ref=2019):
    t = pd.concat([t[['ano', 'beta', 'se']], pd.DataFrame([dict(ano=ref, beta=0.0, se=0.0)])]).sort_values('ano')
    x = t['ano'] + deslocamento
    ax.errorbar(x, t['beta'] * escala, yerr=1.96 * t['se'] * escala, color=cor, marker=marcador, ms=4, lw=1.4, capsize=0,
                elinewidth=1.0, label=rotulo)
    ax.axhline(0, color=CINZA, lw=0.8)
    ax.axvline(ref, color=CINZA, lw=0.8, ls=':')


def f(v, d=3):
    if pd.isna(v):
        return ''
    return ('$-$' if v < 0 and round(abs(v), d) > 0 else '') + f'{abs(v):,.{d}f}'.replace(',', '{,}')


def n(v):
    return f'{int(v):,}'.replace(',', '{,}')


ROB = {'1': 'No covariates', '3': '2019 level as covariate', '4': 'Excluding Ceará', '5': 'Trimming the 1\\% tails of the change',
       '6': 'Zero-dose networks only if $x \\le 0.3$', '7a': 'Dose from money received', '7b': '$g_t$ from Fundeb revenue growth',
       '7c': 'Dose in nominal reais', '7d': 'Dose per enrolled student', '8': 'Including the 105 late recipients',
       '9': 'Weighted by 2019 enrollment', '10': 'Heteroskedasticity-robust errors'}


def estrelas(p):
    return '' if pd.isna(p) else ('$^{***}$' if p < 0.01 else '$^{**}$' if p < 0.05 else '$^{*}$' if p < 0.1 else '')


def tabela(nome, cab, linhas, nota, alinhamento):
    corpo = '\n'.join(linhas)
    open(os.path.join(TAB, nome + '.tex'), 'w').write(
        f'\\begin{{adjustbox}}{{max width=\\linewidth}}\n\\begin{{tabular}}{{{alinhamento}}}\n\\toprule\n{cab} \\\\\n\\midrule\n'
        f'{corpo}\n\\bottomrule\n\\end{{tabular}}\n\\end{{adjustbox}}\n'
        f'\\par\\smallskip\\begin{{minipage}}{{0.95\\linewidth}}\\footnotesize {nota}\\end{{minipage}}\n')


if __name__ == '__main__':
    num = {}
    anos = ler('13_vaat_anos.csv')
    base = ler('22_base.csv')
    a = base[base['habilitado_tarde'] == 0].copy()

    # F1: money and recipients by year (two measures, two panels)
    fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.4))
    fig.subplots_adjust(wspace=0.35)
    ax[0].bar(anos['ano'], anos['total_bi'], color=AZUL, width=0.6)
    ax[0].set_title('a. VAAT complementation (R\\$ billion)', fontsize=9, color=TINTA, loc='left')
    ax[1].bar(anos['ano'], anos['municipios'], color=AZUL, width=0.6)
    ax[1].set_title('b. Municipal networks that received', fontsize=9, color=TINTA, loc='left')
    for k in ax:
        k.set_xticks(anos['ano']); k.grid(axis='x', visible=False)
    for i, r in anos.iterrows():
        ax[0].text(r['ano'], r['total_bi'], f"{r['total_bi']:.1f}", ha='center', va='bottom', fontsize=7, color=TINTA2)
        ax[1].text(r['ano'], r['municipios'], f"{int(r['municipios']):,}", ha='center', va='bottom', fontsize=7, color=TINTA2)
    salvar(fig, 'f1_vaat_anos')

    # F2: dose against the 2021 VAAT position
    fig, ax = plt.subplots(figsize=(4.2, 2.8))
    s = a[a['x'] <= 1.0]
    ax.scatter(s['x'], s['dose_previsto_2025'], s=3, color=AZUL, alpha=0.35, lw=0)
    ax.axvline(0, color=CINZA, lw=0.8, ls=':')
    ax.set_xlabel('Position x = VAAT 2021 / VAAT-MIN 2021 - 1')
    ax.set_ylabel('Predicted dose (R\\$ 1,000 of 2025\nper weighted student, 2021-2025)')
    salvar(fig, 'f2_dose_posicao')

    # F3: event studies of spending per student, ln spending and ln enrollment
    e22 = ler('22_evento_gasto.csv'); e24 = ler('24_gasto_exploratorio.csv')
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.5))
    evento(ax[0], e22, AZUL, 'Estimate')
    ax[0].set_title('a. Spending per student (R\\$)', fontsize=9, color=TINTA, loc='left')
    evento(ax[1], e24[e24['analise'] == 'ln spending'], AZUL, '', escala=100)
    ax[1].set_title('b. ln spending (x 100)', fontsize=9, color=TINTA, loc='left')
    evento(ax[2], e24[e24['analise'] == 'ln enrollment'], AZUL, '', escala=100)
    ax[2].set_title('c. ln enrollment (x 100)', fontsize=9, color=TINTA, loc='left')
    for k in ax:
        k.set_xticks([2015, 2017, 2019, 2021, 2023, 2025]); k.tick_params(axis='x', labelsize=7)
    fig.tight_layout()
    salvar(fig, 'f3_evento_gasto')

    # F4: enrollment by network (fundamental, early and late grades)
    e25 = ler('25_evento_matriculas.csv')
    fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.5), sharey=True)
    for k, (etapa, titulo) in zip(ax, (('fund_ai', 'a. Early grades of fundamental'), ('fund_af', 'b. Late grades of fundamental'))):
        for (rede, cor, rot, m, dx) in (('municipal', AZUL, 'Municipal network', 'o', -0.15), ('estadual', LARANJA, 'State network', 's', 0.0),
                                       ('total', AQUA, 'All networks', '^', 0.15)):
            evento(k, e25[e25['serie'] == f'ln_{etapa}_{rede}'], cor, rot, marcador=m, deslocamento=dx, escala=100)
        k.set_title(titulo + ' (ln x 100)', fontsize=9, color=TINTA, loc='left')
        k.set_xticks([2015, 2017, 2019, 2021, 2023, 2025]); k.tick_params(axis='x', labelsize=7)
    ax[0].legend(fontsize=7, loc='lower left')
    fig.tight_layout()
    salvar(fig, 'f4_matriculas_redes')

    # F9: where the spending came from (fixed 2019 denominator)
    e29 = ler('29_evento_receitas.csv')
    fig, ax = plt.subplots(figsize=(5.4, 3.0))
    for serie, cor, rot, m, dx in (('gasto_educacao', AZUL, 'Education spending', 'o', -0.15),
                                   ('fundeb_recebido', LARANJA, 'Transfers from the state Fundeb', 's', 0.0),
                                   ('vaat_recebido', AQUA, 'VAAT money received', '^', 0.15)):
        evento(ax, e29[e29['serie'] == serie], cor, rot, marcador=m, deslocamento=dx)
    prev = e29[(e29['serie'] == 'vaat_previsto') & (e29['ano'] >= 2021)]
    ax.scatter(prev['ano'] + 0.15, prev['beta'], s=20, facecolors='none', edgecolors=CINZA, lw=1.1, zorder=3,
               label='VAAT money predicted by the dose')
    ax.set_xticks([2015, 2017, 2019, 2021, 2023, 2025])
    ax.set_ylabel('R\\$ of 2025 per student enrolled in 2019,\nper R\\$ 1,000 of dose, relative to 2019')
    ax.legend(fontsize=7, loc='upper left')
    salvar(fig, 'f9_decomposicao')
    for serie in ('gasto_educacao', 'fundeb_recebido', 'vaat_recebido', 'vaat_previsto', 'complementacao_uniao', 'fundeb_liquido'):
        t = e29[e29['serie'] == serie].set_index('ano')
        num[f'decomp_{serie}'] = {int(k): [float(v['beta']), float(v['se'])] for k, v in t.iterrows()}
        num[f'decomp_{serie}_p_pre_wild'] = float(t['p_pre_wild'].iloc[0])
    rec = e24[e24['analise'] == 'VAAT money received per enrolled student'].set_index('ano')['beta']
    num['vaat_recebido_por_matricula'] = {int(k): float(v) for k, v in rec.items()}

    # F8: municipal creche enrollment
    fig, ax = plt.subplots(figsize=(4.2, 2.6))
    evento(ax, e25[e25['serie'] == 'ln_creche_municipal'], AZUL, '', escala=100)
    ax.set_xticks([2015, 2017, 2019, 2021, 2023, 2025])
    ax.set_title('Municipal creche enrollment (ln x 100)', fontsize=9, color=TINTA, loc='left')
    salvar(fig, 'f8_creche')

    # F5: dose-response curve of spending per student
    c = ler('22_p1_curva.csv')
    fig, ax = plt.subplots(figsize=(4.2, 2.7))
    ax.fill_between(c['dose'], c['lo'], c['hi'], color=AZUL, alpha=0.15, lw=0)
    ax.plot(c['dose'], c['att'], color=AZUL)
    ax.axhline(0, color=CINZA, lw=0.8)
    ax.set_xlabel('Predicted dose (R\\$ 1,000 per weighted student)')
    ax.set_ylabel('ATT(d), change in spending\nper student 2019-2025 (R\\$)')
    salvar(fig, 'f5_curva_gasto')

    # F6: event studies of N with the linear pre-trend
    e26 = ler('26_evento.csv')
    fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.6), sharey=True)
    for k, g in zip(ax, (5, 9)):
        t = e26[e26['analise'] == f'N {g}th grade']
        evento(k, t, AZUL, 'Estimate')
        pre = t[t['ano'].between(2009, 2017)]
        X = np.column_stack([np.ones(len(pre)), pre['ano'] - 2019])
        cf = np.linalg.lstsq(X, pre['beta'], rcond=None)[0]
        xs = np.arange(2005, 2026)
        k.plot(xs, cf[0] + cf[1] * (xs - 2019), color=LARANJA, ls='--', lw=1.2, label='Linear trend, 2009-2017')
        k.set_title(f'{"a" if g == 5 else "b"}. N, {g}th grade (points per R\\$ 1,000)', fontsize=9, color=TINTA, loc='left')
        k.set_xticks(list(range(2005, 2026, 4))); k.tick_params(axis='x', labelsize=7)
        num[f'trend_slope_{g}'] = float(cf[1] * 2)
    ax[0].legend(fontsize=7, loc='upper left')
    fig.tight_layout()
    salvar(fig, 'f6_evento_N')

    # F7: learning estimates at the 75th percentile of the dose, in student SD
    p2 = ler('26_p2.csv'); dentro = ler('26_dentro.csv'); poder = ler('14_poder.csv').set_index(ler('14_poder.csv').columns[0])['valor']
    linhas = []
    for g in (5, 9):
        r = p2[p2['grade'] == g].iloc[0]
        linhas.append((f'{g}th grade: long difference (plan)', r['beta_p75_dp'], r['lo_p75_dp'], r['hi_p75_dp']))
        t = e26[(e26['analise'] == f'N {g}th grade') & (e26['ano'] == 2025)].iloc[0]
        b, se = t['beta2025_menos_tendencia'], t['se_menos_tendencia']
        k = P75 * SD_N[g]
        linhas.append((f'{g}th grade: event study net of linear trend', b * k, (b - 1.96 * se) * k, (b + 1.96 * se) * k))
        w = dentro[dentro['especificacao'] == f'within municipality (municipal minus state), {g}th grade'].iloc[0]
        linhas.append((f'{g}th grade: within municipality', w['beta_p75_dp'], w['lo_p75_dp'], w['hi_p75_dp']))
        num[f'trend_corrected_{g}_sd'] = [b * k, (b - 1.96 * se) * k, (b + 1.96 * se) * k]
    fig, ax = plt.subplots(figsize=(5.4, 2.8))
    for i, (rot, b, lo, hi) in enumerate(linhas[::-1]):
        ax.plot([lo, hi], [i, i], color=AZUL, lw=1.4)
        ax.plot(b, i, 'o', color=AZUL, ms=5)
    ax.set_yticks(range(len(linhas))); ax.set_yticklabels([l[0] for l in linhas[::-1]], fontsize=7.5)
    ax.axvline(0, color=CINZA, lw=0.8)
    esperado = poder['efeito_esperado_dp_aluno']
    ax.axvline(esperado, color=LARANJA, lw=1.0, ls='--')
    ax.text(esperado, len(linhas) - 0.4, ' expected under U.S. returns', color=TINTA2, fontsize=7, va='center')
    ax.set_xlabel('Effect at the 75th percentile of the dose (student standard deviations)')
    ax.grid(axis='y', visible=False)
    salvar(fig, 'f7_aprendizagem')

    # T1: descriptive statistics by dose group
    m25 = ler('25_matriculas_redes.csv')
    m19 = m25[m25['ano'] == 2019].pivot_table(index='cod_ibge', columns='rede', values=['fund_ai', 'fund_af'], aggfunc='sum', fill_value=0)
    est_fund = (m19[('fund_ai', 'estadual')] + m19[('fund_af', 'estadual')])
    pub_fund = sum(m19[(e, r)] for e in ('fund_ai', 'fund_af') for r in ('estadual', 'municipal') if (e, r) in m19.columns)
    a['parcela_estadual'] = a['ibge'].map(est_fund / pub_fund.where(pub_fund > 0))
    a['cresc_mat'] = 100 * np.log(a['matriculas_2019'] / a['matriculas_2015'])
    ideb_n = {}
    for g, nome in ((5, 'divulgacao_anos_iniciais_municipios_2025'), (9, 'divulgacao_anos_finais_municipios_2025')):
        x = pd.read_excel(os.path.join(DADOS, 'inep', nome, nome + '.xlsx'), header=9)
        x = x[x['REDE'] == 'Municipal']
        a[f'N{g}_2019'] = a['ibge'].map(pd.Series(pd.to_numeric(x['VL_NOTA_MEDIA_2019'], errors='coerce').values,
                                                   index=pd.to_numeric(x['CO_MUNICIPIO'], errors='coerce')))
    pos = a['dose_previsto_2025'] > 0
    terc = pd.qcut(a.loc[pos, 'dose_previsto_2025'], 3, labels=['low', 'middle', 'high'])
    a['grupo'] = 'zero'
    a.loc[pos, 'grupo'] = terc.astype(str)
    a['pop_mil'] = np.exp(a['ln_pop_2020']) / 1000
    vars_ = [('Networks', None, 0), ('VAAT 2021 (R\\$ per weighted student)', 'vaat2021', 0),
             ('Predicted dose (R\\$ 1,000)', 'dose_previsto_2025', 2), ('Spending per student 2019 (R\\$ of 2025)', 'gasto_aluno_2019', 0),
             ('Municipal enrollment 2019', 'matriculas_2019', 0), ('Enrollment growth 2015-2019 (log points x 100)', 'cresc_mat', 1),
             ('State share of public fundamental enrollment 2019', 'parcela_estadual', 2), ('INSE 2019', 'inse_2019', 2),
             ('Population 2020 (thousands, median)', 'pop_mil', 1), ('Northeast', 'nordeste', 2), ('N, 5th grade, 2019', 'N5_2019', 2),
             ('N, 9th grade, 2019', 'N9_2019', 2)]
    grupos = ['zero', 'low', 'middle', 'high']
    linhas = []
    for rot, col, d in vars_:
        cel = []
        for gr in grupos:
            s = a[a['grupo'] == gr]
            if col is None:
                cel.append(f'{len(s):,}'.replace(',', '{,}'))
            elif col == 'pop_mil':
                cel.append(f(s[col].median(), d))
            else:
                cel.append(f(s[col].mean(), d))
        linhas.append(rot + ' & ' + ' & '.join(cel) + ' \\\\')
        if col == 'cresc_mat':          # the same growth within states: group indicators with state fixed effects
            s_ = a[np.isfinite(a['cresc_mat'])]
            X = pd.get_dummies(s_[['grupo', 'uf']].astype(str)).astype(float)
            X = X.drop(columns=['grupo_zero', X.filter(like='uf_').columns[0]]); X['c'] = 1.0
            coef = dict(zip(X.columns, np.linalg.lstsq(X.values, s_['cresc_mat'].values, rcond=None)[0]))
            dentro_uf = {gr: coef[f'grupo_{gr}'] for gr in grupos[1:]}
            linhas.append('\\quad within state, relative to zero dose & -- & ' + ' & '.join(f(dentro_uf[gr], 1) for gr in grupos[1:]) + ' \\\\')
            num['t1_cresc_mat_dentro_uf'] = dentro_uf
    tabela('t1_descritivas', 'Dose group & Zero & Low & Middle & High', linhas,
           'Means over the 5,208 municipal networks of the main sample, unless stated. Low, middle and high are terciles of the '
           'positive predicted dose. Enrollment growth: municipal-network enrollment, Censo Escolar; within state: coefficients of the '
           'dose groups in a regression of the growth on group indicators and state fixed effects. N: standardized Saeb mean '
           'of the municipal network (0 to 10).', 'lrrrr')
    num['t1_cresc_mat'] = a.groupby('grupo')['cresc_mat'].mean().to_dict()

    # T2: spending per student (P1)
    p1 = ler('22_p1.csv'); rb = ler('22_p1_robustez.csv')
    linhas = []
    r = p1.iloc[0]
    linhas.append(f'Long difference, $\\beta$ & {f(r.beta, 1)}{estrelas(r.p)} & ({f(r.se, 1)}) & [{f(r.lo, 1)}, {f(r.hi, 1)}] & {n(r.n)} \\\\')
    for i, nome in ((1, 'ATT$^o$'), (2, 'Mean of $h\'(D)$ over the treated')):
        r = p1.iloc[i]
        linhas.append(f'{nome} & {f(r.beta, 1)} & ({f(r.se, 1)}) & [{f(r.lo, 1)}, {f(r.hi, 1)}] & {n(r.n)} \\\\')
    r = p1.iloc[3]
    linhas.append(f'Benchmark: predicted VAAT money, 2025 & {f(r.beta, 1)} & ({f(r.se, 1)}) & & \\\\')
    r = e24[(e24['analise'] == 'VAAT money received per enrolled student') & (e24['ano'] == 2025)].iloc[0]
    linhas.append(f'Benchmark: VAAT money received, 2025 & {f(r.beta, 1)} & ({f(r.se, 1)}) & & \\\\')
    linhas.append('\\midrule')
    for _, r in rb.iloc[1:].iterrows():
        k_ = r['especificacao'].split(' ', 1)[0]
        linhas.append(f'({k_}) {ROB[k_]} & {f(r.beta, 1)}{estrelas(r.p)} & ({f(r.se, 1)}) & [{f(r.lo, 1)}, {f(r.hi, 1)}] & {n(r.n)} \\\\')
    tabela('t2_gasto', 'Specification & Estimate & (SE) & 95\\% interval & Networks', linhas,
           'Change in spending per student from 2019 to 2025, in reais of 2025, per R\\$ 1,000 of cumulative predicted dose. State '
           'fixed effects; covariates INSE 2019, ln population 2020 and ICMS share 2019; errors clustered by immediate region '
           '(509 clusters). ATT$^o$ and $h\'$: cubic B-spline in the dose, bootstrap over immediate regions (999 draws). '
           'Benchmarks: the predicted and the received 2025 VAAT money per enrolled student (received includes the adjustments) regressed '
           'on the dose with the same specification. '
           'Robustness rows follow the numbering of Section 8 of the plan. $^{*}$ $p<0.1$, $^{**}$ $p<0.05$, $^{***}$ $p<0.01$.', 'lrrcr')

    # T3: S2
    s2 = ler('22_s2.csv')
    nomes = {'gasto_infantil_aluno': 'Spending per student, early childhood (R\\$)', 'gasto_fundamental_aluno': 'Spending per student, fundamental (R\\$)',
             'ln_mat_creche': 'ln enrollment, creche', 'ln_mat_pre': 'ln enrollment, pre-school', 'integral_creche': 'Full-time share, creche',
             'integral_pre': 'Full-time share, pre-school', 'integral_fundamental': 'Full-time share, fundamental',
             'alunos_turma_ai': 'Students per class, early grades', 'docentes_100_alunos': 'Teachers per 100 students',
             'superior_infantil': 'Teachers with higher education, early childhood (\\%)',
             'superior_fundamental': 'Teachers with higher education, fundamental (\\%)', 'horas_creche': 'Daily hours, creche',
             'horas_pre': 'Daily hours, pre-school', 'horas_fundamental_ai': 'Daily hours, early grades'}
    linhas = []
    for c, rot in nomes.items():
        cel = []
        for ano in (2023, 2025):
            r = s2[(s2['desfecho'] == c) & (s2['ano'] == ano)].iloc[0]
            d = 1 if c.startswith('gasto') else 4
            cel.append(f'{f(r.beta, d)} & ({f(r.se, d)}) & {f(r.q_bh, 3)}')
        linhas.append(rot + ' & ' + ' & '.join(cel) + ' \\\\')
    tabela('t3_insumos', ' & \\multicolumn{3}{c}{2019 to 2023} & \\multicolumn{3}{c}{2019 to 2025} \\\\\n\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\n'
           'Outcome & $\\beta$ & (SE) & $q$ & $\\beta$ & (SE) & $q$', linhas,
           'Change from 2019, per R\\$ 1,000 of predicted dose (summed up to the outcome year). Specification as in Table 2. '
           '$q$: Benjamini-Hochberg over the 28 tests.', 'lrrrrrr')

    # T4: learning (P2 and S1)
    s1 = ler('26_s1.csv')
    linhas = []
    for g in (5, 9):
        r = p2[p2['grade'] == g].iloc[0]
        linhas.append(f'N, {g}th grade (P2) & {f(r.beta, 4)} & ({f(r.se, 4)}) & {f(r.p_holm, 3)} & {f(r.beta_p75_dp, 3)} & [{f(r.lo_p75_dp, 3)}, {f(r.hi_p75_dp, 3)}] \\\\')
    linhas.append('\\midrule')
    rot = {'ideb': 'Ideb', 'mat': 'Mathematics (points)', 'por': 'Portuguese (points)', 'P': 'Flow indicator P', 'N': 'N, 2019 to 2023', 'INSE': 'INSE of the network, 2019 to 2023'}
    for _, r in s1.iterrows():
        nome = rot[r['desfecho']] + ('' if pd.isna(r['grade']) else f', {int(r["grade"])}th grade')
        d = 3 if r['desfecho'] in ('mat', 'por') else 4
        linhas.append(f'{nome} & {f(r.beta, d)} & ({f(r.se, d)}) & {f(r.q_bh, 3)} & {f(r.beta_p75_dp, 3)} & \\\\')
    tabela('t4_aprendizagem', 'Outcome & $\\beta$ & (SE) & Adjusted $p$ & At p75, SD & 95\\% interval at p75, SD', linhas,
           'Change from 2019 to 2025 unless stated, per R\\$ 1,000 of predicted dose. Specification as in Table 2. P2: Holm-adjusted '
           '$p$ across the two grades; S1 (below the line): Benjamini-Hochberg $q$ over 11 tests. SD: student standard deviations '
           '(one point of N is 0.507 SD in the 5th grade and 0.574 in the 9th; scores use the student SD of public schools in 2023).', 'lrrrrc')

    # T5: within municipality
    linhas = []
    for _, r in dentro.iterrows():
        nome = r['especificacao'].rsplit(',', 1)[0]
        nome = nome[0].upper() + nome[1:]
        linhas.append(f'{nome}, {int(r.grade)}th grade & {f(r.beta, 4)} & ({f(r.se, 4)}) & {f(r.beta_p75_dp, 3)} & [{f(r.lo_p75_dp, 3)}, {f(r.hi_p75_dp, 3)}] & {n(r.n)} \\\\')
    tabela('t5_dentro', 'Outcome & $\\beta$ & (SE) & At p75, SD & 95\\% interval & Municipalities', linhas,
           'Change in N from 2019 to 2025, municipalities where both the municipal and the state network have N in 2019 and 2025. '
           'Specification as in Table 2.', 'lrrrcr')

    # T6: kink, in panels with the units of each block
    k = ler('23_kink.csv').set_index('teste')

    def kl(teste, rot, escala=1.0, d=2):
        r = k.loc[teste]
        ic = f'[{f(r.lo / escala, d)}, {f(r.hi / escala, d)}]' if pd.notna(r['lo']) else ''
        p_ = '' if pd.isna(r['p']) else ('$<$0.005' if r['p'] < 0.005 else f(r.p, 3))
        return f'\\quad {rot} & {f(r.estimativa / escala, d)} & {ic} & {p_} \\\\'

    def painel(t):
        return f'\\multicolumn{{4}}{{l}}{{\\textit{{{t}}}}} \\\\'

    linhas = [painel('A. Pass-through: reais of spending per real of 2021 complementation (fuzzy kink)'),
              kl('pass-through, main (MSE-optimal h, local linear)', 'Main (MSE-optimal $h$, local linear)'),
              kl('pass-through, local quadratic', 'Local quadratic'), kl('pass-through, h = 0.1', '$h = 0.1$'),
              kl('pass-through, h = 0.2', '$h = 0.2$'),
              kl('difference in kinks: pre-period change (2016-17 to 2018-19)', 'Pre-period change, 2016-17 to 2018-19 (should be 0)'),
              kl('difference in kinks: main minus pre-period change', 'Main minus pre-period change'),
              kl('data check: complementation recorded as revenue in 2021', 'Data check: complementation recorded as revenue (should be 1)'),
              painel('B. Kinks in levels: R\\$ 1,000 per enrolled student per unit of $x$ (sharp kink)'),
              kl('first-stage kink (reais per enrolled student per unit of x)', 'First stage: 2021 complementation at $x = 0$', 1000),
              kl('reduced-form kink in spending', 'Reduced form: spending at $x = 0$', 1000),
              kl('permutation test (h = 0.2, 200 placebo thresholds)', 'Reduced form at $x = 0$, $h = 0.2$; $p$ from 200 placebo thresholds', 1000)]
    for x_ in ('-0.10', '-0.05', '+0.05', '+0.10'):
        linhas.append(kl(f'placebo threshold x = {x_}', f'Spending at placebo threshold $x = {x_}$', 1000))
    linhas += [painel('C. Predetermined variables: units of each variable per unit of $x$ (sharp kink)'),
               kl('predetermined: 2019 spending per student (reais of 2021)', '2019 spending per student (R\\$ 1,000 of 2021)', 1000),
               kl('predetermined: INSE 2019', 'INSE 2019'), kl('predetermined: ln population 2020', 'ln population 2020'),
               kl('predetermined: ICMS share 2019', 'ICMS share of current revenue 2019'),
               painel('D. Density'),
               f'\\quad Density of $x$ at the threshold & & & {f(k.loc["density test at x = 0", "p"], 3)} \\\\']
    tabela('t6_kink', 'Test & Estimate & Robust 95\\% interval & $p$', linhas,
           'Regression kink at the 2021 threshold (\\texttt{rdrobust}, local linear, triangular kernel, MSE-optimal bandwidth unless '
           'stated). $x$: position relative to the 2021 threshold, $\\text{VAAT}_{2021}/4{,}846.26 - 1$. Outcome: change in education '
           'spending per enrolled student between 2018-2019 and 2021-2022, reais of 2021. Panel A divides the kink in spending by the '
           'kink in the 2021 complementation; panels B and C are kinks in the slope of each variable at the threshold. Density: test '
           'of \\citet{cattaneo2020}.', 'lrcr')

    # T7: revenue lines (exploratory, script 29)
    nomes7 = [('gasto_educacao', 'Education spending'), ('vaat_previsto', 'VAAT money predicted by the dose'),
              ('vaat_recebido', 'VAAT money received'), ('complementacao_uniao', 'Union complementation recorded as revenue'),
              ('fundeb_recebido', 'Transfers from the state Fundeb, gross'), ('deducao_fundeb', 'Own contribution to the state Fundeb'),
              ('fundeb_liquido', 'Transfers from the state Fundeb, net of the contribution'), ('receita_corrente', 'Current revenue'),
              ('impostos', 'Own taxes'), ('icms', 'ICMS quota'), ('fpm', 'FPM'), ('precatorios_fundef', 'Fundef court-ordered payments')]
    anos7 = (2018, 2020, 2021, 2023, 2025)
    rv7 = json.load(open(os.path.join(RES, '31_revisao.json')))
    linhas = []
    for c, rot in nomes7:
        t = e29[e29['serie'] == c].set_index('ano')
        cel = ['0' if c.startswith('vaat') and y < 2021 else          # no VAAT money before 2021
               f'{f(t.loc[y, "beta"], 0)} ({f(t.loc[y, "se"], 0)})' if y in t.index and pd.notna(t.loc[y, 'beta']) else '' for y in anos7]
        pp = '' if c.startswith('vaat') else f(t['p_pre_wild'].iloc[0], 3)
        # logs only for series that are positive in every municipality (not the Union complementation, zero in 2019 outside the
        # VAAF states, nor the net Fundeb transfers, negative for net contributors)
        lg = rv7['receitas_log'].get(c) if c not in ('complementacao_uniao', 'fundeb_liquido') else None
        lgc = f'{f(lg[0], 2)} ({f(lg[1], 2)})' if lg else ''
        linhas.append(rot + ' & ' + ' & '.join(cel) + f' & {pp} & {lgc} \\\\')
    tabela('t7_receitas', 'Series & 2018 & 2020 & 2021 & 2023 & 2025 & Pre-trend $p$ & $100 \\times \\Delta \\ln$, 2019--2025', linhas,
           'Event-study coefficients of the dose relative to 2019, standard errors in parentheses, in reais of 2025 per student enrolled '
           'in 2019, per R\\$ 1,000 of dose, with unit and state-by-year fixed effects and the covariates interacted with year. Revenues: '
           'municipal accounts (DCA, Annex I-C, gross revenue realized). Own contribution to the state Fundeb: the deduction recorded '
           'for it, in absolute value; municipalities without that line are missing in the two rows that use it. VAAT money: treatment '
           'data (December portarias and the 2023 and 2024 adjustments) times the weighted enrollment of the 2021 VAAT. Pre-trend $p$: '
           'wild cluster bootstrap test that the coefficients of 2015 to 2018 are zero (own taxes: 2018 only). Last column: long '
           'difference of 100 times the log of each series in reais of 2025, from 2019 to 2025, per R\\$ 1,000 of dose, with the '
           'specification of Table~\\ref{tab:gasto} (municipalities with positive values in both years). Exploratory, not in the plan.', 'lrrrrrrr')

    # T8: learning in all public schools of the municipality (exploratory, script 30)
    pb = ler('30_publica.csv')
    linhas = []
    curto = {'All public schools': 'All public schools', 'All public schools, same municipalities as the municipal network':
             'All public schools, common sample', 'Municipal network, same municipalities': 'Municipal network, common sample',
             'All public schools, 2025 net of the 2009-2017 linear trend': 'All public schools, net of the linear trend'}
    for g in (5, 9):
        linhas.append(f'\\multicolumn{{7}}{{l}}{{\\textit{{{g}th grade}}}} \\\\')
        for _, r in pb[pb['grade'] == g].iterrows():
            nome = '\\quad ' + curto[r['especificacao'].rsplit(',', 1)[0]]
            pp = f(r['p_pre_wild'], 3) if pd.notna(r['p_pre_wild']) else ''
            nn = n(r['n']) if pd.notna(r['n']) else ''
            linhas.append(f'{nome} & {f(r.beta, 4)} & ({f(r.se, 4)}) & {f(r.beta_p75_dp, 3)} & '
                          f'[{f(r.lo_p75_dp, 3)}, {f(r.hi_p75_dp, 3)}] & {nn} & {pp} \\\\')
    tabela('t8_publica', 'Outcome & $\\beta$ & (SE) & At p75, SD & 95\\% interval & Municipalities & Pre-trend $p$', linhas,
           'Change in N from 2019 to 2025 per R\\$ 1,000 of predicted dose, with state fixed effects, the covariates of the main '
           'specification and errors clustered by immediate region. All public schools: the Saeb mean of the state, municipal and '
           'federal schools of the municipality in Inep\'s Ideb files, which the movement of students between networks does not change. '
           'Common sample: municipalities where both all public schools and the municipal network have N in 2019 and 2025. '
           'Net of the linear trend: the 2025 event-study coefficient minus the extrapolation of a line fitted to the coefficients of '
           '2009 to 2017, as pre-registered for the municipal network, with a normal-approximation interval; pre-trend $p$ from the wild '
           'cluster bootstrap. SD: student standard deviations at the 75th percentile of the dose. Exploratory, not in the plan.',
           'lrrrcrr')
    num['publica'] = {r['especificacao']: [float(r['beta_p75_dp']), float(r['lo_p75_dp']), float(r['hi_p75_dp'])] for _, r in pb.iterrows()}

    # ---- tables and figure added after the independent review (script 31 and registered results left out of the draft)
    rv = json.load(open(os.path.join(RES, '31_revisao.json')))
    num['revisao'] = rv

    # T9: municipalities never habilitated in 2021 (plan, Section 3)
    nh = ler('31_nunca_habilitadas.csv').set_index('grupo')
    cols = ['main sample', 'habilitated later', 'never habilitated in 2021']
    defs = [('Municipalities', 'municipios', None), ('Northeast (share)', 'nordeste', 2), ('Population 2020 (thousands, median)', 'pop_mediana_mil', 1),
            ('Reported the 2019 accounts (share)', 'reporta_dca_2019', 3), ('Spending per student 2019 (R\\$ of 2025)', 'gasto_aluno_2019', 0),
            ('INSE 2019', 'inse_2019', 2), ('N, 5th grade, 2019', 'N_5_2019', 2)]
    linhas = [rot + ' & ' + ' & '.join(n(nh.loc[c, col]) if d is None else f(nh.loc[c, col], d) for c in cols) + ' \\\\' for rot, col, d in defs]
    tabela('t9_nunca_habilitadas', ' & Main sample & Habilitated later & Never habilitated in 2021', linhas,
           'Municipal networks. Main sample: the networks in the mid-2021 list (Portarias Interministeriais 3 and 4/2021). Habilitated '
           'later: the 105 networks that received in 2021 without being in that list. Never habilitated in 2021: all other municipalities '
           '(Brasília, Fernando de Noronha and Boa Esperança do Norte, which had no municipal network in 2021, excluded). Means unless stated; spending and N as in Table~\\ref{tab:descritivas}.', 'lrrr')

    # T10: pre-registered heterogeneity of P1 and P2
    h1 = ler('22_p1_heterogeneidade.csv').assign(desfecho='Spending per student (R\\$)')
    h2 = ler('26_p2_heterogeneidade.csv')
    rotg = {'Northeast': 'Northeast', 'INSE 2019 below the median': 'INSE 2019 below the median', 'IEI share above the median': 'IEI share above the median'}
    linhas = []
    for nome, h, d in (('Spending per student (R\\$), P1', h1, 1), ('N, 5th grade, P2', h2[h2['desfecho'] == 'N 5th grade'], 4),
                       ('N, 9th grade, P2', h2[h2['desfecho'] == 'N 9th grade'], 4)):
        linhas.append(f'\\multicolumn{{6}}{{l}}{{\\textit{{{nome}}}}} \\\\')
        for _, r in h.iterrows():
            linhas.append(f'\\quad {rotg[r["grupo"]]} & {f(r.beta_dentro, d)} ({f(r.se_dentro, d)}) & {f(r.beta_fora, d)} ({f(r.se_fora, d)}) & '
                          f'{f(r.diferenca, d)} & ({f(r.se_diferenca, d)}) & {f(r.p_diferenca, 3)} \\\\')
    tabela('t10_heterogeneidade', 'Group & In the group & Outside & Difference & (SE) & $p$', linhas,
           'Pre-registered interactions of the dose with each group indicator (plan, Section 8), one regression per row, with the '
           'specification of Table~\\ref{tab:gasto}. Coefficients per R\\$ 1,000 of predicted dose, standard errors in parentheses; '
           'changes from 2019 to 2025.', 'lrrrrr')

    # T11: spending per student in reais and in logs
    gl = ler('31_gasto_niveis_logs.csv')
    linhas = [f'From {r.base} & {f(r.beta_reais, 1)} & ({f(r.se_reais, 1)}) & {f(r.beta_log, 2)} & ({f(r.se_log, 2)}) & {n(r.n)} \\\\' for _, r in gl.iterrows()]
    tabela('t11_gasto_logs', 'Long difference & Reais & (SE) & $100 \\times \\Delta \\ln$ & (SE) & Networks', linhas,
           'Change in spending per student to 2025 per R\\$ 1,000 of predicted dose, in reais of 2025 and in log points; specification of '
           'Table~\\ref{tab:gasto}. The first row in reais is the pre-registered estimate. Exploratory except that row.', 'lrrrrr')

    # T12: ATT^o of the secondary outcomes (S2 and S1)
    s2 = ler('22_s2.csv'); s1 = ler('26_s1.csv')
    rot_s1 = {'ideb': 'Ideb', 'mat': 'Mathematics (points)', 'por': 'Portuguese (points)', 'P': 'Flow indicator P', 'N': 'N, 2019 to 2023', 'INSE': 'INSE of the network, 2019 to 2023'}
    linhas = ['\\multicolumn{4}{l}{\\textit{Spending by stage and school inputs (S2), 2019 to 2025}} \\\\']
    for c, rot in nomes.items():
        r = s2[(s2['desfecho'] == c) & (s2['ano'] == 2025)].iloc[0]
        d = 1 if c.startswith('gasto') else 4
        linhas.append(f'\\quad {rot} & {f(r.att_o, d)} & [{f(r.att_o_lo, d)}, {f(r.att_o_hi, d)}] & {f(r.beta, d)} \\\\')
    linhas.append('\\multicolumn{4}{l}{\\textit{Secondary learning outcomes (S1), 2019 to 2025 unless stated}} \\\\')
    for _, r in s1.iterrows():
        nome = rot_s1[r['desfecho']] + ('' if pd.isna(r['grade']) else f', {int(r["grade"])}th grade')
        d = 3 if r['desfecho'] in ('mat', 'por') else 4
        linhas.append(f'\\quad {nome} & {f(r.att_o, d)} & [{f(r.att_o_lo, d)}, {f(r.att_o_hi, d)}] & {f(r.beta, d)} \\\\')
    tabela('t12_att_secundarios', 'Outcome & ATT$^o$ & 95\\% interval & $\\beta$', linhas,
           'ATT$^o$: average effect on networks with positive dose relative to zero-dose networks, from the cubic B-spline in the dose '
           'with the fixed effects and covariates of Table~\\ref{tab:gasto}; intervals from 999 bootstrap draws over immediate regions. '
           '$\\beta$: the dose coefficient of Tables~\\ref{tab:insumos} and~\\ref{tab:aprendizagem}, per R\\$ 1,000 of predicted dose.', 'lrcr')

    # T13: the trend correction of the learning event studies, and the balanced panel
    td = ler('31_tendencia.csv')
    linhas = []
    for _, r in td.iterrows():
        linhas.append(f'{r.serie} & {f(r.beta, 4)} & {f(r.nivel_2019, 4)} & {f(r.inclinacao * 6, 4)} & {f(r.liquido, 4)} & {f(r.liquido_origem, 4)} ({f(r.se_origem, 4)}) \\\\')
    linhas.append('\\midrule')
    for g in (5, 9):
        t = e26[(e26['analise'] == f'N {g}th grade, balanced panel') & (e26['ano'] == 2025)].iloc[0]
        linhas.append(f'Municipal network, balanced panel, {g}th grade & {f(t.beta, 4)} & & & {f(t.beta2025_menos_tendencia, 4)} & \\\\')
    tabela('t13_tendencia', ' & & \\multicolumn{2}{c}{Fitted line (2009--2017)} & \\multicolumn{2}{c}{2025 net of the line} \\\\\n'
           '\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}\nEvent study & 2025 coefficient & Level in 2019 & Slope $\\times$ 6 & Pre-registered & Through zero in 2019',
           linhas,
           'Coefficients of the dose on N per R\\$ 1,000, relative to 2019. Pre-registered correction: a line with free intercept fitted to '
           'the coefficients of 2009 to 2017 and extrapolated to 2025; it subtracts the level of the line in 2019 plus six years of its slope. '
           'Through zero: the same line forced to pass through zero in 2019, the reference year (exploratory; standard error by the delta '
           'method). Balanced panel: networks with N in every round (pre-registered robustness check).', 'lrrrrr')

    # T14: HonestDiD relative-magnitudes bounds
    hd = {g: ler(f'27_honestdid_{g}.csv').set_index('Mbar') for g in (5, 9)}
    linhas = []
    for m in ('original', '0.5', '1.0', '1.5', '2.0'):
        rot = 'Original interval' if m == 'original' else f'$\\bar M = {float(m):g}$'
        linhas.append(rot + ' & ' + ' & '.join(f'[{f(hd[g].loc[m, "lb"], 4)}, {f(hd[g].loc[m, "ub"], 4)}]' for g in (5, 9)) + ' \\\\')
    linhas.append('Breakdown $\\bar M$ & ' + ' & '.join(f(hd[g].loc['breakdown', 'lb'], 1) for g in (5, 9)) + ' \\\\')
    tabela('t14_honestdid', ' & 5th grade & 9th grade', linhas,
           'Relative-magnitudes bounds of \\citet{rambachan2023} for the 2025 event-study coefficient of N per R\\$ 1,000 of predicted dose '
           '(HonestDiD 0.2.8), pre-registered for $\\bar M \\in \\{0.5, 1, 1.5, 2\\}$. The breakdown value is zero because the original '
           'interval already includes zero. In the simulations behind the plan\'s addendum, with 2025 three rounds after the reference '
           'year, these bounds were wide even with exactly parallel trends.', 'lcc')

    # F10: dose-response curves of learning (P2)
    cv = ler('26_p2_curva.csv')
    fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.6), sharey=True)
    for ax, g in zip(axs, (5, 9)):
        c = cv[cv['grade'] == g]
        k = SD_N[g]
        ax.fill_between(c['dose'], c['lo'] * k, c['hi'] * k, color=AZUL, alpha=0.15, lw=0)
        ax.plot(c['dose'], c['att'] * k, color=AZUL)
        ax.axhline(0, color=CINZA, lw=0.8)
        ax.set_title(f'{"a" if g == 5 else "b"}. N, {g}th grade', fontsize=9, loc='left')
        ax.set_xlabel('Predicted dose (R\\$ 1,000)')
    axs[0].set_ylabel('ATT(d), student SD')
    salvar(fig, 'f10_curva_aprendizagem')

    # numbers quoted in the text
    num['p75'] = P75
    num['efeito_esperado_dp'] = float(esperado)
    num['mde_5ano_dp'] = float(poder['mde_5ano_dp_aluno'])
    json.dump(num, open(os.path.join(RES, '28_numeros.json'), 'w'), indent=1, default=float)
    print(json.dumps(num, indent=1, default=float))
