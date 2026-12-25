"""Private drafts, Dec 11 2026: (A) /replays/ as a method page, (B) a new top for /replays/wildfire/.
Every number is read from a committed file here (pins.json, the x-spread READINGs, WHAT-STANDS,
the state page, the public right-whale page). Writes out/method.html and out/wildfire-top.html. [C]"""
import json, re, html, os, math, subprocess
H = os.path.expanduser('~/Projects')
WM = f'{H}/wildfire-maptest'
OTR = f'{H}/on-the-record'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
os.makedirs(OUT, exist_ok=True)
SITE = 'https://providenceontherecord.org'

WFA = os.environ.get('WFA', f'{H}/wildfire-atlas')      # another checkout of it
pins = json.load(open(f'{WFA}/out/pins.json'))['pins']
def P(k, i=0):
    return pins[k]['v'][i]
def R(path, rx, g=1, flags=0):
    t = open(path).read()
    m = re.search(rx, t, flags)
    assert m, (path, rx)
    return m.group(g)
e = html.escape

# ---------- numbers ----------
fs_auc, ct_auc = P('ct_W-COUNT', 1), P('ct_W-COUNT', 0)
# Dec 24 2026 (x-wf-map-scars): x-spread-count was a registered test; its file lacked fires of 2020-2024. The page gives its program's figures on the corrected
# file (wildfire-atlas src/count_rebuild.py) and says what was filed; its word is the same in both, or this stops. The test list keeps the filed row.
CT_NEW, CT_OLD = open(f'{WFA}/data/count/COUNT.txt').read(), open(f'{WM}/x-spread-count/COUNT.txt').read()
def ct_read(t):
    q = re.search(r'^W-COUNT: E ([\d.]+)  bp ([\d.]+)  D -([\d.]+)  95% \[-([\d.]+), -([\d.]+)\].*->  (.*)$', t, re.M); w = re.search(r'window 151\s+W-COUNT D -([\d.]+)', t); assert q and w
    rows = [(int(a), float(b), float(c), d) for a, b, c, d in re.findall(r'^\s*bp:\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+(\S+)', t, re.M)]; assert len(rows) == 10
    return dict(count=float(q[1]), map=float(q[2]), gap=float(q[3]), hi=float(q[4]), lo=float(q[5]), word=q[6], wide=float(w[1]), bp=rows, top=rows[-1][3])
ctn, cto = ct_read(CT_NEW), ct_read(CT_OLD); bp = ctn['bp']
assert ctn['word'] == cto['word'] == 'THE MAP BEATS THE COUNT' and ctn['map'] == fs_auc and ctn['count'] == ct_auc and (cto['top'], ctn['top']) == ('0.59', '0.61')
_ca = [r.rsplit(',', 2)[1] for r in open(f'{WFA}/data/count/mtbs_added.csv').read().splitlines()[1:]]; ct_nf, ct_ac = len(_ca), sum(map(float, _ca))
ca26 = P('hx_ca26', 2)

l48_half = pins['pr_K-AMOUNT-HALF-DAY']['v']
can_car = pins['pr_K-CANADA-AMOUNT']['v']; can_own = pins['pr_ca_own']['v']
au_car = pins['ab_K-AU-AMOUNT']['v']; au_own = pins['ab_K-AU-OWN-AMOUNT']['v']
med_car = pins['ab_K-MED-AMOUNT']['v']; med_own = pins['ab_K-MED-OWN-AMOUNT']['v']
w_l48, w_ca, w_au, w_med = P('pr_width_W1'), P('pr_width_WC'), P('ab_width_AU'), P('ab_width_MED')
_PRT = f'{WM}/x-spread-product/PRODUCT.txt'
_m = re.search(r'K-AMOUNT-HALF-DAY with REF in place of WX \(held out by year\)\s+([\d.]+) \[([\d.]+), ([\d.]+)\]\s+(\d+) fires', open(_PRT).read()); assert _m
l48_ref = [float(_m[1]), float(_m[2]), float(_m[3]), float(_m[4])]          # from size, time and night alone - what is known at the look
w_ref = float(re.search(r'L48 HALF-DAY REF \(held out by year\)\s+band x([\d.]+)', open(_PRT).read())[1])
assert abs(l48_ref[0]-0.792) < 1e-9 and abs(w_ref-31.02) < 1e-9

PR = f'{WM}/x-spread-product/PRODUCT.txt'
ex_q = R(PR, r'"(By the next look the fire will add between 54.*?)"')
ex_out = R(PR, r'(It added 1,794 cells.*?band missed, bound missed)')
# x-wf-live-recompute: a cell is 90 m on a side, 0.81 ha = 2.0016 acres; PRODUCT.txt prints cells x 0.81 as acres. The cells are right.
_ac = 8100 / 4046.8564224; _hd = json.load(open(H + '/wildfire-maptest/x-spread-product/product.json'))['examples']['HALF-DAY']
assert ex_q.count('(44 to 1,261 acres)') == 1 and ex_out.count('(1,453 acres)') == 1
ex_q = ex_q.replace('(44 to 1,261 acres)', f"({_hd['cells_lo'] * _ac:,.0f} to {_hd['cells_hi'] * _ac:,.0f} acres)"); ex_out = ex_out.replace('(1,453 acres)', f'({1794 * _ac:,.0f} acres)')
ST = f'{WM}/x-spread-sensors/SENSORS.txt'
sen = {k: (float(R(ST, rf'W-CHANCE {k}\s+(?:BEATS|AT) CHANCE\s+c = ([\d.]+)')), R(ST, rf'W-CHANCE {k}\s+(BEATS CHANCE|AT CHANCE)')) for k in ('STARTS','LARGE','TOWN','MAP')}
sen_rand = float(R(ST, r'RANDOM median [\d.]+, 97\.5th ([\d.]+)')); sen_med = float(R(ST, r'RANDOM median ([\d.]+), 97\.5th')); sen_h = float(R(ST, r'W-HOURS SOME\s+rule MAP\s+H = ([\d.]+)'))
assert sen['MAP'][1] == 'BEATS CHANCE' and sen['TOWN'][1] == 'AT CHANCE'
S2 = f'{WM}/x-spread-sensors2/SENSORS2.txt'
half = R(S2, r'W-HALF BETWEEN\s+N_half = (\d+) \(H [\d.]+\) \[(\d+), (\d+)\]', 0); hn, hlo, hhi = re.search(r'N_half = (\d+) \(H [\d.]+\) \[(\d+), (\d+)\]', half).groups()
rhalf = R(S2, r'W-RANDOM-HALF (\d+)')
SW = f'{WM}/x-spread-sensorswest/SENSORSWEST.txt'
sw = {k: (float(R(SW, rf'W-CHANCE {k}\s+BEATS CHANCE\s+c = ([\d.]+)')), int(R(SW, rf'W-CHANCE {k}\s+BEATS CHANCE\s+c = [\d.]+ \((\d+)/69\)'))) for k in ('STARTS','MAP')}
sw_med = float(R(SW, r'W-CHANCE STARTS.*?RANDOM median ([\d.]+)'))
swh = json.loads(R(SW, r'N for half the hours \(1550 = never by 1500\): (\{.*?\})'))
ZT = open(f'{WM}/x-spread-zoo/ZOO.txt').read()
_z = re.search(r'W-ZOO-DAY\s+d = .*? ([-+][\d.]+) \[([-+][\d.]+), ([-+][\d.]+)\] over 840 fires.*?c_P ([\d.]+)\s+->\s+A SHARPER BAND', ZT); assert _z
zoo_d, zoo_c = float(_z[1]), float(_z[4])
_w = re.search(r'DAY: every entry.*?PICK\s+score [\d.]+\s+coverage [\d.]+\s+width x([\d.]+).*?M0\s+score [\d.]+\s+coverage [\d.]+\s+width x([\d.]+)', ZT[ZT.index('  DAY: every entry'):], re.S); assert _w
zoo_wp, zoo_w0 = float(_w[1]), float(_w[2])
assert re.search(r'W-ZOO-HALF-DAY .*?NO SHARPER', ZT)
Z2 = open(f'{WM}/x-spread-zoo2/ZOO2.txt').read()
AT = open(f'{WM}/x-spread-alert/ALERT.txt').read()
CT = open(f'{WM}/x-spread-cameras/CAMERAS.txt').read()
FT2 = open(f'{WM}/x-spread-frontier/FRONTIER.txt').read()
SH = open(f'{WM}/x-spread-shutoffs/SHUTOFFS.txt').read()
RFT = open(f'{WM}/x-spread-redflag/REDFLAG.txt').read()
IWT = open(f'{WM}/x-spread-inwarn/INWARN.txt').read()
TST = open(f'{WM}/x-spread-twostage/TWOSTAGE.txt').read()
assert re.search(r'W-TWOSTAGE: THE TWO-STAGE RULE HOLDS MORE', TST)
_ts = re.search(r'c\(TS\(g\)\) = [\d.]+ \(([\d.]+) of 62\); c\(F.s top 1%\) = [\d.]+ \((\d+)\)', TST); ts_n, ts_f = round(float(_ts[1])), int(_ts[2])
_ts2 = re.search(r'2021-24 \(n 22, warned \d+\): [\d.]+ / [\d.]+ / [\d.]+  \(([\d.]+) / (\d+) /', TST); ts_l, ts_lf = round(float(_ts2[1])), int(_ts2[2])
OST = open(f'{WM}/x-spread-oldscars/OLDSCARS.txt').read()
assert re.search(r'THE WORD: W-SCARS NO DIFFERENCE', OST)
os_r = float(re.search(r'W-SCARS: Rho ([\d.]+)', OST)[1]); os_y = float(re.search(r'scar age Y-1..Y-3 \(own mixed steps\): ([\d.]+)', OST)[1])
assert re.search(r'W-INSIDE: SOMEWHAT', IWT)
_iw = re.search(r'California \(n (\d+)\): F ([\d.]+) / ([\d.]+) /', IWT); iw_ca = float(_iw[3])
_iw2 = re.search(r'the rest \(n (\d+)\): F ([\d.]+) / ([\d.]+) /', IWT); iw_rest = float(_iw2[3])
iw_g = float(re.search(r'\n  g: ([\d.]+) / ([\d.]+) /', IWT)[2])
assert re.search(r'W-WARN: THE WARNING HOLDS MORE', RFT)
_rf = re.search(r'all 62 \(n 62\): ([\d.]+) / ([\d.]+) / ([\d.]+)', RFT); rf_r, rf_f = float(_rf[1]), float(_rf[2])
rf_q = float(re.search(r'q_R = ([\d.]+) of the domain', RFT)[1])
NCT = open(f'{WM}/x-spread-nowcast/NOWCAST.txt').read()
FGT = open(f'{WM}/x-spread-fight/FIGHT.txt').read()
assert re.search(r'W-FIGHT-HALF-DAY .*?THE RECORD KNOWS AS MUCH', FGT) and re.search(r'W-FIGHT-DAY .*?THE RECORD KNOWS AS MUCH', FGT)
assert re.search(r'W-HOUR: NO SHARPER', NCT)
_nc = re.search(r'REF ([\d.]+) \(x([\d.]+)\); GOES ([\d.]+) \(x([\d.]+)\)', NCT); nc_x0, nc_x1 = float(_nc[2]), float(_nc[4])
HC = open(f'{WM}/x-spread-homeclock/HOMECLOCK.txt').read()
assert re.search(r'W-AHEAD: THE FIRE LEADS THE ALERT', HC) and re.search(r'W-REACH: WITHIN THREE HOURS', HC)
_hc = re.search(r'W-REACH: WITHIN THREE HOURS - ([\d.]+) \[', HC); hc_med = float(_hc[1])
hc_n = int(re.search(r'W-AHEAD: .*? n=(\d+)', HC)[1]); hc_lead = round(float(re.search(r'W-AHEAD: THE FIRE LEADS THE ALERT - ([\d.]+)', HC)[1]) * hc_n)
hc_sub1 = round(float(re.search(r'share H-T0 < 1 h ([\d.]+)', HC)[1]) * hc_n)
FWT = open(f'{WM}/x-spread-frontwind/FRONTWIND.txt').read()
assert re.search(r'W-WIND: NO DIFFERENCE', FWT) and re.search(r'W-SHUT: PARTLY', FWT)
_fw = re.search(r'all 62 \(n 62\): FW ([\d.]+)/([\d.]+)/[\d.]+/[\d.]+; F ([\d.]+)/([\d.]+)/', FWT); assert _fw
fw_c1, f_c1 = round(float(_fw[2]) * 62), round(float(_fw[4]) * 62)
_fs = re.search(r's_W = ([\d.]+)', open(f'{WM}/x-spread-frontwind/READING.md').read()); assert _fs
fw_s = float(_fs[1])
# Dec 19 2026 (registrar): x-spread-frontgust (48dfca9) and x-spread-townlist (0d4801a), every figure read from the committed .txt
FGU = open(f'{WM}/x-spread-frontgust/FRONTGUST.txt').read()
assert re.search(r'^W-GUST: NO DIFFERENCE$', FGU, re.M) and re.search(r'^W-SPAN: NO DIFFERENCE$', FGU, re.M)
_fg1 = re.search(r'D = c\(FG, 1%\) - c\(F, 1%\) = [\d.]+ - [\d.]+ = [-+][\d.]+ \(([\d.]+) vs ([\d.]+) of 62\)', FGU); assert _fg1
_fg2 = re.search(r'D2 = c\(FS, 1%\) - c\(F, 1%\) = [\d.]+ - [\d.]+ = [-+][\d.]+ \(([\d.]+) vs ([\d.]+) of 62\); interval \[([-+][\d.]+),', FGU); assert _fg2
fg_c1, fs_c1, fgf_c1 = round(float(_fg1[1])), round(float(_fg2[1])), round(float(_fg1[2]))
assert fgf_c1 == f_c1 == round(float(_fg2[2])) and float(_fg2[3]) == 0.0   # the two-day interval starts exactly at 0
TLT = open(f'{WM}/x-spread-townlist/TOWNLIST.txt').read()
_tl1 = re.search(r'W-LIST: NO BETTER THAN CHANCE - c_T = ([\d.]+) \[[\d.]+, [\d.]+\] \(chance ([\d.]+); (\d+) burned towns in the universe of ([\d,]+)\)', TLT); assert _tl1
_tl2 = re.search(r'W-WRC:\s+WRC HOLDS MORE - D = c\(T\) - c\(R\) = [-+][\d.]+ \[[-+][\d.]+, [-+][\d.]+\]; c\(R\) = ([\d.]+) ', TLT); assert _tl2
tl_n, tl_u = int(_tl1[3]), _tl1[4]; tl_t, tl_r = round(float(_tl1[1]) * tl_n), round(float(_tl2[1]) * tl_n)
# Dec 22 2026: x-spread-wrc2024 (cold run 0c90c8f) - the same count on WRC's May 2024 table, read from the committed .txt
WRT = open(f'{WM}/x-spread-wrc2024/WRC2024.txt').read()
_wr1 = re.search(r'W-WRC: WRC HOLDS MORE - .*?c\(R24\) = [\d.]+ \[[\d.]+, [\d.]+\] \(([\d.]+) of (\d+)\)', WRT); assert _wr1
_wr2 = re.search(r'W-PIN: THE COUNT HOLDS - [\d.]+ of the (\d+) on the May 2024 table against ([\d.]+) on the April 2026 one', WRT); assert _wr2
wr_k, wr_n = int(float(_wr1[1])), int(_wr1[2])
assert 0 < float(_wr1[1]) - wr_k < 1 and int(_wr2[1]) == tl_n and round(float(_wr2[2])) == tl_r      # the fraction is one town on the cutoff
# Dec 20 2026 (registrar): x-spread-nextday (9688d9a), x-spread-townday (238b571), x-spread-townmap (47612d6), every figure read from the committed .txt
NXT = open(f'{WM}/x-spread-nextday/NEXTDAY.txt').read()
assert re.search(r'^W-NEXT: NO DIFFERENCE$', NXT, re.M)
_nx = re.search(r'c\(NX\) = [\d.]+ \(([\d.]+) of (\d+)\) \[[\d., ]+\]; c\(F20\) = [\d.]+ \(([\d.]+) of (\d+)\)', NXT); assert _nx
nx_c, nx_n, nx_f = round(float(_nx[1])), int(_nx[2]), round(float(_nx[3])); assert int(_nx[4]) == nx_n
TDT = open(f'{WM}/x-spread-townday/TOWNDAY.txt').read()
_td1 = re.search(r'W-DAY:\s+NEITHER - D1 = c\(K\) - c\(R\) = [-+][\d.]+ \[[-+]?[\d.]+, [-+]?[\d.]+\]; c\(K\) = ([\d.]+) ', TDT); assert _td1
assert re.search(r'W-JOINT: NO DIFFERENCE - ', TDT)
_td3 = re.search(r'W-YEAR:\s+SOME - h = ([\d.]+) \[[\d.]+, [\d.]+\] \(chance ([\d.]+)\)', TDT); assert _td3
td_n = int(re.search(r'floor: PASS - (\d+) burned town-years', TDT)[1]); td_k = round(float(_td1[1]) * td_n)
td_h, td_ch = float(_td3[1]), float(_td3[2])
TMT = open(f'{WM}/x-spread-townmap/TOWNMAP.txt').read()
_tm1 = re.search(r'W-FROZENMAP: NEITHER - D_T = c\(M16\) - c\(T\) = [-+][\d.]+ \[[-+]?[\d.]+, [-+]?[\d.]+\]; c\(M16\) = [\d.]+ \[[\d.]+, [\d.]+\] \(([\d.]+) of (\d+)\)', TMT); assert _tm1
assert re.search(r'W-VINTAGE:\s+WRC HOLDS MORE - ', TMT)
tm_m, tm_n = round(float(_tm1[1])), int(_tm1[2]); assert tm_n == tl_n
# Dec 20 2026, afternoon (registrar): x-spread-start10 (01f4fb0) and x-spread-townyear (b07560f), every figure read from the committed .txt
S10 = open(f'{WM}/x-spread-start10/START10.txt').read()
assert re.search(r'^W-GUST: THE GUST ADDS$', S10, re.M) and re.search(r'^W-SPAN: THE GUST ADDS OVER THE TWO DAYS$', S10, re.M)
_s1 = re.search(r'D = c\(FG, 1%\) - c\(F, 1%\) = [\d.]+ - [\d.]+ = [-+][\d.]+ \(([\d.]+) vs ([\d.]+) of (\d+)\)', S10); assert _s1
_s2 = re.search(r'D2 = c\(FS, 1%\) - c\(F, 1%\) = [\d.]+ - [\d.]+ = [-+][\d.]+ \(([\d.]+) vs ([\d.]+) of (\d+)\)', S10); assert _s2
s10_g, s10_f, s10_n, s10_s = round(float(_s1[1])), round(float(_s1[2])), int(_s1[3]), round(float(_s2[1]))
assert s10_f == round(float(_s2[2])) and int(_s2[3]) == s10_n
TYT = open(f'{WM}/x-spread-townyear/TOWNYEAR.txt').read()
assert re.search(r'^W-YEAR: SOME$', TYT, re.M)
_ty = re.search(r'h = ([\d.]+) \[[\d.]+, [\d.]+\] on (\d+) burned town-years, 2017-2025; chance 1/9', TYT); assert _ty
ty_h, ty_n = float(_ty[1]), int(_ty[2])
ty_ch = float(re.search(r'chance 1/9 = ([\d.]+);', TYT)[1])
_ty66 = re.search(r'h on 2017-2020 alone \(not seen\): n (\d+), h ([\d.]+)', TYT); assert _ty66
ty66_n, ty66_h = int(_ty66[1]), float(_ty66[2])
# Dec 20 2026, evening (registrar): the four checks on x-spread-start10 - loyo 8811502, region ac96def, band e68110d, placebo 3d6d419; every figure read from the committed .txt
LOY = open(f'{WM}/x-spread-start10-loyo/LOYO.txt').read()
assert re.search(r'^W-LOYO: HOLDS WITHOUT ANY ONE YEAR$', LOY, re.M) and re.search(r'^W-LOYO-SPAN: HOLDS OVER THE TWO DAYS WITHOUT ANY ONE YEAR$', LOY, re.M)
lo_min_y = int(re.search(r'smallest D_-y: without (\d{4}) \(', LOY)[1])
RGN = open(f'{WM}/x-spread-start10-region/REGION.txt').read()
assert re.search(r'^W-REST: THE GUST ADDS$', RGN, re.M) and re.search(r'^W-CA: NO DIFFERENCE$', RGN, re.M)
_rca = re.search(r'W-CA: NO DIFFERENCE\n  D = c\(FG\) - c\(F\) = [\d.]+ - [\d.]+ = ([-+][\d.]+) \(n (\d+);', RGN); _rre = re.search(r'W-REST: THE GUST ADDS\n  D = c\(FG\) - c\(F\) = [\d.]+ - [\d.]+ = ([-+][\d.]+) \(n (\d+);', RGN); assert _rca and _rre
rg_ca, rg_ca_n, rg_re, rg_re_n = float(_rca[1]), int(_rca[2]), float(_rre[1]), int(_rre[2]); assert rg_ca_n + rg_re_n == s10_n
BND = open(f'{WM}/x-spread-start10-band/BAND.txt').read()
assert re.search(r'^W-BAND: THE GUST ADDS$', BND, re.M) and re.search(r'^W-BAND-SPAN: THE GUST ADDS OVER THE TWO DAYS$', BND, re.M) and re.search(r'^W-TOP: NO DIFFERENCE$', BND, re.M)
_bb = re.search(r'W-BAND: THE GUST ADDS\n  D = .*? \(n (\d+);', BND); _bt = re.search(r'W-TOP: NO DIFFERENCE\n  D = .*? \(n (\d+);', BND); assert _bb and _bt
bd_n, bt_n = int(_bb[1]), int(_bt[1]); assert bd_n + bt_n == s10_n
PLC = open(f'{WM}/x-spread-start10-placebo/PLACEBO.txt').read()
assert re.search(r'^W-PLACEBO: THE PLACEBO HURTS$', PLC, re.M) and re.search(r"^W-YEAR: THIS YEAR'S GUST ADDS$", PLC, re.M)
_pl = re.search(r'D_P = c\(FG_P\) - c\(F\) = [\d.]+ - [\d.]+ = [-+][\d.]+ \(([\d.]+) vs ([\d.]+) of (\d+)\)', PLC); assert _pl
pl_gp = round(float(_pl[1])); assert round(float(_pl[2])) == s10_f and int(_pl[3]) == s10_n
# Dec 20 2026, night: the start10 passage rewritten from START10-CLAIM.md (wildfire-maptest d556c1b); figures from out/start10-note/ (tables 2 and 4), cross-checked against the .txt pins above
import csv
_NT = f'{WM}/out/start10-note'
_t2 = {(r['subset'], r['comparison']): r for r in csv.DictReader(open(f'{_NT}/table2_paired.csv'))}
_t4 = {(r['check'], r['row']): r for r in csv.DictReader(open(f'{_NT}/table4_robustness.csv'))}
_a = _t2[('all 10+ (the word)', 'FG vs F')]; _a2 = _t2[('all 10+ (the word)', 'FS vs F')]
n10 = int(_a['n']); g10, l10 = int(_a['gains']), int(_a['losses'])
kF, kG, kS = round(float(_a['c_F']) * n10), round(float(_a['c_X']) * n10), round(float(_a2['c_X']) * n10)
assert (n10, kF, kG, kS) == (s10_n, s10_f, s10_g, s10_s) and kG - kF == g10 - l10
dG = [float(_a[k]) for k in ('D', 'ci_lo', 'ci_hi')]
_p = _t4[('placebo', 'D_P')]; dP = [float(_p[k]) for k in ('D', 'D_lo', 'D_hi')]; kP = round(kF + dP[0] * n10); assert kP == pl_gp
_lo = {r: _t4[(c, r)] for (c, r) in _t4 if c == 'loyo'}; _w = min(_lo, key=lambda r: float(_lo[r]['D'])); assert _w == f'without {lo_min_y}'
dLo = [float(_lo[_w][k]) for k in ('D', 'D_lo', 'D_hi')]
_ca, _re, _bd, _bt = _t4[('region', 'California')], _t4[('region', 'the rest')], _t4[('band', 'the 10-99 band')], _t4[('band', '100+')]
assert int(_ca['n']) == rg_ca_n and int(_re['n']) == rg_re_n and int(_bt['n']) == bt_n and int(_bd['n']) == bd_n
dCA, dRE, dBT, dBD = ([float(x[k]) for k in ('D', 'D_lo', 'D_hi')] for x in (_ca, _re, _bt, _bd))
_l = _t2[('2021-24', 'FG vs F')]; n24, g24, l24 = int(_l['n']), int(_l['gains']), int(_l['losses'])
_y20 = re.search(r'2020 alone: n (\d+); FG gains (\d+), losses (\d+)', LOY); assert _y20; y20 = int(_y20[2]) - int(_y20[3])
assert dCA[1] < 0 < dRE[1] and dBT[1] < 0 < dBD[1] and dP[2] < 0 and dG[1] > 0 and g24 == l24 and dLo[0] >= 0.05
def f3s(v): return f'{v:+.3f}'.replace('-', '\u2212')
def civ(v): return f'{f3s(v[0])}, 95% interval {f3s(v[1])} to {f3s(v[2])}'
TL = open(f'{WM}/x-spread-tail/TAIL.txt').read()
GJ = open(f'{WM}/x-spread-goesjump/GOESJUMP.txt').read()
_gj = re.search(r'W-HOW   RUNS: J = ([\d.]+) .*?RUN (\d+) AHEAD (\d+) on', GJ); assert _gj and re.search(r'W-SEEN  GOES SEES THEM', GJ)
gj_run, gj_ahead = int(_gj[2]), int(_gj[3])
ABT = open(f'{WM}/x-spread-abroad-tail/ABROADTAIL.txt').read()
assert re.search(r'WORDS \{"W-TAIL-ABROAD": "FAT", "W-GAP": "NOT SEPARATED"\}', ABT)
at_xi = float(re.search(r'xi70 abroad ([\d.]+) \(', ABT)[1]); at_l48 = float(re.search(r'xi70 L48 +([\d.]+) \(', ABT)[1])
at_au = float(re.search(r'beside xi70 AU: ([\d.]+)', ABT)[1]); at_med = float(re.search(r'beside xi70 MED: ([\d.]+)', ABT)[1])
SL = open(f'{WM}/x-spread-silent/SILENT_A1.txt').read()
_sl1 = re.search(r'W-ADOPT: ADOPTED\s+(\d+) of 52', SL); _sl2 = re.search(r'W-FIREUSE: MIXED\s+(\d+) of 52', SL); assert _sl1 and _sl2
_sl3 = re.search(r'T0 2017-2020\s+(\d+)\s+\d+ \([\d.]+\)\s+(\d+) \(', SL); _sl4 = re.search(r'T0 2021-2025\s+(\d+)\s+\d+ \([\d.]+\)\s+(\d+) \(', SL); assert _sl3 and _sl4
sl_any, sl_fire = int(_sl1[1]), int(_sl2[1]); sl_n1, sl_f1, sl_n2, sl_f2 = int(_sl3[1]), int(_sl3[2]), int(_sl4[1]), int(_sl4[2])
assert sl_n1 + sl_n2 == 52 and sl_f1 + sl_f2 == sl_fire
SL2 = open(f'{WM}/x-spread-silent/SILENT_A2.txt').read(); _sl2a = re.search(r'W-LOCAL: NOT ADOPTED\s+(\d+)/52', SL2); _sl2b = re.search(r'W-FIREUSE-LOCAL: NOT USED FOR FIRE\s+(\d+)/52', SL2); assert _sl2a and _sl2b
sl2_local, sl2_floc = int(_sl2a[1]), int(_sl2b[1])
SC = open(f'{WM}/x-spread-scaling/SCALING.txt').read()
_sc1 = re.search(r'W-SCALE: A RANDOM WALK - h = ([\d.]+) ', SC); _sc2 = re.search(r'W-SCALE-HALF: STALLS - h = ([\d.]+) ', SC); _sc3 = re.search(r'W-ADD: THE LARGEST STEP IS THE DAY', SC)
assert _sc1 and _sc2 and _sc3
sc_h, sc_hh = float(_sc1[1]), float(_sc2[1])
RF = open(f'{WM}/x-spread-redflag/REDFLAG.txt').read()
_rf = re.search(r'starts, warning and F \(fractional edge memberships\): both ([\d.]+), either ([\d.]+), neither ([\d.]+)', RF); assert _rf
_rq = re.search(r'q_R = ([\d.]+) of the domain', RF); _ro = re.search(r'area-time of warning AND F ([\d.]+)', RF); assert _rq and _ro
rf_both, rf_either, rf_neither = round(float(_rf[1])), round(float(_rf[2])), round(float(_rf[3]))
rf_q, rf_and = float(_rq[1]), float(_ro[1]); rf_union = 2 * rf_q - rf_and; rf_unwarned_inF = rf_either - 35
assert 62 - 35 == 27 and rf_either + rf_neither == 62
LD = open(f'{WM}/x-spread-lead/LEAD.txt').read()
assert re.search(r'W-LEAD: LOSES SOME', LD) and re.search(r'W-CAL: THE DAY ADDS BEYOND THE CALENDAR', LD)
_ld = {k: re.search(rf'  {k}: 0\.1% [\d.]+ \[[\d., ]+\] \([\d.]+\); 1% [\d.]+ \[[\d., ]+\] \(([\d.]+)\); 5% [\d.]+ \[[\d., ]+\] \(([\d.]+)\)', LD) for k in ('F0', 'F7', 'F14', 'K')}
assert all(_ld.values())
ld = {k: (round(float(v[1])), round(float(v[2]))) for k, v in _ld.items()}
SS = open(f'{WM}/x-spread-scarstart/SCARSTART.txt').read()
_ss = re.search(r'W-SCARSTART: NO DIFFERENCE\n  s_T = [\d.]+ \((\d+) of 62 on an old burn\); s_B = ([\d.]+) ', SS)
assert _ss, 'scarstart line'
ss_n, ss_b = int(_ss[1]), float(_ss[2])
CPS = open(f'{WM}/x-spread-campspots/CAMPSPOTS.txt').read(); CPJ = json.load(open(f'{WM}/x-spread-campspots/campspots.json'))
ALC = open(f'{WM}/x-spread-alertcode/ALERTCODE.txt').read(); _alc = re.search(r'W-SILENT-CODE\s+THE SILENCE STANDS\s+S = (\d+) of 69', ALC); assert _alc; alc_silent = int(_alc[1])
_alc2 = re.search(r'lag under classify_code: median ([\d.]+) h \[([\d.]+), ([\d.]+)\], censored (\d+)', ALC); assert _alc2; alc_none72 = int(_alc2[4])
_alc3 = re.search(r'A-G under classify_code: median ([\d.]+) h \[([\d.]+), ([\d.]+)\], n (\d+)', ALC); assert _alc3; alc_ag, alc_agn = float(_alc3[1]), int(_alc3[4])
assert (alc_silent, alc_none72, alc_agn) == (49, 32, 28), (alc_silent, alc_none72, alc_agn)
_cp1 = re.search(r'W-APART: BETWEEN - [\d.]+ \((\d+) of 159\)', CPS); _cp2 = re.search(r'W-CAUGHT: SOME - [\d.]+ \((\d+) of 159\)', CPS); assert _cp1 and _cp2
cp_apart, cp_caught = int(_cp1[1]), int(_cp2[1])
_seen = False; _gap = []
for r in CPJ['beside']['clusters_by_file']:
    if r['n_px'] > 0: _seen = True
    if _seen and r['n_px'] == 0 and r['pst'] < '09:00': _gap.append(r['pst'])
assert _gap, 'no dark stretch'
cp_dark0, cp_dark1 = _gap[0], _gap[-1]; cp_darkn = len(_gap)
cp_jump_ge = CPJ['beside']['share_nist_jump_ge_2p']
MM = open(f'{WM}/x-spread-memory/MEMORY.txt').read()
_mm = re.search(r'W-MEMORY: BETWEEN .*?H = ([\d.]+) h', MM); assert _mm
mm_h = float(_mm[1]); mm_day = float(re.search(r'day_pairs .*?H +([\d.]+) h', MM)[1])
assert re.search(r'W-TAIL: FAT ', TL) and re.search(r'W-WITHIN: EACH STEP IS ITS OWN ', TL)
tl_u90 = float(re.search(r'xi_u90 .*?u ([\d.]+)  above', TL)[1])
tl_rho = float(re.search(r'W-WITHIN: EACH STEP IS ITS OWN  \(([\d.]+),', TL)[1])
_tm = re.search(r'TX3584810143320240226 \| SMOKEHOUSE CREEK .*?\| ([\d.]+) \| \d+ \| \d+ \| [\d.]+ \| ([\d.]+)', TL); assert _tm
tl_gap, tl_max = float(_tm[1]), float(_tm[2])
assert re.search(r'W-ON: OFF IT', SH) and re.search(r'W-AIM: NO SHARPER THAN THE DAY', SH)
sh_s = float(re.search(r's = ([\d.]+) of the shutoff cell-day weight is frontier', SH)[1])
_s5 = re.search(r"At F's 5% edge \(.*?\): s ([\d.]+), r ([\d.]+), D \+([\d.]+)", SH); assert _s5
sh_s5, sh_r5 = float(_s5[1]), float(_s5[2])
_f1 = re.search(r'W-FRONT: CONCENTRATED\s+c = ([\d.]+) \(([\d.]+) of 62\) inside F', FT2); assert _f1
_f2 = re.search(r'W-DAY: THE DAY ADDS\s+D = c\(F, 1%\) - c\(M, 1%\) = ([\d.]+) - ([\d.]+) = \+([\d.]+)', FT2); assert _f2
fr_n, fr_map = int(round(float(_f1[2]))), float(_f2[2])
fr_c5 = float(re.search(r'all 62 \(n 62\): F [\d.]+/[\d.]+/([\d.]+)/', FT2)[1])
_c1 = re.search(r'W-SEEN\s+MOST ARE SEEN\s+s = ([\d.]+) \[([\d.]+), ([\d.]+)\]\s+\((\d+) of 44', CT); assert _c1
_c2 = re.search(r'W-PLACED THE NETWORK FAVOURS WHERE TOWN FIRES START\s+D = \+([\d.]+) \[\+([\d.]+), \+([\d.]+)\]\s+\(L = ([\d.]+)', CT); assert _c2
cam_seen, cam_land = int(_c1[4]), float(_c2[4])
cam_holes = re.search(r'holes \(catastrophes not seen\): (.*)', CT)[1]; cam_nh = cam_holes.count(';') + 1; assert cam_nh == 9
_a1 = re.search(r'W-LAG\s+LATE\s+median ([\d.]+) h \[([\d.]+), ([\d.]+)\], n 69, censored at 72 h: (\d+)', AT); assert _a1
_a2 = re.search(r'W-SILENT MANY SILENT\s+share ([\d.]+) \[([\d.]+), ([\d.]+)\], (\d+) of 69', AT); assert _a2
_a3 = re.search(r'W-ORDER\s+THE SATELLITE FIRST\s+median A-G ([\d.]+) h \[([\d.]+), ([\d.]+)\], n (\d+)', AT); assert _a3
al_none72, al_silent6, al_ag, al_agn = int(_a1[4]), int(_a2[4]), float(_a3[1]), int(_a3[4])
assert re.search(r'W-R2-HALF-DAY .*?->  NO SHARPER', Z2) and re.search(r'W-R2-DAY .*?->  NO SHARPER', Z2)
z2_hind = [float(x) for x in re.findall(r'X2-hindsight\s+\(27\) score [\d.]+\s+coverage [\d.]+\s+width x[\d.]+\s+\(\d+ rows, \d+ fires\); d vs PICK1 ([-+][\d.]+)', Z2)]
assert len(z2_hind) == 2, z2_hind   # half day, day
FT = f'{WM}/x-spread-frp/FRP.txt'
frp_day = float(R(FT, r'W-FRP-DAY\s+REF\+F - REF ([-+][\d.]+) \[')); frp_w = float(R(FT, r'WX\+F x([\d.]+)\)'))
assert R(FT, r'W-BAND .*?->  (NO NARROWING)') == 'NO NARROWING'

go_med_min = P('go_disc', 1) * 60
go_blind, go_blind_n, go_blind_of = P('go_blind', 0), int(P('go_blind', 3)), int(P('go_blind', 4))
go_before = int(P('go_before', 0))
vi_med = P('bl_window', 3)
gc_n, gc_cl = int(P('gc_clear', 3)), int(P('gc_clear', 5))
abroad = [('PT-PG', 'Pedrógão Grande, Portugal 2017'), ('GR-MT', 'Mati, Greece 2018'), ('AU-RS', 'Reedy Swamp (Tathra), NSW 2018'),
          ('AU-WO', 'Wooroloo, WA 2021'), ('US-LA', 'Lahaina morning fire, 2023'), ('US-LP', 'Lahaina afternoon fire, 2023'),
          ('CA-JS', 'Jasper south, Alberta 2024'), ('GR-VA', 'Varnavas, Greece 2024'), ('CL-LT', 'Las Tablas (Viña del Mar), Chile 2024')]
vi = {k: P('ba_' + k) for k, _ in abroad}
# Dec 23 2026 (x-wf-page-fix, after the audit x-wf-audit): two of the nine rows are Lahaina's, in Hawaii, so the median of all nine is not "abroad"
vi7 = sorted(v for k, v in vi.items() if not k.startswith('US-')); vi7_med = vi7[3]; assert len(vi7) == 7 and abs(vi7_med - 2.98) < 1e-9
vi8 = sorted(vi7 + [vi['US-LP']]); vi_lo, vi_hi = vi8[0], vi8[-1]; assert 0.45 < vi_lo < 0.55 and vi['US-LA'] > vi['US-LP']      # "half an hour"; the morning fire's 18.8 h is the pass that saw the afternoon fire
la_blk = int(R(f'{WM}/x-spread-goesabroad/READING.md', r'blocked at the origin for (\d+) minutes of the morning-afternoon gap')); la_blk_n = int(R(f'{WM}/x-spread-goesabroad/READING.md', r'23:10:20Z \((\d+) scans, about noon-1 pm HST\)'))
_al = {f['name'].title(): f for f in json.load(open(f'{WM}/x-spread-alertcode/alertcode.json'))['fires'] if f['state'] == 'CA' and f['year'] >= 2024}
al6 = sorted(((n, f['L_h']) for n, f in _al.items() if not f['A_censored']), key=lambda a: a[1]); alq = [n for n, h in al6 if h < 1]
assert len(_al) == len(al6) == 6 and alq == ['Palisades', 'Eaton', 'Mountain'] and [n for n, _ in al6[3:]] == ['Park', 'Airport', 'Borel'], al6
al_late = {n: f'{h:.1f}' for n, h in al6[3:]}
# Borel's first alert (Kern County, a Local Area Emergency) has its wildfire words only in the text sent to phones, which the registered count does not read; ALERTCODE.txt's widest count has it
al_borel = f"{float(re.search(r'Borel +silent True->False +Local Area Emergency \[LAE\] 201703_ReadyKern_Kern_County_OES +sent-T0 [+]([0-9.]+) h', ALC)[1]):.1f}"; assert (al_borel, al_late['Borel']) == ('3.3', '27.9')
_gjt = open(f'{WM}/x-spread-goesjump/GOESJUMP.txt').read(); gj_n, gj_f, gj_un = map(int, re.search(r'far patches (\d+) on (\d+) fires, UNSEEN (\d+)', _gjt).groups()); gj_un2 = gj_n - gj_run - gj_ahead - gj_un
assert (gj_n, gj_un, gj_un2) == (196, 13, 91) and re.search(r'UNCLEAR far 91:', open(f'{WM}/x-spread-goesjump/READING.md').read())
hc_first = int(R(f'{WM}/x-spread-homeclock/READING.md', r'a destroyed structure lies within p \(2\.5-4\.3 km\) of the origin, and on (\d+) of\s+those H = G'))
esc_n = int(R(f'{WM}/x-spread-sensorswest/READING.md', r'Watched by no rule at N = 350: (\d+) fires, all outside California')); assert esc_n == 11
cam_used = int(R(f'{WM}/x-spread-cameras/CAMERAS.txt', r'cameras used (\d+) \(left out on DEM nodata: 49\)')); assert cam_used + 49 == 1430
_ci = re.search(r'\| 2026: ed3, California cells \| 42 \| \d+% \([^)]*\) \| (\d+)% \((\d+)-(\d+)\)', open(f'{WM}/out/HELDOUT-2026-CA-CROSS.txt').read()); ca26_iv = f'{_ci[1]}%, 2 of 42, 90% interval {_ci[2]}\u2013{_ci[3]}%'; assert int(_ci[1]) == round(ca26) == round(200 / 42)
_st62 = re.findall(r'(20\d\d)-(\d\d)-(\d\d) 00:00:00: warn', open(f'{WM}/x-spread-redflag/REDFLAG.txt').read()); st_jja = sum(m in ('06', '07', '08') for _, m, _ in _st62); st_aut = sum((m, d) >= ('09', '22') for _, m, d in _st62); assert (len(_st62), st_jja, st_aut) == (62, 31, 15)
goes_ab = {'CL-LT': P('ga_lastablas', 0), 'US-LP': P('ga_lahaina_pm', 0)}
la_scans = int(P('ga_lahaina_am_between', 0))
ak_frac = float(R(f'{WM}/x-spread-alaska/ALASKA.txt', r'F / 0\.9545 = ([\d.]+)'))
_c = re.search(r'town-destroying alone: W-CLOUD .*?\(missed (\d+): CLOUD (\d+), CLEAR (\d+)', open(f'{WM}/x-spread-goescloud/CLOUD.txt').read()); assert _c
tc_missed, tc_cloud, tc_clear = int(_c[1]), int(_c[2]), int(_c[3]); assert tc_missed == go_blind_n == tc_cloud + tc_clear

RW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'static/replays/right-whale/index.html')  # Dec 21 2026: this checkout's copy (was {OTR}'s; the same file when run from the main folder)
rw_t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', open(RW).read())))
rw_gap = R(RW, r'Expected right-whale presence within 30 km of a working acoustic recorder, 2010-2025: ([\d.]+)%')
rw_gap23 = re.search(r'in 2023: ([\d.]+)%', rw_t)[1]
rw_strike_pct = re.search(r'top 5%: (\d+)% \(chance 5%; 90% 19-92%\)', rw_t)[1]
rw_rope_pct = re.search(r'top 25%: (\d+)% \(chance 25\.5%', rw_t)[1]
rw_gsl = re.search(r'top 5%: (\d+)% \(chance 5\.0%; 90% 0-31%\)', rw_t)[1]
man_model = re.search(r'density \(survey allocation\) x boat access, B2181 .*? top 5%: ([\d.]+)%', rw_t)[1]
man_v2 = re.search(r'habitat v2 with NHD water: density x boat access, B2197 .*? top 5%: ([\d.]+)%', rw_t)[1]
# Dec 23 2026: each version of the manatee field beside past deaths on the same water, from the tests' own outputs
def _mt(f):
    m = re.search(r'NOT MET - field ([\d.]+)% vs past ([\d.]+)% of 2017-23 watercraft deaths in the top 5%', open(f'{H}/manatee-atlas/out/{f}').read()); assert m, f
    return m.group(1), m.group(2)
man_t1, man_t2, man_t3 = _mt('DENSITY-TEST.txt'), _mt('HABITAT2.txt'), _mt('HABITAT3.txt')
man_past = re.search(r'habitat v2 with NHD water: past watercraft deaths through 2016 .*? top 5%: ([\d.]+)%', rw_t)[1]
assert (man_model, (man_v2, man_past)) == (man_t1[0], man_t2)
# Dec 21 2026: the right-whale page's fair test was corrected (7 of 8 -> 4 of 5: three of the eight strikes were humpback whales; whale-mesh
# atlas/REBUILD-NARW17-2026-12-20.md). The count, its n and the sightings null are read from the corrected page; the build stops if they move.
_rwn = re.search(r'fresh vessel-strike carcasses/injuries, Jan-Apr, 2012-22 \(n (\d+)\)', rw_t)
_rws = re.search(r'the same (\d+) of (\d+) against chance drawn where whales are reported \(sightings null\): chance (\d+)%, p ([\d.]+)', rw_t); assert _rwn and _rws
rw_strike_n, rw_sk, rw_sn, rw_sch, rw_sp = int(_rwn[1]), int(_rws[1]), int(_rws[2]), _rws[3], _rws[4]
assert (rw_strike_pct, rw_rope_pct, rw_gsl) == ('60', '64', '0'), (rw_strike_pct, rw_rope_pct, rw_gsl)
assert (rw_sk, rw_sn, rw_strike_n, rw_sch, rw_sp) == (3, 5, 5, '49', '0.49') and round(100 * rw_sk / rw_sn) == int(rw_strike_pct)
# Dec 22 2026: corrected again (4 of 5 -> 3 of 5: one length per ship, every day of January-April 2023, two strikes at NOAA's own coordinates). The page's
# count at the positions used before is read too. DATED: if this goes up on another day, change RW_DAY and the two whale pages' notes.
RW_DAY = 'Dec. 22, 2026'; assert f'<b>Correction, {RW_DAY}.</b>' in open(RW).read()
_rwb = re.search(r'At the positions used before it is (\d+) of (\d+), p ([\d.]+), not a clear difference either', rw_t); assert _rwb
rw_bk, rw_bn, rw_bp = int(_rwb[1]), int(_rwb[2]), _rwb[3]; assert (rw_bk, rw_bn, rw_bp) == (4, 5, '0.18')

# Dec 14 2026 (P1, P2 of wildfire-maptest's PUBLIC-STALE-2026-12-14c.md): the ledger and the state page are read as committed at HEAD
def HEADF(rel): return subprocess.run(['git', '-C', WM, 'show', f'HEAD:{rel}'], capture_output=True, text=True, check=True).stdout
def AT_(rev, rel): return subprocess.run(['git', '-C', WM, 'show', f'{rev}:{rel}'], capture_output=True, text=True, check=True).stdout
def ledger(txt):
    out = []
    for line in txt[txt.index('## Every test since'):].splitlines():
        if not line.startswith('| ') or line.startswith('| block') or line.startswith('|---'): continue
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        out.append((c[0], ' | '.join(c[1:-1]), c[-1]))
    return out
rows = ledger(HEADF('spark/WHAT-STANDS.md')); assert len({r[0] for r in rows}) == len(rows)
LEDGER = {b: (w, v) for b, w, v in rows}      # as filed; the last check before writing sets the page's rows against this
st_txt = HEADF('SPREAD-STATE-2026-12-09.md')
# Dec 22 2026: a dated notice says what was true on its day. The Dec 14 notices are built from the ledger and the state page as they stood when the
# notices went out (wildfire-maptest ca4e8f5, 7:12 pm; on-the-record 804ce93, 7:22 pm), so filing a test no longer rewrites them or stops the build.
D14 = 'ca4e8f5'
rows14, st14 = ledger(AT_(D14, 'spark/WHAT-STANDS.md')), AT_(D14, 'SPREAD-STATE-2026-12-09.md')
# P1: every written form the state page scores expectations by number - "Expectations: N of M" (any case, colon or not, singular or plural,
# line-wrapped) and "N of M expectations met". Words-only lines (entry 81's "expected met on W-PAIR and W-GRID", 54-69, 75) are not read.
def scored(txt):
    x = re.findall(r'(?i)\bexpectations?:?\s+(\d+) of (\d+)', txt) + re.findall(r'(?i)\b(\d+) of (\d+)\s+expectations met', txt)
    return sum(int(a) for a, b in x), sum(int(b) for a, b in x)
ex_met, ex_all = scored(st_txt)          # the page's own sentence: today's
ex14_met, ex14_all = scored(st14)        # the Dec 14 notice's
# what the page printed before: the one form it read ("Expectations: N of M"), rounded to quarters
exs_old = re.findall(r'Expectations: (\d+) of (\d+)', st14)
exo_met, exo_all = sum(int(a) for a, b in exs_old), sum(int(b) for a, b in exs_old)
assert round(exo_met / exo_all * 4) == 3 and ex14_all > exo_all, (exo_met, exo_all, ex14_all)

# ---------- Dec 14 2026 corrections: PUBLIC-CHECK-2026-12-14.md C3-C7 (staged on staged-corrections-2026-12-14; not published) ----------
# Every figure below is read by a regular expression from a committed wildfire-maptest file; the build stops if one moves.
def RD(rel, name='READING.md'): return open(f'{WM}/{rel}/{name}').read()
def row_i(block):
    ix = [i for i, r in enumerate(rows) if r[0] == block]; assert len(ix) == 1, block; return ix[0]
WORD = {2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven', 12: 'twelve',
        13: 'thirteen', 14: 'fourteen', 15: 'fifteen', 16: 'sixteen', 17: 'seventeen', 18: 'eighteen', 19: 'nineteen', 20: 'twenty',
        21: 'twenty-one', 22: 'twenty-two', 23: 'twenty-three', 24: 'twenty-four', 25: 'twenty-five', 26: 'twenty-six', 27: 'twenty-seven', 28: 'twenty-eight', 29: 'twenty-nine', 30: 'thirty'}
# C3 - the full-grid 12-hour figures the ledger prints, against the record's eye (x-spread-eye-overrun, x-spread-tubbs-rest)
fg_ts = float(re.search(r'W-OVERRUN STILL OVERRUNS \(Tubbs ([\d.]+)x\)', rows[row_i('x-spread-tsfull-cold')][2])[1])
fg_fg = float(re.search(r'W-OVERRUN STILL OVERRUNS \(([\d.]+)x\)', rows[row_i('x-spread-flamegate-cold')][2])[1])
assert re.search(r'W-OVERRUN: STILL OVERRUNS\.\*\* Tubbs ' + re.escape(f'{fg_fg:.2f}') + r'x', RD('x-spread-flamegate-cold'))
EO = RD('x-spread-eye-overrun')
_eo = re.search(r'\*\*W-MULTIPLE\*\*: Tubbs \*\*BETWEEN\*\* \(M_E ([\d.]+) = [\d,]+ / [\d,]+\); Marshall \*\*AS THE RECORD\*\* \(M_E ([\d.]+) = ', EO); assert _eo
eo_t, eo_m = float(_eo[1]), float(_eo[2])
_lk = re.search(r'Tubbs X\(TIME\) [\d,]+ at ([\d.]+) h \(of [\d,]+ at (\d+) h\), Marshall [\d,]+ at\s+([\d.]+) h', EO); assert _lk
lk_t, lk_h, lk_m = float(_lk[1]), int(_lk[2]), float(_lk[3])
assert re.search(r"\*\*W-STAGE\*\*: Tubbs \*\*THE LOOK'S TIMES\*\* .*?Marshall \*\*THE LOOK'S TIMES\*\*", EO)
TRS = RD('x-spread-tubbs-rest')
_tr = re.search(r'\*\*W-MEMBERS: NOT FIRM\*\* - I_K [\d.]+ to [\d.]+ over the (\d+) members; median ([\d.]+)', TRS); assert _tr
tr_n, tr_med = int(_tr[1]), float(_tr[2]); assert 0.4 < tr_med < 0.6          # "about half the record's"
tr_over3 = re.search(r'but (\w+) members pass 3 \(', TRS)[1]
n_fixed = re.search(r'the (\w+) fixed ember distances', rows[row_i('x-spread-kernel')][1])[1]
new3 = ('x-spread-eye-overrun', 'x-spread-runclock', 'x-spread-tubbs-rest'); [row_i(b) for b in new3]
# the count the page printed before the fix: WHAT-STANDS as committed just before the first of the three rows went in (0ba82e0, x-spread-ledger131)
_ws_old = subprocess.run(['git', '-C', WM, 'show', '0ba82e0~1:spark/WHAT-STANDS.md'], capture_output=True, text=True, check=True).stdout
_old_rows = [l.split('|')[1].strip() for l in _ws_old[_ws_old.index('## Every test since'):].splitlines() if l.startswith('| ') and not l.startswith('| block') and not l.startswith('|---')]
n_old = len(_old_rows); assert all(b not in _old_rows for b in new3) and set(_old_rows) <= {r[0] for r in rows14}
# P2: every run on the ledger at D14 that was not on it at 0ba82e0~1, named from the rows; the later ones are those after the three
new_all = [r[0] for r in rows14 if r[0] not in _old_rows]
new_all = list(new3) + [b for b in new_all if b not in new3] if set(new3) <= set(new_all) else new_all; assert len(new_all) == len(rows14) - n_old and new_all[:len(new3)] == list(new3), new_all
new_later = new_all[len(new3):]; assert new_later
# what the pages printed after the first correction (on-the-record 3b00ef4, Dec 14 10:25): the count, and which rows its list held
_lv_m = subprocess.run(['git', '-C', OTR, 'show', '3b00ef4:replays_pages/method.body.html'], capture_output=True, text=True, check=True).stdout
_lv_f = subprocess.run(['git', '-C', OTR, 'show', '3b00ef4:replays_pages/forecast.body.html'], capture_output=True, text=True, check=True).stdout
_k = len(new3); new_all = new_all[:_k] + [b for b in new_all[_k:] if f'<td>{b}</td>' in _lv_f] + [b for b in new_all[_k:] if f'<td>{b}</td>' not in _lv_f]
new_later = new_all[_k:]
n_mid = int(re.search(r'The wildfire ledger lists (\d+) tests one line each', _lv_m)[1]); assert n_mid == int(re.search(r'one line each \((\d+)\)</b>', _lv_f)[1])
mid = new_all[:n_mid - n_old]; after = new_all[n_mid - n_old:]
assert all(f'<td>{b}</td>' in _lv_f for b in mid) and not any(f'<td>{b}</td>' in _lv_f for b in after) and after
_v14 = {r[0]: r[2] for r in rows14}
mid_changed = [b for b in mid if f'<td>{e(_v14[b])}</td>' not in _lv_f]   # rows on the list since 10:25 whose verdict line has since been corrected
# C4 - x-spread-carrier's W-RUN, read by x-spread-entries' W-BACK
EN = RD('x-spread-entries')
assert re.search(r'\*\*W-BACK: THE CAP LEAKS BACK THROUGH FUEL\*\*', EN) and 'W-RUN BY FIRE (r Tubbs' in rows[row_i('x-spread-carrier')][2]
# C5 - x-spread-entries' W-COUNT and its five draws
_ct = re.search(r'\*\*W-COUNT: BY FIRE\*\* - S_TENTH Tubbs ([\d.]+), Marshall ([\d.]+)\. Tubbs is \*\*near\*\* its bar: [\d.]+ against "([\d.]+) or less"', EN); assert _ct
_dr = re.search(r'Its five draws: ([\d., ]+)\. Marshall\'s: ([\d., ]+)\.', EN); assert _dr
dr_t = [float(x) for x in _dr[1].split(', ')]; dr_m = [float(x) for x in _dr[2].split(', ')]; ct_bar = float(_ct[3])
assert sorted(dr_t)[len(dr_t) // 2] == float(_ct[1]) and sorted(dr_m)[len(dr_m) // 2] == float(_ct[2])
dr_under = sum(x <= ct_bar for x in dr_t)
C5_OLD = f'W-COUNT BY FIRE (Tubbs {_ct[1]}, Marshall {_ct[2]})'
C5_NEW = (f'W-COUNT BY FIRE (Tubbs {_ct[1]}, the median of {WORD[len(dr_t)]} draws {min(dr_t):.3f}-{max(dr_t):.3f}, {WORD[dr_under]} under the {ct_bar:g} bar; '
          f'Marshall {_ct[2]}, draws {min(dr_m):.3f}-{max(dr_m):.3f} - the draw decides it)')
# C6 - x-spread-decorrelate's W-HELD
DC = RD('x-spread-decorrelate')
_dc = re.search(r'inside the\s+perimeter grown (\d+) m the difference is gone \(D_HELD ([-+][\d.]+),', DC); assert _dc
_dc2 = re.search(r"the interval's upper end is ([\d.]+) from 0 on (\d+) pair fires", DC); assert _dc2
assert "W-HELD THE HOUR'S WIND TIES THEM" in rows[row_i('x-spread-decorrelate')][2]
# C7 - x-spread-kernel's W-WITHIN, through the record's eye (x-spread-eye)
_ey = re.search(r'\*\*W-EYE: BETWEEN\*\* - rho_EYE \+([\d.]+) \[', RD('x-spread-eye')); assert _ey
assert 'W-WITHIN THE FIRE SETS THE PACE' in rows[row_i('x-spread-kernel')][2]
# Dec 23 2026 (x-wf-doubles-page): fires counted twice. The frozen result files stay; the counts without the doubles are read, as committed, from
# plan/cold65 (doubles-page/COUNT.json, the recount; the two checks and the agency-point check beside it) and from wildfire-maptest's v65/siting-paper/doubles.json.
def PLANF(rel): return subprocess.run(['git', '-C', f'{H}/plan', 'show', f'HEAD:cold65/{rel}'], capture_output=True, text=True, check=True).stdout
CN = json.loads(PLANF('doubles-page/COUNT.json')); DBJ = json.loads(HEADF('v65/siting-paper/doubles.json')); RCJ = json.loads(PLANF('double-count/RECOUNT.json'))
COLD, AGC = PLANF('double-cold/COLD-CHECK.md'), PLANF('agency-rows/COLD-CHECK.md')
cb, cbo, cc, cco, cg, ca_, cs_, ct_ = CN['blind']['main'], CN['blind']['other way'], CN['cloud']['main'], CN['cloud']['other way'], CN['goes']['main'], CN['alerts']['main'], CN['starts']['main'], CN['towns']['main']
assert cb['D_ci'][1] < 0 < cbo['D_ci'][1] and cb['D'] < -2 and cc['bar'] == 'not met' and cco['bar'] == 'met' and cc['gap_ci'][0] > 0      # neither test can be read either way
assert cb['ratio_ci'][0] == cbo['ratio_ci'][0] == 1.0 and CN['size, low end over 20 other seeds']['main']['over_1'] == 0                          # W-SIZE's low end sits on its line
def h2(v): return f"{v['D']:+.2f} h [{v['D_ci'][0]:+.2f}, {v['D_ci'][1]:+.2f}]"
def g3(v): return f"{v['gap']:+.3f} [{v['gap_ci'][0]:+.3f}, {v['gap_ci'][1]:+.3f}]"
ANNOT = {
 'x-spread-blind': f"; Dec 23 recount, not a new test: doubles out of both groups, {cb['n'][0]} against {cb['n'][1]}, {h2(cb)}, which would read SEEN SOONER; complexes kept and their fires out, {cbo['n'][0]} against {cbo['n'][1]}, {h2(cbo)}, which would not. The test cannot tell. "
                   f"W-SIZE: {cb['size'][0]:.0f} against {cb['size'][1]:.0f} still, but the interval's low end falls to {cb['ratio_ci'][0]:.2f} both ways, on its line",
 'x-spread-goescloud': f"; Dec 23 recount, not a new test: doubles out of both groups, d {g3(cc)}, under the +0.20 bar; complexes kept and their fires out, {g3(cco)}, over it. The test cannot tell",
 'x-spread-carrier': '; W-RUN read the run\'s leak back through fuel, not the run (x-spread-entries, W-BACK) - r is not the town run\'s share',
 'x-spread-decorrelate': f'; W-HELD is thin (interval\'s upper end {_dc2[1]} from 0, {_dc2[2]} fires) and gone inside the perimeter grown {_dc[1]} m (D_HELD {_dc[2]}) - the tie it loosens sits in the model\'s burn outside the perimeter (x-spread-eye)',
 'x-spread-kernel': f'; through the record\'s eye the model\'s tie is {_ey[1]}, between (x-spread-eye)'}
for b_, add in ANNOT.items():
    i = row_i(b_); rows[i] = (rows[i][0], rows[i][1], rows[i][2] + add)
i = row_i('x-spread-entries'); assert rows[i][2].count(C5_OLD) == 1
rows[i] = (rows[i][0], rows[i][1], rows[i][2].replace(C5_OLD, C5_NEW))
_ann = ['x-spread-kernel', 'x-spread-decorrelate', 'x-spread-carrier', 'x-spread-entries']
# Dec 21 2026: x-spread-warn10 (RULE 7b0d241; read cold c5a2f07) and its independent recheck (679b2fb) - the gust ranking of the 240 starts against the
# Red Flag Warning at the warning's own share of ground-days. The page was silent on it; nothing it said was made false. Read as committed at HEAD.
W10 = HEADF('x-spread-warn10/WARN10.txt'); W10R = HEADF('x-spread-warn10/RECHECK-2026-12-21.md')
assert re.search(r'^W-WARN10: THE WARNING HOLDS MORE$', W10, re.M) and re.search(r'^W-WARN10-SPAN: NEITHER$', W10, re.M)
_wq = re.search(r"q_R = ([\d.]+) of D\*'s area-time .*? c_R = [\d.]+ \((\d+) of (\d+)\)", W10)
_ww = re.search(r'D_W = c\(FG@q_R\) - c_R = [\d.]+ - [\d.]+ = ([-+][\d.]+) \(([\d.]+) vs (\d+) of (\d+)\); interval \[([-+][\d.]+), ([-+][\d.]+)\]', W10)
_ws = re.search(r'D_WS = c\(FS@q_R\) - c_R = [\d.]+ - [\d.]+ = ([-+][\d.]+) \(([\d.]+) vs (\d+) of (\d+)\); interval \[([-+][\d.]+), ([-+][\d.]+)\]', W10)
_wf = re.search(r'c\(F@q_R\) [\d.]+ \(([\d.]+)\)', W10); assert _wq and _ww and _ws and _wf
w10_q, w10_kr, w10_n = float(_wq[1]), int(_wq[2]), int(_wq[3])
w10_kg, w10_ks, w10_kf = round(float(_ww[2])), round(float(_ws[2])), round(float(_wf[1]))
dW = [float(_ww[1]), float(_ww[5]), float(_ww[6])]; dWS = [float(_ws[1]), float(_ws[5]), float(_ws[6])]
assert w10_n == n10 == int(_ww[4]) == int(_ws[4]) and int(_ww[3]) == int(_ws[3]) == w10_kr and w10_kf < w10_kg < w10_ks < w10_kr
assert dW[2] < 0 < dWS[2] and abs(dW[0] - (w10_kg - w10_kr) / w10_n) < 5e-4 and abs(dWS[0] - (w10_ks - w10_kr) / w10_n) < 5e-4
assert f'{w10_q*100:.1f}' == f'{rf_q*100:.1f}'                    # the same share the page already prints for the warning
# the recheck's reading: starts that share a day are not independent; resampling whole days, D_W's interval reaches 0
_wd = re.search(r'(\d+) of them share a start date\s+with another', W10R); _wc = re.search(r"D_W's interval runs to 0 or past it:\s+\[([-+][\d.]+), ([-+][\d.]+)\] by date", W10R)
_wm = re.search(r"moved it from (\d+) to (\d+) against the warning's (\d+)", W10R); assert _wd and _wc and _wm
w10_shared = int(_wd[1]); assert float(_wc[1]) < 0 and float(_wc[2]) == 0 and (int(_wm[1]), int(_wm[2]), int(_wm[3])) == (w10_kf, w10_kg, w10_kr)
CORR_D20 = '<div class="draft"><b>Correction, Dec. 20, 2026.</b> The passage on gusts at every start first said that what helps is "that year\'s wind on that day, not windy places." The gust enters the ranking as a percentile within each place\'s own record, so which places are windy never entered it. The sentence now reads "not the windy time of year at that place," and the passage was rewritten the same evening to give the claim with its limits.</div>'  # dated note for d414cab
CORR_F21 = ('<div class="draft"><b>Correction, Dec. 21, 2026.</b> The passage on gusts at every start listed what that result does not show and left out the official warning. '
            'A test run Dec. 21 set the gust ranking against the National Weather Service\'s Red Flag Warnings on the same ' + str(w10_n) + ' starts, at the same share of ground-days: '
            'the warnings held ' + str(w10_kr) + ', the ranking ' + str(w10_kg) + ' with that day\'s gust and ' + str(w10_ks) + ' with the gust over two days. '
            'The ranking does not beat the warning; how much more the warning holds is uncertain, because many of the starts share a day. '
            'The passage on the warning said the live warning, "which carries the forecast wind," does more than the fixed ranking. That could be read as the whole reason; '
            'given the wind as measured afterward, the ranking was still not ahead. Both passages now say so.</div>')
CORR_M21 = ('<div class="draft"><b>Correction, Dec. 21, 2026.</b> This page said 88% of right whale strike carcasses fell in the lethal field\'s top 5% (n 8). '
            'Three of the eight were humpback whales, not right whales. On the five right whale strikes it is 4 of 5 (80%), '      # as published on Dec. 21: fixed text, never read from the page
            'and against chance drawn where whales are reported (49%) that is not a clear difference (p 0.17). '
            'The <a href="right-whale/">right whale page</a> carries the correction line by line. The 4 of 5 and the p 0.17 are replaced by the note of ' + RW_DAY + ' on the right whale fair test.</div>')
CORR_RW22 = ('<div class="draft"><b>Correction, ' + RW_DAY + '.</b> This page said 4 of 5 right whale strikes (80%) fell in the lethal field\'s top 5%. It is ' + f'{rw_sk} of {rw_sn} ({rw_strike_pct}%). '
             'The field took each ship\'s length from NOAA\'s position files as filed, and those files changed how they fill in length on March 29, 2021 and again in January 2024. Each ship now counts at one length in every year. '
             'The test also uses every day of January to April 2023, not every third, and two of the strikes are placed at NOAA\'s own coordinates, not by hand from place names in its injury reports. '
             f'Against chance drawn where whales are reported ({rw_sch}%) it is still not a clear difference (p {rw_sp}; it was 0.17). At the positions used before it is {rw_bk} of {rw_bn}, not a clear difference either (p {rw_bp}), '
             'one of them a miss if either of two ships, or either of two days, is left out. NOAA\'s coordinates were chosen after both counts were known: they are NOAA\'s own, and one rule then holds for every strike on its map. '
             'One of the two marks where the whale stranded the next day, not where it was hit. The <a href="right-whale/">right whale page</a> carries the correction line by line.</div>')
CORR_FC = ('<div class="draft"><b>Correction, Dec. 14, 2026.</b> The overrun figures in the test list (Tubbs ' + f'{fg_fg:.2f}' + '× and ' + f'{fg_ts:.2f}' + '× its record, and the shares that carry it) '
           'count the model\'s burn on its full grid at ' + str(lk_h) + ' hours against the fire\'s final perimeter. Counted only through the satellite looks the record itself has - to '
           + f'{lk_t:g}' + ' hours on Tubbs, ' + f'{lk_m:.1f}' + ' on Marshall - the model burns ' + f'{eo_t:.1f}' + ' times the record\'s ground on Tubbs and ' + f'{eo_m:.2f}' + ' times on Marshall; '
           'most of the ' + str(lk_h) + '-hour excess comes after the last look. Tubbs\' ' + f'{eo_t:.1f}' + ' is not firm: with the ' + n_fixed + ' fixed ember distances drawn at random, '
           'the median of ' + str(tr_n) + ' draws puts it at about half the record\'s, and ' + tr_over3 + ' draws put it above 3. ' + WORD[len(new3)].capitalize() + ' runs that show this ('
           + ', '.join(new3) + ') were missing from the list and are now in it. MODEL.</div>'
           '<div class="draft"><b>Correction, Dec. 14, 2026.</b> The test list said it held ' + str(n_old) + ' tests, one line each, and after the first correction today, ' + str(n_mid) + '. '
           'It was a version behind: ' + WORD[len(after)] + ' later runs (' + ', '.join(after) + ') were missing, and are now in it'
           + ('; the row for ' + ', '.join(mid_changed) + ' now carries the rest of its reading' if mid_changed else '') + '. The list now holds ' + str(len(rows14)) + '.</div>'
           '<div class="draft"><b>Correction, Dec. 14, 2026.</b> ' + WORD[len(_ann)].capitalize() + ' rows of the test list (' + ', '.join(_ann) + ') now carry what later runs found about them.</div>')
CORR_M = ('<div class="draft"><b>Correction, Dec. 14, 2026.</b> This page said the wildfire ledger lists ' + str(n_old) + ' tests, and after the first correction today, ' + str(n_mid) + '. '
          'It was a version behind: ' + WORD[len(new_all)] + ' runs were missing from the ' + str(n_old) + ' and are now in it - '
          + WORD[len(new3)] + ' that count the model\'s overrun through the satellite record\'s own looks (' + ', '.join(new3) + '), and ' + WORD[len(new_later)] + ' later runs ('
          + ', '.join(new_later) + '), ' + WORD[len(after)] + ' of them not in the ' + str(n_mid) + '. The ledger now lists ' + str(len(rows14)) + '.</div>'
          '<div class="draft"><b>Correction, Dec. 14, 2026.</b> This page said about ' + str(round(exo_met / exo_all * 4)) + ' in 4 of the expectations written before the runs came true. '
          'That count read only the runs whose score is written in one form on the state page - ' + str(exo_met) + ' of ' + str(exo_all) + ', about ' + str(round(exo_met / exo_all * 3))
          + ' in 3. Read in every form the state page scores expectations by number, ' + str(ex14_met) + ' of ' + str(ex14_all) + ' came true: about ' + str(round(ex14_met / ex14_all * 10))
          + ' in 10. The page now says so.</div>')

# ---------- tests carried in plain words, every figure read from the test's committed result file ----------
# Dec 21 2026: written for tests the ledger did not hold yet, and stopped the build once it did. Dec 22 2026: a plain row now stands in the ledger's
# own place once the test is filed, and only if the two agree - every registered word and every number in the ledger's verdict must be in the plain
# row, or the build stops and names what is missing. Not filed yet: the row goes at the end and the list's heading says so.
PLAIN, PENDING = [], []
def _nums(s): return [float(x.replace(',', '').replace('\u2212', '-')) for x in re.findall(r'(?<![A-Za-z\d.,])[-+\u2212]?\d[\d,]*(?:\.\d+)?', re.sub(r'\bx(?=\d)', '', s))]
def disagree(verdict, plain):
    """What the ledger's verdict says that the plain row does not: registered words, and numbers (as printed, or a share given in points)."""
    v = re.sub(r'\bW-[A-Z0-9-]+', ' ', verdict); have = _nums(plain)
    words = [w for w in re.findall(r"[A-Z][A-Z']+(?: [A-Z][A-Z']+)*", re.sub(r'\([^)]*\)', ' ', v)) if len(w) > 3]
    lost = [w for w in words if w not in plain]; assert words, verdict
    for x in _nums(v):
        ok = (x, float(f'{100*x:.1f}'))
        if not any(abs(h - o) < 1e-9 for h in have for o in ok): lost.append(x)
    return lost
def plain_row(block, tested, verdict):
    ix = [i for i, r in enumerate(rows) if r[0] == block]; assert len(ix) < 2 and block not in PLAIN + PENDING, block
    if not ix: PENDING.append(block); rows.append((block, tested, verdict)); return
    lost = disagree(rows[ix[0]][2], tested + ' ' + verdict); assert not lost, f'{block}: the ledger says {lost} and the plain row does not'
    PLAIN.append(block); rows[ix[0]] = (block, tested, verdict)
_I = r'\[([-+][\d.]+), ([-+][\d.]+)\]'
def pt(x, lo, hi): return f'{100*float(x):+.1f} points [{100*float(lo):+.1f}, {100*float(hi):+.1f}]'
RANK_ = "the daily ranking of ground (the federal map times the day's dryness times its strongest gust)"
_wi = re.search(r'D_I = .*? = ([-+][\d.]+) \(([\d.]+) vs ([\d.]+) of \d+\); interval ' + _I, W10); assert _wi and '1 of 3 expected met' in W10R
plain_row('x-spread-warn10',
        f"does {RANK_} hold more fire starts than the National Weather Service's Red Flag Warnings, at the warnings' own share of ground-days ({w10_q*100:.1f}%)? "
        f"On the {w10_n} western starts of 2017-24 whose fires destroyed ten or more structures. Mark set beforehand: 5 points ahead, with the whole 95% interval above zero "
        "(registered 7b0d241; runner f19dc0c; cold run c5a2f07; rechecked by separate code 679b2fb)",
        f"MISS. THE WARNING HOLDS MORE: the warnings held {w10_kr} of the {w10_n}, the ranking {w10_kg} ({pt(*dW)}). With the gust over two days the ranking held {w10_ks}: NEITHER ({pt(*dWS)}). "
        f"Taking only warned ground-days, in the ranking's order, held {float(_wi[2]):.0f} against {float(_wi[3]):.0f} for the ranking alone, each on 1% of all ground-days: NO DIFFERENCE ({pt(_wi[1], _wi[4], _wi[5])}). "
        f"Limits: how much more the warning holds is uncertain - {w10_shared} of the {w10_n} share a start date with another, and with whole days resampled the first interval reaches zero "
        f"[{100*float(_wc[1]):+.1f}, {abs(100*float(_wc[2])):.1f}]. The ranking had the wind as measured afterward; the warning is a forecast. Expectations 1 of 3")
IN10 = HEADF('x-spread-inside10/INSIDE10.txt'); IN10R = HEADF('x-spread-inside10/READING.md')
assert re.search(r'^W-MAP-IN: NO GAIN WORTH HAVING$', IN10, re.M) and re.search(r'^W-CHANCE-IN: THE RANKING FINDS THEM$', IN10, re.M)
_ie = re.search(r'E = mean\(v_FG - v_g\) = ([\d.]+) - ([\d.]+) = ([-+][\d.]+) ' + _I + r' \((\d+) starts', IN10)
_ia = re.search(r'A = mean v_FG on the 1-9 band = ([\d.]+) \[([\d.]+), ([\d.]+)\] \((\d+) starts', IN10)
_im = re.search(r"the same (\d+) the map alone has mean percentile ([\d.]+) \[", IN10R); assert _ie and _ia and _im and _im[1] == _ia[4]
assert float(_ie[3]) < 0.03 and float(_ie[4]) < 0 and float(_ie[5]) < 0.06 and float(_im[2]) > float(_ia[1]) and '2 of 2 met' in IN10R
plain_row('x-spread-inside10',
        f"where a Red Flag Warning is already out, does the same ranking place the starts of structure-destroying fires higher than the federal map alone? {_ie[6]} western starts of 2017-24, "
        "on a scale from 0 to 1 where 0.5 is chance. Marks set beforehand: a gain of 0.03 with the whole 95% interval above zero; short of that, an interval that tops out below 0.06 means no gain worth having "
        "(registered 6372b7d; runner 6126da1; cold run 31415ad)",
        f"MISS. NO GAIN WORTH HAVING: the ranking placed them at {_ie[1]} on average, the map alone at {_ie[2]}, a gain of {_ie[3]} [{_ie[4]}, {_ie[5]}]. "
        f"THE RANKING FINDS THEM: on the {_ia[4]} whose fires destroyed one to nine structures it beat chance, at {_ia[1]} [{_ia[2]}, {_ia[3]}] - but the map alone put the same {_ia[4]} at {_im[2]}, so the ranking gets no credit for it. "
        "Limits: the test rules out a gain of 0.06, not one of 0.03. The ranking had the weather as measured afterward. Small fires that burned one structure are mostly missing from the records. Expectations 2 of 2")
# Dec 22 2026: the six filed that day beside warn10 and inside10
def RX(txt, rx): m = re.search(rx, txt); assert m, rx; return m
_IV = r'\[([-+]?[\d.]+), ([-+]?[\d.]+)\]'
S0 = HEADF('x-spread-site10/SITE10.txt')
_sa = RX(S0, r'W-SITE: PAST STARTS WATCH MORE\n  D_S = .*? = ([-+][\d.]+) \((\d+) vs (\d+) of (\d+)\); interval ' + _IV)
_sb = RX(S0, r'W-BASE: PAST STARTS HOLD MORE\n  D_B = .*? = ([-+][\d.]+) \(([\d.]+) vs ([\d.]+) of (\d+)\); interval ' + _IV)
si_p, si_m, si_n, sb_p, sb_m = int(_sa[2]), int(_sa[3]), int(_sa[4]), round(float(_sb[2])), round(float(_sb[3])); dSI = [_sa[1], _sa[5], _sa[6]]
assert si_n == int(_sb[4]) == n10 - 62 and round(float(_sb[5]) * si_n) == 1      # W-BASE clears zero by one start
plain_row('x-spread-site10',
        f"spread 350 sensor sites of 20 km over the eleven western states: do more fire starts fall within reach when the sites are drawn from where fires started in 2001-16 than when they are drawn "
        "from the 2016 federal map? And does the daily ranking hold more starts with that count of past starts in the map's place? "
        f"On the {si_n} western starts of 2017-24 whose fires destroyed ten or more structures, the 62 town fires left out. Mark set beforehand: 5 points apart, with the whole 95% interval on one side of zero "
        "(registered 8ae1af6; runner 7fcafe9; cold run 0d4d2c7)",
        f"PAST STARTS WATCH MORE: {si_p} of the {si_n} were within 20 km of a past-start site, {si_m} of a map site ({pt(*dSI)}). "
        f"PAST STARTS HOLD MORE: in the best 1% of ground-days the ranking built on past starts held {sb_p}, the one built on the map {sb_m} ({pt(_sb[1], _sb[5], _sb[6])}), clear of zero by one start. "
        "Limits: within 20 km is distance, not detection. Fires start where people are, and so do buildings; this does not say the map is wrong about where land burns. "
        "On large fires outside California that match no loss report, the map's sites were near more of them (x-spread-nohomes). "
        "The ranking had the weather as measured afterward and has not been fixed in advance and scored on new fires, so its lead is a lead to follow, not a finding to use. Expectations 1 of 2")
PS = HEADF('x-spread-perstate/PERSTATE.txt')
_pa = RX(PS, r'THE WORD: NO DIFFERENCE WORTH HAVING\n  D = .*? = ([-+][\d.]+) \((\d+) vs (\d+) of (\d+)\); registered interval ' + _IV)
_pb = RX(PS, r'by land area instead gave D = ([-+][\d.]+), ' + _IV + r' \((\d+) vs (\d+)'); _pr = RX(PS, r'Random within state: median ([\d.]+), 97\.5th ([\d.]+); past starts above it: True; the map above it: True')
ps_p, ps_m, ps_n = int(_pa[2]), int(_pa[3]), int(_pa[4]); dPS, dPL = [_pa[1], _pa[5], _pa[6]], [_pb[1], _pb[2], _pb[3]]
assert all(abs(float(x)) < 0.10 for x in dPS + dPL)                                # "to within ten points"
plain_row('x-spread-perstate',
        f"the same comparison with the same number of sites in each of the eleven states: 350 drawn from past starts against 350 drawn from the map, on the {ps_n} western starts of 2017-24 whose fires destroyed one to nine structures. "
        "Mark set beforehand: 5 points apart with the whole 95% interval on one side of zero; an interval wholly within 10 points of zero means no difference worth having "
        "(registered 26a8964; runner 9738fa8; cold run 0713aa3; rechecked by separate code f55fbe9)",
        f"MISS. NO DIFFERENCE WORTH HAVING: past starts reached {ps_p} of the {ps_n}, the map {ps_m} ({pt(*dPS)}). With the same number of sites in each state the two covered about the same share of these fires, to within ten points. "
        f"Splitting the sites by land area instead gave {pt(*dPL)}, so this holds for one way of sharing out the sites, not in general. Both beat random siting inside the states (97.5th percentile {100*float(_pr[2]):.0f}%). "
        "Limits: a difference of a few points either way is not ruled out. These fires destroyed less than those in x-spread-site10, so this does not show that the choice of states made that test's lead. Expectations 0 of 1")
_wd = RX(WRT, r'W-WRC: WRC HOLDS MORE - .*?([-+][\d.]+) ' + _IV + r'.*?c\(R24\) = ([\d.]+) ' + _IV + r' \(([\d.]+) of (\d+)\)'); _wt = RX(WRT, r'c\(T\) = [\d.]+ \[[\d.]+, [\d.]+\] \(([\d.]+) of')
_wh = RX(WRT, r'W-PIN: THE COUNT HOLDS - ([\d.]+) of the (\d+) on the May 2024 table against ([\d.]+) on the April 2026 one')
_wb = RX(HEADF('x-spread-wrc2024/RULE.md'), r'(\d+) of its (\d+) burned towns reached 10 losses in 2021-2022'); assert int(_wb[2]) == wr_n
plain_row('x-spread-wrc2024',
        f"does the Wildfire Risk to Communities ranking still hold more of California's burned towns than the 2020 town list when it is read off the table posted in May 2024, and is the published {tl_r} of {tl_n} the same count there? "
        "Marks set beforehand: 10 points apart with the whole 95% interval on one side of zero; the two counts within one town of each other (registered 9d59973; runner 26d7947; cold run 0c90c8f)",
        f"WRC HOLDS MORE: its top tenth held {float(_wd[7]):.1f} of {wr_n} burned towns ({100*float(_wd[4]):.1f}% [{100*float(_wd[5]):.1f}, {100*float(_wd[6]):.1f}]), the town list's {float(_wt[1]):.0f} (the list less WRC, {pt(_wd[1], _wd[2], _wd[3])}). "
        f"THE COUNT HOLDS: {float(_wh[1]):.1f} of the {_wh[2]} on the May 2024 table, {float(_wh[3]):.0f} on the April 2026 one. The fraction is one town tied at the edge. "
        f"Limits: the May 2024 table is earlier, not fixed before the fires - {_wb[1]} of its {_wb[2]} towns had already burned by the end of 2022. The test shows that the published count did not come from the later table; it adds no fires. Expectations 3 of 3")
NX9 = HEADF('x-spread-start10-nx/START10NX.txt'); NXR = HEADF('x-spread-start10-nx/RULE.md')
_na = RX(NX9, r'W-NX96: NO DIFFERENCE\n  D = .*? = ([-+][\d.]+) \(([\d.]+) vs ([\d.]+) of (\d+)\); interval ' + _IV); _nu = RX(NX9, r"Unfrozen .*?: ([\d.]+) against F's ([\d.]+) of (\d+)\. Frozen: ([\d.]+) against ([\d.]+)")
_np = RX(NXR, r'\*\*Low power at \+0\.10\.\*\* \d+ starts: ([\d.]+) at the queue')
nx9_g, nx9_f, nx9_n = round(float(_na[2])), round(float(_na[3])), int(_na[4]); dNX = [_na[1], _na[5], _na[6]]; assert nx9_n == n24 and float(_na[5]) < 0 < float(_na[6])
nxu_g, nxu_f = round(float(_nu[1])), round(float(_nu[2])); assert (round(float(_nu[4])), round(float(_nu[5]))) == (nx9_g, nx9_f)
plain_row('x-spread-start10-nx',
        "with every percentile fixed from 2017-20 alone, does the ranking that uses the strongest gust of the day after the start hold more starts in its best 1% of ground-days than the same ranking with no gust? "
        f"On the {nx9_n} western starts of 2021-24 whose fires destroyed ten or more structures. Mark set beforehand: 5 points ahead, with the whole 95% interval above zero (registered 9c0d32f; runner 81b43e7; cold run 8633fb5)",
        f"MISS. NO DIFFERENCE: {nx9_g} of the {nx9_n} with the next day's gust, {nx9_f} without ({pt(*dNX)}). Limits: too few starts. The power to see a true lead of 10 points was {_np[1]}, so this does not rule one out, and it does not show one. "
        f"Before the percentiles were fixed the same starts had read {nxu_g} against {nxu_f}. The gust is the weather model's analysis of the day as measured afterward. Expectations 0 of 1")
OW = HEADF('x-spread-outwarn/OUTWARN.txt')
_oa = RX(OW, r'W-OUT: INCONCLUSIVE\n  c\(F1\) - c\(P1\) = .*? = ([-+][\d.]+); interval ' + _IV); _ob = RX(OW, r'W-OUT-BASE: PAST STARTS HOLD MORE\n  c\(D1\) - c\(F1\) = .*? = ([-+][\d.]+); interval ' + _IV)
_oc = RX(OW, r'starts held: F1 .*? ([\d.]+), P1 .*? ([\d.]+), D1 .*? ([\d.]+) of (\d+);'); _oy = RX(OW, r'half of the \d+ is ([\d.]+)\. At or above it: F1 yes, P1 no, D1 yes'); _o1 = RX(OW, r"'one': (\d+)")
_oca = RX(OW, r'California \(n (\d+)\): .*?D1 - F1 ([-+][\d.]+) ' + _IV); _ote = RX(OW, r'the other ten \(n (\d+)\): .*?D1 - F1 ([-+][\d.]+) ' + _IV); _oq = RX(OW, r'given ([\d.]+) of all area-time')
ow_f, ow_p, ow_d, ow_n = [round(float(_oc[k])) for k in (1, 2, 3)] + [int(_oc[4])]; dOA, dOB = [_oa[k] for k in (1, 2, 3)], [_ob[k] for k in (1, 2, 3)]
assert float(dOA[1]) < 0 and float(dOA[2]) > 0.10 and float(dOB[1]) > 0 and f'{100*float(_oq[1]):.1f}' == f'{w10_q*100:.1f}' and int(_oca[1]) + int(_ote[1]) == ow_n
plain_row('x-spread-outwarn',
        "on ground and days with no Red Flag Warning, does the 2016 federal map times the dryness of the day before hold more fire starts than that dryness alone? And does a count of where fires started in 2001-16, in the map's place, hold more than the map? "
        f"On the {ow_n} unwarned western starts of 2017-24 whose fires destroyed one to nine structures, each ranking given the warnings' own share of ground-days ({100*float(_oq[1]):.1f}%). Mark set beforehand: 5 points apart, with the whole 95% interval on one side of zero; "
        "an interval wholly within 10 points of zero means no difference worth having, and anything else is inconclusive (registered 88890b0; runner 611845e; cold run a409ec7)",
        f"INCONCLUSIVE on the map: {ow_f} of the {ow_n} with it, {ow_p} on dryness alone ({pt(*dOA)}). This test could not tell them apart. PAST STARTS HOLD MORE: {ow_d} with past starts in the map's place, against {ow_f} ({pt(*dOB)}). "
        f"Half of what the warnings themselves hold would be {_oy[1]} starts: the map form and the past-starts form reach it, dryness alone does not. "
        f"Limits: a look back - the ranks include the test years, and which ground goes unwarned is known only when the day is over. {_o1[1]} of the {ow_n} fires destroyed one structure, and outbuildings count. Past starts can win by finding people. "
        f"A side reading, not a test: the lead of past starts over the map was {pt(_oca[2], _oca[3], _oca[4])} in California and {pt(_ote[2], _ote[3], _ote[4])} in the other ten states. Expectations 1 of 3")
CM = HEADF('x-spread-commensurate/COMMENSURATE.txt')
_ca1 = RX(CM, r'W-RESPONSE: ABOUT THE SAME\n  personnel, warned over not, like fires: x([\d.]+) ' + _IV + r' \(n ([\d,]+), warned (\d+)\)'); _ca2 = RX(CM, r'size not held \(every acre term out\): x([\d.]+) ' + _IV); _cb = RX(CM, r'personnel left blank: warned ([\d.]+), not ([\d.]+);')
assert 1 / 1.2 < float(_ca1[2]) < 1 < float(_ca1[3]) < 1.2
plain_row('x-spread-commensurate',
        "does a new western wildfire found under a Red Flag Warning already sent show more people at its first federal incident report (ICS-209) than a like fire - same state, month, year and size, reported as many hours in - found on another day? "
        f"{_ca1[4]} fires of 2006-20, {_ca1[5]} of them warned. Marks set beforehand: 1.10 times as many with the whole 95% interval above 1 means more, and the reverse means fewer; an interval wholly inside 20% either way means about the same (registered bdf7466; runner ba5449b; cold run dda0431)",
        f"ABOUT THE SAME, to within 20%: {_ca1[1]} times as many people at the first report [{_ca1[2]}, {_ca1[3]}]. With size not held, {_ca2[1]} times [{_ca2[2]}, {_ca2[3]}]. This does not say the response is, or is not, commensurate with the risk. "
        f"Limits: it is what a fire had on paper within a day of being found, not what was planned, sent and turned back, or held ready. The count of people was left blank on {100*float(_cb[1]):.1f}% of warned fires and {100*float(_cb[2]):.1f}% of the others. Expectations 0 of 1")
# Dec 22 2026, evening: x-spread-nohomes (RULE 2d81f67; read cold 51723cb). D is past starts less the other; mg() is its size, for a sentence that names who led.
NH = HEADF('x-spread-nohomes/NOHOMES.txt'); assert re.findall(r'^  (N\d) PASS', NH, re.M) == ['N1', 'N2', 'N3', 'N4', 'N5', 'N6']
_D = r'[\d.]+ - [\d.]+ = ([-+][\d.]+) ' + _IV + r' \((\d+) v (\d+) of (\d+)\)'
_na = RX(NH, r'W-MAP, the main word: THE MAP COVERS MORE\n  past starts - the map: ' + _D); _np = RX(NH, r'W-PEOPLE: PAST STARTS BEAT PEOPLE\n  past starts - people: ' + _D)
_ne = RX(NH, r'W-EMPTY: THE MAP COVERS MORE\n  past starts - the map: ' + _D)
_nl = RX(NH, r'\n  sites split by land area: past starts against the map: ' + _D); _nf = RX(NH, r'states left free: past starts against the map: ' + _D)
nh_p, nh_m, nh_n = int(_na[4]), int(_na[5]), int(_na[6]); nh_h = int(_np[5]); nh_ep, nh_em, nh_en = int(_ne[4]), int(_ne[5]), int(_ne[6])
dNH, dNP, dNE = [[m[k] for k in (1, 2, 3)] for m in (_na, _np, _ne)]
assert int(_np[4]) == nh_p and int(_np[6]) == int(_nl[6]) == int(_nf[6]) == nh_n
assert all(float(m[1]) <= -0.05 and float(m[3]) < 0 for m in (_na, _ne, _nl, _nf)) and float(_np[1]) >= 0.05 and float(_np[2]) > 0      # land area and states left free read the same way
assert RX(NH, r'the ([\d,]+) starts of 2017-2024 that grew past 1,000 acres and match no loss report')[1] == f'{nh_n:,}' and 'expectations 1 of 3' in LEDGER['x-spread-nohomes'][1]
def mg(x): return f'{100*abs(float(x)):.1f}'
plain_row('x-spread-nohomes',
        "outside California, with each state's number of sensor sites fixed beforehand and the same for every way of choosing them: are sites drawn from where fires started in 2001-16 near more of the later large fires than sites drawn from the 2016 federal map, and than sites drawn only from where people live? "
        f"On the {nh_n:,} starts of 2017-24 that grew past 1,000 acres and match no report of a destroyed structure, within 20 km. Marks set beforehand: 5 points apart, with the whole 95% interval on one side of zero "
        "(registered 2d81f67; runner 26767e3; cold run 51723cb)",
        f"THE MAP COVERS MORE: its sites were near {nh_m} of the {nh_n:,}, past starts' near {nh_p} (past starts less the map, {pt(*dNH)}). PAST STARTS BEAT PEOPLE: {nh_p} against {nh_h} ({pt(*dNP)}). "
        f"More than 20 km from any named place, THE MAP COVERS MORE: {nh_em} of {nh_en} against {nh_ep} ({pt(*dNE)}). "
        f"With the sites split by land area, {pt(_nl[1], _nl[2], _nl[3])}; with no limit by state, {pt(_nf[1], _nf[2], _nf[3])}. "
        "Limits: all of these fires grew large, so this is not a test of where fires start in general. A fire with no loss report may still have burned a building. Roads and campgrounds were not in it. "
        "It was built to tell ten points, not five. Expectations 1 of 3")
# ---- the page and the ledger agree: every filed test is on the list once, as filed, or in plain words that passed disagree(), or with a note named above ----
def settle():
    assert sorted(r[0] for r in rows) == sorted(list(LEDGER) + PENDING), 'the list and the ledger hold different tests'
    for b, w, v in rows:
        if b in PLAIN + PENDING: continue
        want = LEDGER[b][1] + ANNOT.get(b, ''); want = want.replace(C5_OLD, C5_NEW) if b == 'x-spread-entries' else want
        assert (w, v) == (LEDGER[b][0], want), f'{b}: the row is not the ledger\'s'
settle()
def pts(x, lo, hi):          # a passage's form: "+16.9 points, 95% interval +7.9 to +25.8"
    f = lambda v: f'{100*float(v):+.1f}'.replace('-', '\u2212')
    return f'{f(x)} points, 95% interval {f(lo)} to {f(hi)}'
LIST_NOTE = (f'{WORD.get(len(PLAIN), len(PLAIN))} of them in plain words, from their own result files' if PLAIN else '') + ('; the last ' + str(len(PENDING)) + ' not yet in the ledger' if PENDING else '')

css = open(f'{OTR}/site/style.css').read()
EXTRA = """
.draft{background:var(--record-soft);border-left:4px solid var(--record);padding:10px 14px;font:14px/1.45 'Public Sans',system-ui,sans-serif;margin:16px 0}
.ladder{counter-reset:r;list-style:none;padding:0;margin:18px 0}
.ladder li{counter-increment:r;border-top:1px solid var(--rule);padding:12px 0 12px 44px;position:relative}
.ladder li:before{content:counter(r);position:absolute;left:0;top:10px;width:30px;height:30px;border-radius:50%;background:var(--harbor-soft);color:var(--harbor);font:600 15px/30px 'Public Sans',sans-serif;text-align:center}
.ladder b{font-family:'Public Sans',system-ui,sans-serif}
table.grid td,table.grid th{vertical-align:top;font-size:14px;line-height:1.45}
table.grid td.na{color:var(--muted);font-style:italic}
.st{display:inline-block;font:600 11px/1 'Public Sans',sans-serif;padding:3px 5px;border-radius:3px;margin-right:4px;vertical-align:1px}
.st.met{background:var(--harbor-soft);color:var(--harbor)}
.st.miss{background:var(--record-soft);color:var(--record)}
figure{margin:28px 0}
figcaption{font:13px/1.45 'Public Sans',system-ui,sans-serif;color:var(--muted);margin-top:6px}
figure h3{font:600 17px/1.3 'Public Sans',system-ui,sans-serif;margin:0 0 4px}
figure .sub{font:14px/1.45 'Public Sans',system-ui,sans-serif;color:var(--muted);margin:0 0 8px}
svg text{font-family:'Public Sans',system-ui,sans-serif;fill:var(--ink)}
svg text.mut{fill:var(--muted)}
.key{font:13px/1 'Public Sans',sans-serif;display:flex;flex-wrap:wrap;gap:16px;margin:4px 0 8px;color:var(--ink)}
.key i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;vertical-align:-1px}
#tip{position:fixed;pointer-events:none;background:var(--ink);color:#fff;font:13px/1.35 'Public Sans',sans-serif;padding:6px 8px;border-radius:4px;max-width:260px;display:none;z-index:9}
[data-tip]{cursor:pointer}
details.ledger td{font-size:13px}
"""
TIPJS = """<div id="tip"></div><script>(function(){var t=document.getElementById('tip');
function show(e){var el=e.target.closest&&e.target.closest('[data-tip]');if(!el){t.style.display='none';return}
t.textContent=el.getAttribute('data-tip');t.style.display='block';var x=(e.clientX||0)+12,y=(e.clientY||0)+12;
if(x+270>innerWidth)x=innerWidth-275;t.style.left=x+'px';t.style.top=y+'px'}
document.addEventListener('pointermove',show);document.addEventListener('click',show);})();</script>"""

BLUE, ORANGE = '#257de0', '#f47230'   # validate_palette.js light, surface #f7f5f0: pass; orange < 3:1 -> direct labels + tables

def page(title, body):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} — draft</title><style>{css}{EXTRA}</style></head><body>
<header class="mast"><div class="wrap"><a href="{SITE}/">Providence, on the record</a></div></header>
<main class="wrap">
<div class="draft"><b>Private draft, Dec 11 2026.</b> Not on the public site. Every number is read by a build script from a committed file and named where it is used; models are labeled MODEL.</div>
{body}
</main>{TIPJS}</body></html>"""

def pct(x, d=0):
    return f'{x*100:.{d}f}%'
def st(k, txt):
    return f'<span class="st {k}">{txt}</span>'

def fig_bands():
    rows = [('Lower 48, held out by year', [('own', l48_ref)], w_ref),
            ('Canada', [('carried', can_car), ('own', can_own)], w_ca),
            ('Australia (NSW, Victoria)', [('carried', au_car), ('own', au_own)], w_au),
            ('Mediterranean (PT, ES, GR, TR)', [('carried', med_car), ('own', med_own)], w_med)]
    W, L, Rm, rowh, top = 720, 230, 60, 50, 30
    x0, x1 = 0.70, 0.95
    X = lambda v: L + (v - x0) / (x1 - x0) * (W - L - Rm)
    Hh = top + rowh * len(rows) + 26
    s = [f'<svg viewBox="0 0 {W} {Hh}" width="100%" role="img" aria-label="Forecast band coverage by region">']
    s.append(f'<rect x="{X(0.75):.1f}" y="{top-6}" width="{X(0.85)-X(0.75):.1f}" height="{rowh*len(rows)}" fill="#e1ebf1" opacity=".6"/>')
    s.append(f'<line x1="{X(0.80):.1f}" x2="{X(0.80):.1f}" y1="{top-6}" y2="{top+rowh*len(rows)-6}" stroke="#16181b" stroke-dasharray="3 3"/>')
    s.append(f'<text x="{X(0.80):.1f}" y="{top-12}" font-size="12" text-anchor="middle" class="mut">stated 80%</text>')
    for t in (0.70, 0.75, 0.80, 0.85, 0.90, 0.95):
        s.append(f'<text x="{X(t):.1f}" y="{Hh-6}" font-size="12" text-anchor="middle" class="mut">{int(round(t*100))}%</text>')
    for i, (name, pts, w) in enumerate(rows):
        y = top + i * rowh + 16
        if i: s.append(f'<line x1="0" x2="{W}" y1="{y-16}" y2="{y-16}" stroke="#d9d4ca"/>')
        s.append(f'<text x="0" y="{y+2}" font-size="14">{e(name)}</text>')
        s.append(f'<text x="0" y="{y+19}" font-size="12" class="mut">own band ×{w:.0f}, high to low</text>')
        for j, (kind, v) in enumerate(pts):
            c = BLUE if kind == 'own' else ORANGE
            yy = y + 6 if len(pts) == 1 else y - 2 + j * 16
            tip = f'{name}, {"its own band" if kind=="own" else "the lower 48 band carried unchanged"}: {pct(v[0],1)} of fires inside (95% interval {pct(v[1],1)}–{pct(v[2],1)}; {int(v[3])} fires)'
            s.append(f'<g data-tip="{e(tip)}"><line x1="{X(v[1]):.1f}" x2="{X(v[2]):.1f}" y1="{yy}" y2="{yy}" stroke="{c}" stroke-width="2"/>'
                     f'<circle cx="{X(v[0]):.1f}" cy="{yy}" r="5" fill="{c}" stroke="#f7f5f0" stroke-width="2"/>'
                     f'<rect x="{X(v[1])-6:.1f}" y="{yy-8}" width="{X(v[2])-X(v[1])+12:.1f}" height="16" fill="transparent"/></g>')
            s.append(f'<text x="{X(v[2])+6:.1f}" y="{yy+4}" font-size="12">{pct(v[0])}{"" if i!=1 else (" own" if kind=="own" else " carried")}</text>')
    s.append('</svg>')
    tbl = ''.join(f'<tr><td>{e(n)}</td><td>{k}</td><td class="n">{pct(v[0],1)}</td><td class="n">{pct(v[1],1)}–{pct(v[2],1)}</td><td class="n">{int(v[3])}</td></tr>'
                  for n, pts, _ in rows for k, v in pts)
    return f"""<figure><h3>Does an 80% band hold 80%?</h3>
<p class="sub">Share of fires whose growth by the next satellite look fell inside the forecast's 80% band, half-day horizon. The shaded strip is the bar written before the run: 75–85% holds. MODEL.</p>
<div class="key"><span><i style="background:{BLUE}"></i>the region's own band, held out by year</span><span><i style="background:{ORANGE}"></i>the lower 48's band, carried unchanged</span></div>
{''.join(s)}
<details><summary>Table</summary><div class="tablewrap"><table><tr><th>region</th><th>band</th><th>inside</th><th>95% interval</th><th>fires</th></tr>{tbl}</table></div></details>
<figcaption>Sources: wildfire-maptest x-spread-product/PRODUCT.txt, x-spread-canada/CANADA.txt, x-spread-abroad/ABROAD.txt. Every band here is stated from what is known at the look: the fire's size, the hour and the time to the next pass. Each region's own band lands within a point or two of 80%; carried, the band runs wide - too cautious, never too narrow. With the day's weather as measured afterward, the lower 48's band holds {pct(l48_half[0])} at ×{w_l48:.0f}.</figcaption></figure>"""

def fig_federal():
    W, L, Rm, top, Hh = 720, 46, 16, 22, 270
    lo, hi = math.log10(0.4), math.log10(25)
    Y = lambda v: top + (hi - math.log10(v)) / (hi - lo) * (Hh - top - 44)
    X = lambda i: L + (i - 0.5) / 10 * (W - L - Rm)
    s = [f'<svg viewBox="0 0 {W} {Hh}" width="100%" role="img" aria-label="Federal burn probability, stated against burned, by tenth">']
    for v in (0.5, 1, 2, 5, 10, 20):
        dash = ' stroke-dasharray="3 3"' if v == 1 else ''
        s.append(f'<line x1="{L}" x2="{W-Rm}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{"#16181b" if v==1 else "#e6e2da"}"{dash}/>')
        s.append(f'<text x="{L-6}" y="{Y(v)+4:.1f}" font-size="12" text-anchor="end" class="mut">×{v:g}</text>')
    s.append(f'<text x="{L+4}" y="{Y(1)+16:.1f}" font-size="12" class="mut">burned as stated</text>')
    for t, m, o, r in bp:
        s.append(f'<text x="{X(t):.1f}" y="{Hh-24}" font-size="12" text-anchor="middle" class="mut">{t}</text>')
        if r == 'nan':
            s.append(f'<text x="{X(t):.1f}" y="{Y(1)-8:.1f}" font-size="11" text-anchor="middle" class="mut" data-tip="Tenth 1: the map says 0.00000 a year; {o:.5f} burned a year.">map 0</text>')
            continue
        v = float(r)
        tip = f'Tenth {t}: the map says {m:.5f} a year; {o:.5f} burned a year, 2021–25 (×{v:.2f})'
        s.append(f'<g data-tip="{e(tip)}"><line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{Y(1):.1f}" y2="{Y(v):.1f}" stroke="{BLUE}" stroke-width="2"/>'
                 f'<circle cx="{X(t):.1f}" cy="{Y(v):.1f}" r="5" fill="{BLUE}" stroke="#f7f5f0" stroke-width="2"/>'
                 f'<rect x="{X(t)-16:.1f}" y="{min(Y(v),Y(1))-8:.1f}" width="32" height="{abs(Y(v)-Y(1))+16:.1f}" fill="transparent"/></g>')
        if t in (2, 10):
            s.append(f'<text x="{X(t)+9:.1f}" y="{Y(v)+4:.1f}" font-size="12">×{v:.2f}</text>')
    s.append(f'<text x="{(L+W)/2:.0f}" y="{Hh-6}" font-size="12" text-anchor="middle" class="mut">tenths of the West by the map’s stated burn probability, low to high</text></svg>')
    tbl = ''.join(f'<tr><td class="n">{t}</td><td class="n">{m:.5f}</td><td class="n">{o:.5f}</td><td class="n">{"—" if r == "nan" else r}</td></tr>' for t, m, o, r in bp)
    return f"""<figure><h3>Does the federal 1% mean 1%?</h3>
<p class="sub">The U.S. Forest Service's burn-probability map (FSim), cut into tenths across the 11 western states, against the share that burned a year in 2021–25. Above the line, more burned than the map said; below it, less.</p>
{''.join(s)}
<details><summary>Table</summary><div class="tablewrap"><table><tr><th>tenth</th><th>map, a year</th><th>burned, a year</th><th>ratio</th></tr>{tbl}</table></div></details>
<figcaption>The map ranks well (AUC {fs_auc:.3f}, against {ct_auc:.3f} for a plain count of past burns) but its top tenth burned at {bp[-1][3]} of its stated rate. The low tenths' ratios sit on very small numbers; see the table. As registered and filed, before fires missing from its file were added: {cto['map']:.3f}, {cto['count']:.3f} and {cto['top']}; the result is the same. Source: x-spread-count, run again with the missing fires from Monitoring Trends in Burn Severity (USGS and USDA Forest Service).</figcaption></figure>"""

def fig_clock():
    names = dict(abroad)
    rows = [(f'Lower 48, {nG} town fires (median)', go_med_min / 60, vi_med_g, None)]
    for k in ['CL-LT', 'US-LP', 'US-LA', 'GR-VA', 'AU-WO', 'AU-RS', 'GR-MT', 'CA-JS', 'PT-PG']:
        note = f'GOES: no flag in {la_scans} scans' if k == 'US-LA' else (None if k in goes_ab else 'GOES not run')
        rows.append((names[k], goes_ab.get(k), None if k == 'US-LA' else vi[k], note))
    W, L, Rm, rowh, top = 720, 250, 16, 30, 24
    X = lambda h: L + h / 20 * (W - L - Rm)
    Hh = top + rowh * len(rows) + 22
    s = [f'<svg viewBox="0 0 {W} {Hh}" width="100%" role="img" aria-label="Hours from report to first satellite detection">']
    for h in (0, 3, 6, 9, 12, 15, 18):
        s.append(f'<line x1="{X(h):.1f}" x2="{X(h):.1f}" y1="{top-8}" y2="{Hh-20}" stroke="#e6e2da"/>'
                 f'<text x="{X(h):.1f}" y="{Hh-4}" font-size="12" text-anchor="middle" class="mut">{h} h</text>')
    for i, (n, g, v, note) in enumerate(rows):
        y = top + i * rowh + 8
        fw = ' font-weight="600"' if i == 0 else ''
        s.append(f'<text x="0" y="{y+4}" font-size="13"{fw}>{e(n)}</text>')
        if g is not None:
            s.append(f'<line x1="{X(g):.1f}" x2="{X(v):.1f}" y1="{y}" y2="{y}" stroke="#c9c3b8" stroke-width="2"/>')
            s.append(f'<g data-tip="{e(n)}: GOES first flag {g*60:.0f} min after the report"><circle cx="{X(g):.1f}" cy="{y}" r="5" fill="{BLUE}" stroke="#f7f5f0" stroke-width="2"/><rect x="{X(g)-10:.1f}" y="{y-10}" width="20" height="20" fill="transparent"/></g>')
        if v is None:      # Lahaina's morning fire: the next detection is the pass that saw the afternoon fire
            s.append(f'<text x="{L}" y="{y+4}" font-size="11" class="mut">{e("VIIRS: not seen before the afternoon fire. " + note)}</text>'); continue
        s.append(f'<g data-tip="{e(n)}: first VIIRS look {v:.2f} h after the report"><circle cx="{X(v):.1f}" cy="{y}" r="5" fill="{ORANGE}" stroke="#f7f5f0" stroke-width="2"/><rect x="{X(v)-10:.1f}" y="{y-10}" width="20" height="20" fill="transparent"/></g>')
        if i == 0:
            s.append(f'<text x="{X(g):.1f}" y="{y-10}" font-size="12">GOES {g*60:.0f} min</text><text x="{X(v):.1f}" y="{y-10}" font-size="12" text-anchor="middle">VIIRS {v:.1f} h</text>')
        if note:
            if v < 12:
                s.append(f'<text x="{X(v)+10:.1f}" y="{y+4}" font-size="11" class="mut">{e(note)}</text>')
            else:
                s.append(f'<text x="{X(v)-10:.1f}" y="{y+4}" font-size="11" class="mut" text-anchor="end">{e(note)}</text>')
    s.append('</svg>')
    tbl = ''.join(f'<tr><td>{e(n)}</td><td class="n">{"—" if g is None else f"{g*60:.0f} min"}</td><td class="n">{"not seen before the afternoon fire" if v is None else f"{v:.2f} h"}</td></tr>' for n, g, v, _ in rows)
    return f"""<figure><h3>The blind window: report to first satellite detection</h3>
<p class="sub">Hours from the report of a fire (in the lower 48, the discovery time in the federal record) to the first detection near its origin. VIIRS passes twice a day at fine detail; GOES watches a fixed half of the globe every 5–10 minutes at coarse detail.</p>
<div class="key"><span><i style="background:{BLUE}"></i>GOES first flag</span><span><i style="background:{ORANGE}"></i>VIIRS first look</span></div>
{''.join(s)}
<details><summary>Table</summary><div class="tablewrap"><table><tr><th>fire</th><th>GOES</th><th>VIIRS</th></tr>{tbl}</table></div></details>
<figcaption>Lower 48: x-spread-blind/BLIND.txt, x-spread-goes/GOES.txt. Outside the lower 48: x-spread-blindabroad/BLINDABROAD.txt, x-spread-goesabroad/GOESABROAD.txt; for {la_blk_n} of the {la_scans} GOES scans between Lahaina's two fires, sun glint or angle blocked the view. GOES flagged {go_before} of the {nG} U.S. fires before the discovery time in the federal record, which for some was logged late; {pct(go_blind,0)} ({go_blind_n} of {go_blind_of}) were still unflagged six hours in, and of {gc_n} fires it missed for six hours, {gc_cl} sat under clear sky (x-spread-goescloud).</figcaption></figure>"""

# ---------- Dec 23 2026: the counts without the doubles stand in for the frozen ones while the two bodies are written; put back for the dated notices ----------
def one(rx, txt=COLD): m = re.search(rx, txt, re.S); assert m, rx; return m.groups()
_m = lambda s: float(s.replace('\u2212', '-'))
r238, r61, s238 = RCJ['240 warn10 Norrbom, Glade out'], RCJ['62 redflag Glade out'], RCJ['240 start10 Norrbom, Glade out']; near_ = lambda a, b: abs(a - b) < 6e-4
assert (cs_['n'], cs_['warn'], cs_['gust'], cs_['two'], cs_['none']) == (r238['n'], r238['warn'], r238['inFG_qR'], r238['inFS_qR'], r238['inF_qR']) and near_(cs_['D'], r238['D'][0]) and near_(cs_['D2'], r238['D'][1])
assert (cs_['F'], cs_['FG'], cs_['FS']) == (s238['F'], s238['FG'], s238['FS']) and near_(cs_['DG'], s238['D'][0]) and (ct_['n'], ct_['warn'], ct_['F'], ct_['either']) == (r61['n'], r61['warn'], r61['inF'], r61['either'])
_dj = {k: DBJ[k]['new'] for k in ('site10', 'region', 'band', 'placebo', 'loyo')}
assert [_dj['site10'][k] for k in ('past', 'map', 'n')] == cs_['sites'] and _dj['region']['CA']['n'] == cs_['ca'][0] and _dj['band']['100+']['n'] == cs_['top'][0] and _dj['placebo']['n'] == cs_['n'] and near_(_dj['placebo']['D'][0], cs_['DP'])
nS, nT, nW, nG, (sW, sC) = cs_['n'], ct_['n'], ca_['n'], cg['town']['n'], (CN['sites, copied from double-cold/SITES-COLD.json'], CN['cameras, copied from double-count/SITES.json'])
nC = sW['of']; assert nC == sC['of'] and (nS, nT, nW, nG, nC) == (238, 61, 66, 64, 41)
c_half, c_lo, c_hi = map(int, one(r'"about (\d+) sites, and anywhere from (\d+) to (\d+) fits these fires"')); assert c_half == sW['half']
w_ps, w_mp, w_h1, w_l1, w_u1, w_h2, w_l2, w_u2 = [int(x.replace(',', '')) for x in one(r'watched (\d+) of 66 \(random: about 13%\), and 350 placed on the map (\d+)\. Half the blind hours would take about (\d+) sites on past starts \((\d+) to (\d+)\) and about (\d+) on the map \((\d+) to ([\d,]+)\)')]
_l20 = [_m(x) for x in one(r'New: "\((\+0\.065), 95% interval (\u22120\.012) to (\+0\.143)\)"')]; assert near_(_l20[0], _dj['loyo']['inFG'][1]) and near_(_l20[0], cs_['no2020']) and _dj['loyo']['inFG'][0] == lo_min_y
ag_w, ag_g, ag_n, ag_d, ag_dl, ag_dh, ag_zl, ag_zh = one(r'\*\*without Norrbom and Glade\*\* \| \*\*(\d+) / (\d+) of (\d+)\*\* \(frozen 109 / 85\) \| \*\*(-[\d.]+) \[(-[\d.]+), (-[\d.]+)\]\*\* \| \[(-[\d.]+), (-[\d.]+)\]', AGC); assert int(ag_n) == nS
ag_two = int(one(r'ranking 82 of the 238 .{0,60}?, or (\d+) with the gust over two days', AGC)[0])
# Dec 23 2026 (x-wf-scar-page): the chart's first row sets GOES beside VIIRS on the same fires, the nG that GOES files could time; vi_med is the median of all nW
_drop = {d['main_reading_drops'].upper() for d in __import__('csv').DictReader(PLANF('window-doubles/DOUBLES.csv').splitlines()) if d['grade'] == 'PROVED'}
_v64 = sorted(f['V_minus_disc_h'] for f in json.loads(HEADF('x-spread-goes/goes.json'))['fires'] if f['set'] == 'CATASTROPHE' and f['timed'] and f['id'].upper() not in _drop); assert len(_v64) == nG
vi_med_g = __import__('statistics').median(_v64); assert f'{vi_med_g:.1f}' == f'{cb["med"][0]:.1f}'
NEW = dict(vi_med=cb['med'][0], go_med_min=cg['town']['med_min'], go_before=cg['town']['before'], go_blind=cg['town']['share'], go_blind_n=cg['town']['late'], go_blind_of=cg['town']['of'], gc_n=cc['missed'], gc_cl=cc['clear'], tc_missed=cc['town_missed'], tc_clear=cc['town_clear'], tc_cloud=cc['town_cloud'],
    alc_silent=ca_['codes6'], alc_none72=ca_['codes72'], al_silent6=ca_['words6'], al_none72=ca_['words72'], sl_any=ca_['any'], sl_fire=ca_['fire'], sl_f1=ca_['early'][0], sl_n1=ca_['early'][1], sl_f2=ca_['late'][0], sl_n2=ca_['late'][1], sl2_local=ca_['local'], sl2_floc=ca_['local_fire'],
    hc_n=ca_['homes'], hc_med=ca_['homes_min'] / 60, hc_sub1=ca_['homes_hour'], hc_lead=ca_['homes_alert'], hc_first=ca_['homes_first'],
    rf_r=ct_['warn'] / nT, rf_f=ct_['F'] / nT, rf_either=ct_['either'], rf_neither=ct_['neither'], rf_unwarned_inF=ct_['unwarned_in'], ss_n=ct_['scar'], fr_n=round(ct_['in1']), fr_c5=ct_['in5'] / nT, fr_map=ct_['map1'] / nT,
    fw_c1=round(ct_['wind1']), f_c1=round(ct_['in1']), fg_c1=round(ct_['gust1']), fs_c1=round(ct_['two1']), ts_n=round(ct_['stage']), ts_f=round(ct_['in1']),
    ld={'F0': (round(ct_['day']), ct_['five']['F0']), 'F7': (round(ct_['week']), ct_['five']['F7']), 'F14': (round(ct_['fortnight']), None), 'K': (round(ct_['season']), None)},
    sen={**sen, 'MAP': (sW['CA']['MAP'] / nC, sen['MAP'][1])}, sw={'STARTS': (w_ps / nW, w_ps), 'MAP': (w_mp / nW, w_mp)}, cam_seen=sC['seen'], cam_nh=nC - sC['seen'],
    si_p=cs_['sites'][0], si_m=cs_['sites'][1], si_n=cs_['sites'][2], dSI=[_dj['site10']['D'], *_dj['site10']['ci']],
    n10=nS, kF=round(cs_['F']), kG=round(cs_['FG']), kS=round(cs_['FS']), g10=cs_['gains'], l10=cs_['losses'], kP=round(cs_['placebo']), dG=[s238['D'][0], *s238['ci'][0]], dP=[_dj['placebo']['D'][0], *_dj['placebo']['ci'][0]],
    w10_kg=round(cs_['gust']), w10_ks=round(cs_['two']), w10_kf=round(cs_['none']), w10_kr=round(cs_['warn']), dW=[r238['D'][0], *r238['ci'][0]], dWS=[r238['D'][1], *r238['ci'][1]], w10_shared=cs_['share_a_day'],
    rg_ca_n=cs_['ca'][0], rg_re_n=cs_['rest'][0], dCA=[_dj['region']['CA']['D'][0], *_dj['region']['CA']['ci'][0]], dRE=[_dj['region']['rest']['D'][0], *_dj['region']['rest']['ci'][0]],
    bt_n=cs_['top'][0], dBT=[_dj['band']['100+']['D'][0], *_dj['band']['100+']['ci'][0]], bd_n=cs_['band'], dLo=_l20, y20=round(cs_['net2020']))
assert all(k in globals() for k in NEW), [k for k in NEW if k not in globals()]
KEEP = {k: globals()[k] for k in NEW}; globals().update(NEW)
assert ca_['both'] == alc_agn and near_(ca_['lead'], alc_ag) and kG - kF == g10 - l10 == 21 and dCA[1] < 0 < dRE[1] and dBT[1] < 0 and dW[2] < 0 < dWS[2] and n24 == cs_['late'] and ct_['unwarned'] == nT - ct_['warn']

# ---------- page A: the method ----------
grid = [
 ('Wildfire', f'{SITE}/replays/wildfire/',
  'Fires of 2015 to Nov. 18, 2026 played over the federal map; nine town-fire reports from outside the lower 48, two of them Lahaina\'s.',
  f'{st("met","ranks")} the federal map: AUC {fs_auc:.3f}, vs {ct_auc:.3f} for a count of past burns. {st("miss","calibration")} its top tenth burned at {bp[-1][3]} of its stated rate. {st("miss","2026")} California\'s large 2026 starts: {ca26:.0f}% in its top 5%, chance.',
  f'{st("met","holds")} 80% band from what is known at the look: {pct(l48_ref[0])} inside, lower 48 held out by year ({pct(l48_half[0])} with the day\'s weather); own bands abroad {pct(med_own[0])}–{pct(can_own[0])}. {st("miss","travel")} carried unchanged, it runs wide. Over half a day nothing tried narrows it - not GOES’s record, not hourly weather; over a day a quantile forest does (×{zoo_wp:.0f} against ×{zoo_w0:.0f}).',
  f'Report to first VIIRS look: median {vi_med:.1f} h in the lower 48; eight others, seven of them abroad, {vi_lo:.1f} to {vi_hi:.1f} h. GOES: half within {go_med_min:.0f} min, but {pct(go_blind,0)} still unflagged at 6 h. The public alert (IPAWS): none within 6 h for {al_silent6} of {nW} by the message words, {alc_silent} of {nW} when fire and evacuation event codes count too; GOES first by a median {al_ag:.1f} h. With the text sent to phones read too: 44 of 66, and 2.5 h.',
  f'{st("met","California")} 50 sensors of 20 km sited on the 2016 federal map watched {sen["MAP"][0]*100:.0f}% of California\'s town fires of 2017–25 (random: about {sen_med*100:.0f}%). {st("met","the West")} On the West\'s {nW} town fires, 350 sites on past fire starts watched {sw["STARTS"][1]} and 350 on the federal map {sw["MAP"][1]} (random: about {sw_med*100:.0f}%). A later test went to the map: outside California, of {nh_n:,} fires that grew large and match no loss report, its sites were near {nh_m} and past starts\' near {nh_p}, with each state\'s number of sites the same for both. The fire cameras on the state\'s layer on Dec. 11, 2026 have a line of sight to a 100 m smoke column over {cam_seen} of California\'s {nC} town-fire origins. The best 1% of ground-days by map and dryness held {fr_n} of the West\'s {nT}.'),
 ('Right whale', f'{SITE}/replays/right-whale/',
  '2010–2026: sightings, recorders, traffic and rope, played forward.',
  f'{st("met","strikes")} {rw_sk} of {rw_sn} strike carcasses in the lethal field\'s top 5% ({rw_strike_pct}%; chance 5%). Against chance drawn where whales are reported ({rw_sch}%) that is not a clear difference (p {rw_sp}); at the positions used before it is {rw_bk} of {rw_bn}, p {rw_bp}. {st("met","rope")} {rw_rope_pct}% of entanglements in the rope field\'s top 25% (n 56). {st("miss","Gulf")} Gulf of St. Lawrence: {rw_gsl}% (n 8).',
  None,
  f'Presence within 30 km of a working recorder: {rw_gap}% of expected presence, 2010–2025 ({rw_gap23}% in 2023).',
  None),
 ('Manatee', None, 'Draft replay.',
  f'{st("miss","model")} density × boat access: {man_model}% of watercraft deaths in its top 5%, against {man_t1[1]}% for past deaths alone. On two later maps of the water, {man_v2}% against {man_past}% and {man_t3[0]}% against {man_t3[1]}%. All three missed.', None, None, None),
 ('Rice\'s whale', None, 'Draft replay.', 'Cannot be tested: two or three known strikes, none located in the habitat.', None, None, None),
 ('Polar bear', None, 'Draft replay.', 'Cannot be tested yet: no public record of deaths finer than a subpopulation.', None, None, None),
]
OPEN = {('Right whale', 3): 'Open: a forecast needs individual re-sightings — the request to the Consortium.',
        ('Right whale', 5): 'Built; its numbers stay off the record until a cold run.'}
trs = []
for name, link, *cells in grid:
    tds = ''.join(f'<td class="na">{e(OPEN.get((name, j), "open"))}</td>' if c is None else f'<td>{c}</td>' for j, c in enumerate(cells, 1))
    nm = f'<a href="{link}">{e(name)}</a>' if link else e(name)
    trs.append(f'<tr><th scope="row">{nm}</th>{tds}</tr>')

A = f"""<p class="dateline">Replays · method</p>
<h1>A replay is the first rung</h1>
<p class="deck">A replay plays a public record forward on a map. On its own it is a picture. The work climbs four more rungs: a field with a fair test, a forecast with a score, the holes in hours, and sensor experiments run on the replay. Each rung is a test, most with the bar written before the run.</p>
<h2>The ladder</h2>
<ol class="ladder">
<li><b>Replay.</b> A public record played forward on a map, in its own time order. It shows what happened and claims nothing.</li>
<li><b>A field and a fair test.</b> A surface that says where the harm should be, scored against what happened after it was drawn. Chance is printed beside every score, with its interval.</li>
<li><b>A forecast with a score.</b> A statement about the next few hours, made only from what was known at the time, with a stated band. The score is how often the truth lands inside it.</li>
<li><b>Holes, in hours.</b> How long a harm goes unseen by the instruments that exist: the gap between the first report and the first record.</li>
<li><b>Sensor experiments on the replay.</b> Thin the record or add an instrument, rerun the history, and measure what changes. A proposed sensor earns its place here, before anything goes in the water or on a ridge.</li>
</ol>
<h2>Where each system stands</h2>
<p>One cell per rung. Blue tags are bars met, red tags bars missed. Grey cells are open and say what they wait on.</p>
<div class="tablewrap"><table class="grid"><tr><th></th><th>1 Replay</th><th>2 Field, fair test</th><th>3 Forecast</th><th>4 Holes</th><th>5 Sensors</th></tr>{''.join(trs)}</table></div>
<p class="cite">Wildfire: wildfire-maptest's x-spread READINGs, via wildfire-atlas/out/pins.json. Right whale, manatee, Rice's whale, polar bear: the public right-whale page, "The same test on other systems". MODEL throughout.</p>
<h2>How every number here was made</h2>
<ol>
<li><b>The test is written first.</b> Each run starts as a rule file: the data, the bar that decides each word, guards that must pass, and the registrant's own expectations. It is committed before the data is opened.</li>
<li><b>A separate Claude session runs it.</b> It is a second session that has not seen the work, and it runs the rule cold. No outside person has checked the tests. If a guard fails, the run is not read; it is rerun alone. On Dec 11 two runs sharing a machine tripped each other's guards; rerun alone, every value came back the same.</li>
<li><b>Every result is kept.</b> The wildfire ledger lists {len(rows)} tests one line each, misses with the rest.</li>
<li><b>The registrant is scored too.</b> About {round(ex_met/ex_all*10)} in 10 of the expectations written before the runs came true ({ex_met} of {ex_all}), scored run by run on the state page — so the registrant is not reading the answer first.</li>
<li><b>Every public number traces to a record.</b> The page builders read each figure from a committed file and stop if it changes; models are labeled MODEL; corrections are dated and kept in full on the page they correct.</li>
</ol>
<h2>What the climb is for</h2>
<p>Under every system sits the same question: where does harm land, when is it seen, and what would see it sooner. The replay answers none of these. The fair test answers the first, the holes the second in hours, and the sensor experiments the third — on the record, before money is spent.</p>
<p class="byline">The frame — replay as the floor, and the question of what would see harm sooner — is Liam Freaney's. The five-rung decomposition and this wording are Claude's; the tests were registered and run by Claude sessions and are listed in the ledgers.</p>"""
open(f'{OUT}/method.html', 'w').write(page('Replays — the method', A))

# ---------- page B: new top of the wildfire page ----------
led = ''.join(f'<tr><td>{e(b)}</td><td>{e(w)}</td><td>{e(v)}</td></tr>' for b, w, v in rows)
B = f"""<p class="dateline">Replays · wildfire</p>
<h1>Wildfire: from replay to forecast</h1>
<p class="deck">The replay map, linked at the foot of this page, plays fires against the federal risk map. This page is what the replay is for: a fair test of that map, a forecast of the next few hours with a score, and the hours a fire goes unseen. MODEL throughout. Every test is listed at the end, misses included. Most had their bar set before the run; a few early ones and the case tables did not.</p>
<p><b>Not a live forecast, and not for use near a fire.</b> Nothing here follows a fire that is burning now. Near a fire, follow local officials and evacuation orders; in an emergency call 911.</p>
<h2>The five rungs, for wildfire</h2>
<div class="tablewrap"><table class="grid">
<tr><th>1 Replay</th><td>Fires of 2015 to Nov. 18, 2026 played over the federal burn-probability map (linked below), and nine town-fire reports from outside the lower 48, two of them Lahaina's.</td></tr>
<tr><th>2 Fair test</th><td>{st("met","ranks")} The federal map ranks where fire goes: AUC {fs_auc:.3f}, against {ct_auc:.3f} for a plain count of past burns in the 10 km square around each place, 2021–25 (a gap of {ctn['gap']:.3f}, 95% interval {ctn['lo']:.3f} to {ctn['hi']:.3f}; counted over a 41 km square, a side reading, the gap is {ctn['wide']:.3f}). {st("miss","calibrated")} It does not mean what it says at the top: its highest tenth burned at {bp[-1][3]} of its stated rate. {st("miss","2026")} California's large 2026 starts landed in its top 5% at chance ({ca26_iv}).</td></tr>
<tr><th>3 Forecast</th><td>{st("met","holds")} From the first satellite look: how much a fire adds by the next look, with an 80% band, stated from the fire's size, the hour and the time to the next pass. Held out by year in the lower 48 (each year's fires scored on a fit to the other years, later ones included), {pct(l48_ref[0])} of fires land inside; the band is ×{w_ref:.0f} wide, high to low. With the day's weather as measured afterward, {pct(l48_half[0])} land inside a band ×{w_l48:.0f} wide, and one such forecast read: <i>“{e(ex_q)}”</i> That one missed: {e(ex_out[0].lower() + ex_out[1:])}. {st("miss","travel")} Carried unchanged to Canada, Australia or the Mediterranean, the band runs wide; each region's own holds. {st("miss","narrower")} Over half a day nothing tried has narrowed it: gradient-boosted trees did not beat the straight line, and how hard the fire is burning at the look (its radiative power) buys about what the weather does ({frp_day:+.3f} in log error over a day) and moves the with-weather band only from ×{w_l48:.0f} to ×{frp_w:.0f}, inside its noise. {st("met","a day ahead")} Eight ways of letting the band bend with the fire were put up against the straight one, the choice made each year from the other years only: over a day a quantile forest wins every year, its band ×{zoo_wp:.0f} instead of ×{zoo_w0:.0f} at {pct(zoo_c)} coverage ({abs(zoo_d)*100:.0f}% better on a score that charges for misses). Over half a day none beats the straight line. {st("miss","weather")} Round two added the fire's geostationary record of the last day (GOES, every 5–15 minutes) and the hourly weather model's wind, gust, humidity and forecast at the fire (HRRR), all known at the look: neither horizon got sharper. Even the weather as it actually happened over the next hours would have improved the forecast by only {abs(z2_hind[0])*100:.0f}% over half a day and {abs(z2_hind[1])*100:.0f}% over a day - the width is not in the weather at the start. {st("met","no single speed")} How far new fire lands beyond what had burned, by the next look, has no typical scale: one half-day step in ten reaches {tl_u90:.0f} km or more, and Texas's Smokehouse Creek fire put new fire {tl_max:.0f} km out in {tl_gap:.1f} hours. A fire's last advance says little about its next (correlation {tl_rho:.2f}). The tail is as heavy as the ordinary spread of fire makes it: nothing in the satellite record requires embers jumping kilometres ahead, and nothing rules it out. Inside a fire, in the satellite record, the reach grows with the wait about as fast as a random walk: from a look within the first hours, the miss grows as the wait to the power {sc_h:.2f}, so halving what a sensor misses takes about {2 ** (1 / sc_h):.0f} times as many looks; from a look half a day in, the rest of the day adds little (power {sc_hh:.2f}), and a day's reach is its largest burst, not its steps added end to end. (The record's limits all push these powers down, so the true ones may be higher, and the true number of looks smaller than {2 ** (1 / sc_h):.0f} times.) The same long reach shows up abroad: across Australia's and the Mediterranean's fires the tail index is {at_xi:.2f}, against {at_l48:.2f} for the lower 48 at the same cut, a gap the record cannot tell from none - and it is Australia's ({at_au:.2f}); the Mediterranean's alone is near the thin end ({at_med:.2f}). {st("met","runs, not jumps")} Between the twice-daily looks the geostationary satellite looks every 15 minutes. Of {gj_n} patches of new fire about 9 km or more beyond what had burned, it had watched the fire run there in {gj_run} and seen it light ahead with clear ground between in {gj_ahead}. In {gj_un2} it could not tell, and {gj_un} it never saw. {st("miss","memory")} By that record a fire's burning loses half its memory in about {mm_h:.1f} hours, {mm_day:.1f} by day: worth tracking for the next few hours, mostly forgotten by the next look. {st("miss","the next hour")} Adding the fire's GOES power just before a look narrows the next hour's miss only from a factor of {nc_x0:.2f} to {nc_x1:.2f}: real, and too small to change a forecast. {st("miss","the fight")} Nor does the national fire situation the day before - the preparedness level and the count of large fires uncontained, from the daily Incident Management Situation Report: it adds nothing to what the fire's own record says. {st("miss","old scars")} Ground burned in the previous ten years steers the first day little, if at all: new fire landed on old scars at {os_r:.2f} times their share of the ground within reach (95% interval 0.75 to 1.02). On scars one to three years old it was 0.68 (0.43 to 0.96), a side reading.</td></tr>
<tr><th>4 Holes</th><td>Town-destroying fires, in the U.S. counts here, are fires that destroyed 100 or more structures, whether or not they reached a town. In the lower 48 they go a median {vi_med:.1f} hours from report to the first VIIRS look. Eight others looked up one by one, seven abroad and Lahaina's afternoon fire, took from half an hour to {vi_hi:.1f} hours. GOES flags half of the lower 48's within {go_med_min:.0f} minutes of the discovery time in the federal record — {go_before} of {nG} before it, though some of those times were logged late (Marshall's by hours) — but {pct(go_blind,0)} ({go_blind_n} of {go_blind_of}) were still unflagged six hours in — {tc_clear} of those {tc_missed} under clear sky, {tc_cloud} under cloud — and it did not flag Lahaina's morning fire in the eight hours before the afternoon fire, though for {la_blk} minutes of that stretch sun glint or angle blocked its view. {st("miss","the public")} The federal alert channel (IPAWS: phone alerts, EAS, the public feed) is the longest gap: {alc_silent} of the West's {nW} town fires had no fire alert over their origin within six hours of the report, and {alc_none72} had none within three days, counting fire-warning and evacuation codes as well as the message words ({al_silent6} and {al_none72} by the words alone); where both exist, GOES flagged the fire a median {alc_ag:.2f} hours before the alert ({alc_agn} fires). Those counts leave out fire warnings given only in the text sent to phones; with that text read too, 44 of the 66 had none within six hours and GOES was first by a median 2.5 hours. Of the six California town fires of 2024–25, all of which had an alert, three had it within the hour ({', '.join(alq[:2])} and {alq[2]}); Park's took {al_late['Park']} hours, Airport's {al_late['Airport']} and Borel's {al_borel}. An alert over the origin is not an alert to every neighborhood that burned: on the Eaton Fire, which started on the evening of Jan. 7, 2025, the first for areas west of Lake Avenue came at 3:25 the next morning (<a href="https://file.lacounty.gov/SDSInter/lac/1192777_AAR_EatonFireSynopsisofFindingsandTimeline.pdf">Los Angeles County</a>). Borel's first alert carried its wildfire warning only in the text sent to phones, which the counts above do not read; they start from its next one, at {al_late['Borel']} hours. Of the {ct_['unwarned']} town fires that started with no Red Flag Warning up, {rf_unwarned_inF} started inside the ranked ground-days of the same size as the warnings ({rf_q*100:.1f}% of the West's ground-days); a warning or that ranking together held {rf_either} of the {nT} on {rf_union*100:.1f}% of ground-days, and {rf_neither} were in neither. Can the list go out early? Ranked on the dryness of a week before instead of the day's, the best 1% of ground-days held {ld['F7'][0]} of the {nT} against the day's {ld['F0'][0]} (two weeks before: {ld['F14'][0]}); at 5% of ground-days the week-ahead list held {ld['F7'][1]} against {ld['F0'][1]}. The season alone - the same dates in other years - held {ld['K'][0]} at 1%, so the date alone does not do the work: the list has to follow the year's own dryness. Burned ground does not mark the starts: {ss_n} of the {nT} began on land burned in the ten years before, against {ss_b*100:.0f}% of other large fires' starts - about the share of the West that is recent burn. The one fire with a ground log of its embers - NIST's record of the Camp fire's morning - against the weather satellite's five-minute fire pixels: {cp_apart} of 159 logged spot fires landed two pixels or more from anything the satellite had flagged, {cp_caught} got a new, separate pixel within half an hour, and from {cp_dark0} to {cp_dark1} local time ({cp_darkn} scans), as the fire ran into Paradise, the satellite flagged no fire at all within 30 km. In the year before each of those {al_silent6} silent fires, a fire or evacuation alert had gone out over the same channel somewhere in the county for {sl_fire} of them ({sl_f1} of the {sl_n1} fires of 2017–20, {sl_f2} of the {sl_n2} of 2021–25); {sl_any} had seen some non-weather alert, but most of that came from state and national senders (AMBER, highway patrol, earthquake): a sender named as the county\'s own - county, city, sheriff, county emergency office or dispatch - had used the channel in the year before for {sl2_local} of the {al_silent6}, and for a fire or evacuation for {sl2_floc}. Counties' own warning systems are not in this archive. {st("miss","the homes")} On California's {hc_n} town fires with CAL FIRE's damage records, GOES had fire within a pixel (2.5-4.3 km) of structures that burned a median {hc_med*60:.0f} minutes after the report, within the hour on {hc_sub1}; the public alert came before that on {hc_lead}. On {hc_first} of the {hc_n} the first satellite flag was already within a pixel of a structure that burned.</td></tr>
<tr><th>5 Sensors</th><td>Fixed sensors watching 20 km each, sited only on what was known by 2016, scored on the town fires of 2017–25. {st("met","California")} Fifty placed on the 2016 federal map's high ground would have watched {sen['MAP'][0]*100:.0f}% of California's {nC} (random: about {sen_med*100:.0f}%). Half their blind hours would take about {c_half} sites, and anywhere from {c_lo} to {c_hi} fits these fires: five that VIIRS never saw near their start in three days carry most of the hours. {st("met","the West")} Across the eleven western states, 350 placed where fires had started before watched {sw['STARTS'][1]} of {nW} (random: about {sw_med*100:.0f}%), and 350 placed on the map {sw['MAP'][1]}. Half the blind hours would take about {w_h1} sites on past starts ({w_l1} to {w_u1}) and about {w_h2} on the map ({w_l2} to {w_u2:,}). Eleven fires escaped every rule, all outside California; seven were 2020 fires in Oregon and Colorado. {st("met","past starts or the map")} Three later tests set the two ways of choosing sites against each other, each on different fires, and they did not give one answer. With the 350 sites free to fall in any state, those drawn from past starts had {si_p} of {si_n} starts within 20 km (fires of 2017–24 that destroyed ten or more structures, the {nT} town fires left out) and those drawn from the map {si_m}: {pts(*dSI)}. {st("miss","state by state")} With the same number of sites in each state, on {ps_n} starts of fires that destroyed one to nine structures, the two covered about the same share, to within ten points: {ps_p} and {ps_m} ({pts(*dPS)}). Splitting the sites by land area instead gave {pts(*dPL)}, so this holds for one way of sharing out the sites, not in general. Those two tests used different fires, so they do not show that the choice of states made the first one's lead. {st("met","large fires")} The third test asked about fires that grew past 1,000 acres and match no report of a destroyed building: {nh_n:,} of them, 2017–24, outside California, with each state's number of sites fixed beforehand and the same for both. Here the map's sites were near more of them: {nh_m} against {nh_p} for past starts, a gap of {mg(dNH[0])} points, 95% interval {mg(dNH[2])} to {mg(dNH[1])}. That is against a count of every past start, however small. Sites placed on past fires of 100 acres or more, a side count, were near 550. More than 20 km from any named place the gap was {mg(dNE[0])} points. Splitting the sites by land area gave {mg(_nl[1])} points, and letting them fall in any state {mg(_nf[1])}. Sites placed only by where people live were near {nh_h}, so on these fires past starts did more than a map of where people live. No such sites were tried on the fires that destroyed buildings, and there past starts can still win by finding people. All of these fires grew large, which is what the map is built to rate, so this does not show that it knows where fires start. Within 20 km is distance, not detection. Thinning Alaska's record to one look a pass puts about 31% of the lower 48's miss down to the record's own scatter. That figure mixes two sensors; Canada's, on one, is about 26%. {st("met","the real cameras")} California's fire cameras as the state's layer listed them on Dec. 11, 2026 (1,430, of which {cam_used:,} could be tested) have a terrain line of sight, within 30 km, to a smoke column 100 m tall over {cam_seen} of the {nC} town-fire origins of 2017–25 - more than to burnable land at large ({cam_land*100:.0f}%). That sets the December 2026 network against earlier fires: it scores placement and names the {cam_nh} holes (Camp and McKinney among them), not what was seen at the time. {st("met","the frontier")} Rank every western ground-day of 2017–24 by the 2016 federal map times how dry that ground was that day: {fr_n} of the {nT} fires that took towns started in the best 1% of area-time, sixteen times chance, and {fr_c5*100:.0f}% in the best 5%. The map alone, spending the same 1% on every day of its best ground, held {fr_map*100:.0f}% - the day is what makes the frontier. A hundredth of the West is still about 20,000 cells for a few weeks a year. {st("miss","shutoffs")} PG&amp;E's power shutoffs of 2021, 2024 and 2025 were not on that frontier: {sh_s*100:.0f}% of the ground-days it switched off fell in the best 1%, and {sh_s5*100:.0f}% in the best 5% (the ground it left on, those same days: {sh_r5*100:.0f}%). The frontier has no wind in it, and shutoffs follow the wind. PG&amp;E's 2019 and 2020 shutoffs are not in this record. {st("miss","with wind")} Adding the day's wind (gridMET's daily mean) as a third factor put {fw_c1} of the {nT} in the best 1% instead of {f_c1} - within chance - but changed which: Tubbs, Camp and Woolsey came in, Dixie and Caldor went out. With wind, {fw_s*100:.0f}% of the shut-off ground-days fell on the frontier. {st("miss","with gusts")} Adding the day's strongest gust instead (the HRRR weather model's hourly analysis) put {fg_c1} of the {nT} in the best 1% on the start's date and {fs_c1} over that day and the next, against {f_c1} without it: no difference on either. The two-day figure lands exactly on the edge of its bar (its interval starts at zero), so it is not counted as more. {st("miss","the next day")} Ranked instead on the strongest gust of the day after the start, with every percentile fixed from 2017–20 alone, the frontier put {nx_c} of the {nx_n} town-fire starts of 2021–24 in its best 1%, against {nx_f} without the gust: too few starts to tell a lead from no lead. On all {nx9_n} starts of 2021–24 whose fires destroyed ten or more structures, those {nx_n} among them, fixed the same way, it was {nx9_g} against {nx9_f} ({pts(*dNX)}): still no clear difference, and still too few starts to rule out a lead of ten points. {st("miss","a town list")} A list of {tl_u} California towns ranked by the dry-day fires burning 2–10 km from each in 2017–20 put {tl_t} of the {tl_n} towns that went on to lose ten or more structures in 2021–25 in its top tenth &#8212; no better than chance. The Wildfire Risk to Communities ranking holds more: {tl_r} of the {tl_n} on its April 2026 table. The table posted in May 2024 holds {wr_k} of {wr_n}, with one more on the cutoff. Its publishers date the burn probability to the end of 2020, the fire intensity to the end of 2022, and the buildings to 2022. {st("miss","two more town tests")} Two further tests did no better than that ranking. The 2016 federal map, summed within 10 km of each town, put {tm_m} of the {tm_n} in its top tenth. A yearly count of the frontier's driest ground-days near each town put {td_k} of {td_n} burned town-years in its top tenth; within a town, it picked the year the town burned {td_h*100:.0f}% of the time, where chance is {td_ch*100:.0f}% &#8212; more often than chance, short of the bar set for it. {st("met","gusts at every start")} Take every western start, 2017–24, of a fire that went on to destroy ten or more structures: {n10} starts, the {nT} town fires among them. Ranked by the 2016 federal map times how dry the ground was that day, {kF} started in the riskiest 1% of ground-days. Multiply in that day's strongest gust (the HRRR weather model's analysis) and {kG} did: a difference in share of {civ(dG)}, past the bar written before the run. The gust over that day and the next put {kS} there. That is a net of {g10-l10} starts: {g10} came in, {l10} went out. {st("met","the placebo")} The key check: a gust borrowed from the same place and date a year later put {kP} there, fewer than the {kF} with no gust at all ({civ(dP)}). What helps is that year's wind on that day, on ground the map already rated and the season had already dried, not the windy time of year at that place. The gust adds to the map and the dryness; it replaces neither. <b>What it does not show.</b> This is a look back: the gust is the model's analysis of the day as measured afterward, and the percentiles come from records that include the test years. It is not a forecast. It does not beat the official warning. Set against the National Weather Service's Red Flag Warnings at the same share of the West's ground-days ({w10_q*100:.1f}%), the ranking with that day's gust held {w10_kg} of the {n10} starts and the warnings {w10_kr} ({civ(dW)}); with the gust over that day and the next it held {w10_ks} ({civ(dWS)}). The {n10 - w10_kr} starts outside the warnings, more than half, began where none was in effect at any hour of that day: no warning does not mean no fire. The warning is a forecast; the ranking had the wind as measured afterward. Neither form held more than the warning. How much more the warning holds is uncertain: {w10_shared} of the {n10} starts share a start date with another, and when whole days are resampled in place of single starts the first interval reaches zero. Those counts use the fire record's own start points, and a check found some of them wrong. At the agencies' points the warnings held {ag_w} and the ranking {ag_g} of the {ag_n} ({civ([float(ag_d), float(ag_dl), float(ag_dh)])}), or {ag_two} with the gust over two days; there the interval on whole days stays below zero ({f3s(float(ag_zl))} to {f3s(float(ag_zh))}). Nor does the ranking sharpen a warning already out: on {_ie[6]} starts inside one, it placed them at {_ie[1]} on average and the map alone at {_ie[2]}, on a scale where 0.5 is chance. That rules out a gain of 0.06, not one of 0.03. In 2021–24 the same-day gust gained nothing ({n24} starts: {g24} in, {l24} out); the lift is 2017–20's, and why is not yet known. California and the other ten states show about the same lift (California, {rg_ca_n} starts, {civ(dCA)}; the rest, {rg_re_n} starts, {f3s(dRE[0])}), and California alone is too few starts to say anything on its own. The {bt_n} starts that cost 100 or more structures are too few to tell ({civ(dBT)}); the {bd_n} that cost 10 to 99 show the lift. With any one fire year left out it stayed at {f3s(dLo[0])} or more; without {lo_min_y} its interval reaches below zero ({civ(dLo)}). Fires of one wind event share weather, so the intervals are somewhat narrow, and 2020 alone carries {y20} of the net {g10-l10}. One threshold (1%), one outcome (ten or more structures lost, not towns), one edition of the map. {st("miss","the burned year")} Widened to every California town that lost ten or more structures in 2017–25 ({ty_n} burned town-years), the yearly count picked the year the town burned {ty_h*100:.0f}% of the time, where chance is {ty_ch*100:.0f}%: above chance, short of its bar. On the {ty66_n} town-years of 2017–20, never read before, it was {ty66_h*100:.0f}%. {st("miss","the warning")} The National Weather Service's Red Flag Warnings covered {rf_q*100:.1f}% of the West's ground-days in 2017–24 and {rf_r*100:.0f}% of the town-fire starts; the frontier's best {rf_q*100:.1f}% held {rf_f*100:.0f}%. At that scale the live warning does more than the fixed ranking. The warning carries the forecast wind; giving the ranking that day's gust as measured afterward did not put it ahead: at the warning's share of ground-days the ranking held {w10_kf} of the {n10} starts above without the gust and {w10_kg} with it, and the warnings held {w10_kr}. Inside the warned ground-days, the map's ground put {iw_g*100:.0f}% of the warned town-fire starts in a quarter of the warned area-time (chance 25%); ranked by the map times dryness, {iw_ca*100:.0f}% in California and {iw_rest*100:.0f}% elsewhere. The warning says when; the map says where, in California. {st("miss","no warning")} On ground and days with no warning, given the warnings' own share of ground-days, the map times the dryness of the day before held {ow_f} of {ow_n} starts of fires that destroyed one to nine structures, and that dryness alone {ow_p}: {pts(*dOA)}. The test could not tell them apart. {st("met","past starts, no warning")} With a count of where fires started in 2001–16 in the map's place, it held {ow_d}, against the map's {ow_f} ({pts(*dOB)}). This is a look back: the ranks include the test years, and which ground goes unwarned is known only when the day is over. Most of that lead is California's ({pts(*[_oca[k] for k in (2, 3, 4)])}; the other ten states {pts(*[_ote[k] for k in (2, 3, 4)])}) - a side reading, not a test. {st("miss","when, then where")} Taking the warned ground-days in the map's order until 1% of area-time is spent held {ts_n} of the {nT} against the frontier's {ts_f} - but that rule was built from these same fires, and on 2021–24's it held {ts_l} of 22 against {ts_lf}. It has to be frozen and scored on new fires first.</td></tr>
</table></div>
{fig_bands()}
{fig_federal()}
{fig_clock()}
<details class="ledger"><summary><b>Every test, one line each ({len(rows)})</b> — from spark/WHAT-STANDS.md; {LIST_NOTE}; each row keeps the counts it was filed with, before the Dec. 23, 2026 correction for fires counted twice</summary>
<div class="tablewrap"><table><tr><th>block</th><th>what was tested</th><th>verdict</th></tr>{led}</table></div></details>
<p class="cite">The replay map and the rest of the current page follow this top, unchanged.</p>"""
globals().update(KEEP)      # the notices below are dated: they keep the counts of their day
open(f'{OUT}/wildfire-top.html', 'w').write(page('Wildfire: from replay to forecast', B))
print('ok', len(rows), ex_met, ex_all, round(go_med_min, 1), vi_med, vi7_med, ak_frac, rw_gap, rw_gap23, man_model, man_v2, man_past)

# ---------- public bodies (Dec 11, on Liam's "yes"): fragments for on-the-record's page(), written to out/pub/ ----------
PUB = os.path.join(OUT, 'pub'); os.makedirs(PUB, exist_ok=True)
CORR = ('<div class="draft"><b>Correction, Dec. 14, 2026.</b> The wildfire page said ' + str(al_silent6) + ' of the West\'s 69 town fires had no fire alert within six hours of the report and ' + str(al_none72) + ' none within three days, with GOES first by a median ' + f'{al_ag:.1f}' + ' hours on ' + str(al_agn) + ' fires. Those counts read only the alert\'s words. Counting the fire-warning and evacuation codes as well, ' + str(alc_silent) + ' had none within six hours and ' + str(alc_none72) + ' none within three days, and GOES was first by a median ' + f'{alc_ag:.2f}' + ' hours on ' + str(alc_agn) + ' fires. The page now gives the code count first.</div>'
        '<div class="draft"><b>Correction, Dec. 11, 2026.</b> The lower-48 forecast figure first published here today (' + f'{l48_half[0]*100:.0f}' + '% of fires inside the band, band ×' + f'{w_l48:.0f}'
        + ') came from a version that uses the day\'s weather as measured afterward, which a forecast made at the satellite look would not have. From what is known at the look alone &#8212; the fire\'s size, the hour, and the time to the next pass &#8212; '
        + f'{l48_ref[0]*100:.0f}' + '% of fires land inside, in a band ×' + f'{w_ref:.0f}' + ' wide. The page now leads with that figure and gives the other beside it. Also corrected: the wildfire page said most of the town fires GOES had not flagged at six hours were under clear sky. Of those ' + str(tc_missed) + ', ' + str(tc_clear) + ' were under clear sky and ' + str(tc_cloud) + ' under cloud; counting the comparison fires too, ' + str(gc_cl) + ' of ' + str(gc_n) + ' were under clear sky.</div>')
# Dec 22 2026: what the build found. DATED: if this goes up on another day, change the day here (three places in the two notices).
_lv22 = subprocess.run(['git', '-C', OTR, 'show', '24a7731:replays_pages/forecast.body.html'], capture_output=True, text=True, check=True).stdout
_l22 = re.search(r'It was a version behind: .*? later runs \((.*?)\) were missing', _lv22)[1].split(', '); _grown = [b for b in _l22 if b not in after]; assert set(after) < set(_l22) and _grown
_n22 = 148; assert str(_n22) in _lv22 and len(rows14) == 134      # as last published; on Dec 14
CORR_F22 = ('<div class="draft"><b>Correction, Dec. 22, 2026.</b> The passage on the forecast band said nothing tried has narrowed it. That is so over half a day; over a day a quantile forest does '
            f'(×{zoo_wp:.0f} instead of ×{zoo_w0:.0f}), as the page said further on. The passage on the next day\'s gust said its lead held once the percentiles were fixed. That was {nx_c} against {nx_f} on {nx_n} town-fire starts. A test filed Dec. 22 fixed them the same way on all {nx9_n} starts of 2021–24 '
            f'whose fires destroyed ten or more structures: {nx9_g} against {nx9_f}, where it had read {nxu_g} against {nxu_f} before they were fixed. Not a clear difference. The passage on sensors in the West gave past fire starts and the federal map one test each against chance; '
            'two tests of one against the other now follow it, and only one of them finds a difference. '
            f'A notice below dated Dec. 14 had been growing as tests were filed: as last published it named {WORD[len(_l22)]} runs as missing on that day and gave the list as {_n22}, where on Dec. 14 it named {WORD[len(after)]} and gave {len(rows14)}. It is back to what it said then.</div>')
CORR_M22 = ('<div class="draft"><b>Correction, Dec. 22, 2026.</b> Two notices below dated Dec. 14 had been changing as tests were filed after that day. As last published, the first said twenty-four runs had been missing and the ledger listed 148; on Dec. 14 it said ten and 134. The second gave 85 of 132 and 143 of 238; on Dec. 14 it gave 72 of 110 and 130 of 216. '
            'Both are back to what they said then. The current counts are in the text.</div>')
# the evening's notice on each page; DATED like the two above: if this goes up on another day, change the day in both
CORR_F22E = ('<div class="draft"><b>Correction, Dec. 22, 2026, evening.</b> The passage on sensors in the West gave two tests of past fire starts against the federal map. In one past starts led; in the other the two were about level. '
             f'A third test, read the same day, went to the map: on {nh_n:,} large fires outside California that match no loss report, its sites were near {nh_m} and past starts\' near {nh_p}. The three used different fires. '
             'The passage now gives all three. The Replays page gave only past starts\' count for the West and now gives both.</div>')
CORR_M22E = (f'<div class="draft"><b>Correction, Dec. 22, 2026, evening.</b> The wildfire row said how many of the West\'s 69 town fires sensors sited on past fire starts would have watched ({sw["STARTS"][1]}) and left out the federal map\'s count ({sw["MAP"][1]}). '
             f'It now gives both, and a test read the same day that went to the map: on {nh_n:,} large fires outside California that match no loss report, the map\'s sites were near {nh_m} and past starts\' near {nh_p}. How many sites each took to cover half the blind hours is on the forecast page.</div>')
# Dec 23 2026: from the audit of the live pages (plan/cold65/audit-wf/AUDIT.md). DATED: if this goes up on another day, change the day in both and on the map page
CORR_F23 = ('<div class="draft"><b>Correction, Dec. 23, 2026.</b> From a check of this page against its own records. '
            f'It gave 9.3 hours as the median wait abroad from report to the first VIIRS look. That counted Lahaina, in Hawaii, twice; the seven fires abroad have a median of {vi7_med:.1f} hours. They were looked up one by one and are not a sample, so the page now gives the range. The chart also gave Lahaina\'s morning fire 18.8 hours, which is the pass that saw the afternoon fire. '
            f'It named Eaton, Palisades and Mountain as the recent California fires that had a federal alert, all within the hour. Park, Airport and Borel had one too, after {al_late["Park"]}, {al_late["Airport"]} and {al_borel} hours. '
            f'It said the town fires came in autumns, not in the usual peak. Of the 62, {st_jja} started in June to August and {st_aut} on or after Sept. 22. '
            f'It said GOES flagged {go_before} fires before anyone reported them; that is before the recorded discovery time, which for some was logged late. '
            f'It called the growth powers ceilings. They are floors, so {2 ** (1 / sc_h):.0f} times as many looks is a high figure, not a low one. '
            f'It set {gj_run} runs against {gj_ahead} jumps and left out the {gj_un2} patches where the satellite could not tell. '
            f'It said most town fires start at the town; the record says that on {hc_first} of {hc_n} fires the first flag was within a pixel of a structure that burned. '
            f'It said seven fires escaped every way of placing sensors in the West; {WORD.get(esc_n, esc_n)} did. '
            'It said every test had its bar set before the run; a few early ones and the case tables did not. The rest are smaller: which cameras, which years, what counts as a town fire.</div>')
CORR_M23 = ('<div class="draft"><b>Correction, Dec. 23, 2026.</b> The wildfire row gave 9.3 hours as the median wait abroad from report to the first VIIRS look. That counted Lahaina, in Hawaii, twice; '
            f'the seven fires abroad have a median of {vi7_med:.1f} hours, and the row now gives the range. It said today\'s fire cameras see {cam_seen} of 44 town-fire origins; that is a line of sight to a 100 m smoke column, from the cameras listed on Dec. 11, 2026. It said the replay plays fires of 2021–25; it plays 2015 to Nov. 18, 2026. The manatee entry said the dots show what the necropsy found; they show the state\'s cause of death, and many carcasses were never fully necropsied. The manatee row gave past deaths beside one of its two tests and left a third test out; all three are now there, each beside past deaths. The polar bear row said there is no record of deaths by place; there is one of human-caused deaths, by subpopulation. The <a href="polar-bear/">polar bear</a> and <a href="manatees/">manatee</a> replays carry their own corrections.</div>')
# Dec 23 2026, the second of that day: fires counted twice (plan/cold65/double-cold, window-doubles, agency-rows, doubles-page). DATED like the ones above
_dbl = 'Norrbom 2017 carried the Atlas Fire\'s 783 buildings, and Glade 2020 carried 446, the last total for the whole August Complex, where the Doe Fire\'s row already carries an earlier one, 392'; assert all(s in PLANF('double-count/REPORT.md') for s in ('**Norrbom 783 / Atlas 125**', '**Glade 446 / Doe 392**', 'Hopkins 871 / Doe 392')) and '881 (Oct 9)' in PLANF('wf-last/COLD-CHECK.md')
CORR_F23D = ('<div class="draft"><b>Correction, Dec. 23, 2026.</b> Some fires were counted twice. '
             f'Among the {s10_n} fire starts, {_dbl}. Both are out, leaving {nS} starts. Glade was also on the list of 62 town fires, which leaves {nT}; Norrbom was not on it. '
             f'In the list behind the satellite, alert, sensor and camera counts, three complexes stood beside fires they include: Southern LNU (Atlas), Wind (Cascade) and August (Doe). They are out, leaving {nW} town fires in the West and {nC} in California, not 69 and 44. Most counts move by one to three. '
             f'One moves far: half of California\'s blind hours would take about {c_half} sites placed by the federal map, not about {hn}, and anywhere from {c_lo} to {c_hi} fits these fires. '
             f'Three results can no longer be read the way they were. Whether satellites first see town fires sooner than other large fires: the comparison fires held doubles too, four complexes beside their own fires and two fires of the Mendocino Complex, which did destroy buildings. With the complexes out, town fires were seen about {-cb["D"]:.1f} hours sooner; with their fires out instead, the difference is not clear. '
             f'Whether cloud marks the fires GOES missed as strongly as the test asked: the gap is {100*cc["gap"]:.0f} points with the complexes out and {100*cco["gap"]:.0f} with their fires out, and the bar was 20. '
             f'And whether town fires show about twice the detections of other large fires when first seen: the count is the same, but its range now reaches no difference. '
             'Two rows still carry a total for the whole August Complex, from different days: Doe, 392, and Hopkins (Elkhorn in the second list), 871. No report showed more than 881 for the complex, so some loss is still on both rows. No report splits it between them, and both stay in the counts. '
             f'The gust ranking and the Red Flag Warnings were also compared at some wrong start points. For two of the {nS} the fire record held a different fire of the same name; for three more its point was 22 to 142 kilometers from the agencies\' own. At the agencies\' points the warnings held {ag_w} and the ranking {ag_g}, where the record\'s own points give {cs_["warn"]:.0f} and {cs_["gust"]:.0f}; the warning still holds more. '
             'The text now gives the new counts. Older notices and the test list keep the numbers they were run with.</div>')
# The burn-scar and first-look update (x-wf-scar-page, x-wf-scar-fix3). The day it goes up is set by plan/cold65/wf-scars/publish.sh, here and in wildfire-atlas src/build_bundle.py; not by hand.
SCAR_DAY = 'Dec. 24, 2026'
CORR_F24 = (f'<div class="draft"><b>Correction, {SCAR_DAY}.</b> '
            f'The table under the chart of first satellite looks gave {cb["med"][0]:.2f} hours as the median wait for the VIIRS satellites on {nG} town fires. That is the median for all {nW}; for the {nG} that could also be timed on the GOES satellites it is {vi_med_g:.2f}, and the table now gives that.</div>')
# The count of past burns on the corrected file (x-wf-map-scars). The day is set by plan/cold65/wf-map-scars/publish.sh; not by hand.
COUNT_DAY = 'Dec. 24, 2026'
CORR_CT = (f'<div class="draft"><b>Correction, {COUNT_DAY}.</b> The file of burned land behind the fair test of the federal map lacked {ct_nf} fires of 2020 to 2024 in the eleven western states, about {ct_ac / 1e6:.1f} million acres. '
           'They are now in, from Monitoring Trends in Burn Severity, the record kept by the USGS and the USDA Forest Service, and the same program was run again. '
           f'The federal map scores {ctn["map"]:.3f} against {ctn["count"]:.3f} for a plain count of past burns; this page gave {cto["map"]:.3f} and {cto["count"]:.3f}. The gap is {ctn["gap"]:.3f} (95% interval {ctn["lo"]:.3f} to {ctn["hi"]:.3f}), not {cto["gap"]:.3f} ({cto["lo"]:.3f} to {cto["hi"]:.3f}), and over the 41 km square {ctn["wide"]:.3f}, not {cto["wide"]:.3f}. '
           f'The map\'s top tenth burned at {ctn["top"]} of its stated rate, not {cto["top"]}. The chart of tenths and its table are drawn again. '
           'This was a registered test. Its result, that the map beats the count, does not change, and the test list keeps it as filed.</div>')
CORR_CTM = (f'<div class="draft"><b>Correction, {COUNT_DAY}.</b> The wildfire row\'s score for the federal map rested on a file of burned land that lacked {ct_nf} fires of 2020 to 2024 in the eleven western states. With them in, from Monitoring Trends in Burn Severity (USGS and USDA Forest Service), '
            f'the map scores {ctn["map"]:.3f} against {ctn["count"]:.3f} for a count of past burns, not {cto["map"]:.3f} and {cto["count"]:.3f}, and its top tenth burned at {ctn["top"]} of its stated rate, not {cto["top"]}. '
            'The registered result, that the map beats the count, does not change. The details are on the <a href="wildfire/forecast/">forecast page</a>.</div>')
# The starts with no warning (x-wf-nowarning; counted again from the warnings' own outlines in plan/cold65/wf-nowarning/RECOUNT.txt). The day is set by that folder's publish.sh; not by hand.
NOWARN_DAY = 'Dec. 25, 2026'
_nw = nS - round(cs_['warn']); assert (nS, _nw) == (238, 129) and _nw > nS / 2 and f"of {nS}: {nS - _nw} warned, {_nw} not | differ from the stored flag 0" in PLANF('wf-nowarning/RECOUNT.txt')
CORR_NW = (f'<div class="draft"><b>Correction, {NOWARN_DAY}.</b> The passage on gusts at every start said the Red Flag Warnings held {nS - _nw} of the {nS} starts and did not say that the other {_nw} had no warning in effect at any hour of that day. '
           'It now does, and it says that no warning does not mean no fire. No count changes.</div>')
CORR_LIVE = '<div class="draft"><b>Correction, Dec. 24, 2026.</b> The forecast quoted as an example gave its areas about 2.5 times too small. Each cell is 0.81 hectares, or 2 acres; the page had taken it as 0.81 acres. The forecast said 108 to 3,117 acres, not 44 to 1,261, and the fire added 3,591, not 1,453. The cell counts, the distances and the scores do not change. The Dec. 23 notice on fires counted twice said no report showed more than 881 buildings lost in the August Complex. That is the most in the federal incident reports used here; CAL FIRE\'s list of the largest fires gives 935. No count here changes. The alert counts leave out fire warnings given only in the text sent to phones. With that text read too, 44 of the 66 town fires had no alert within six hours, not 46, and GOES was first by a median 2.5 hours, not 3.45. Both are now given. The page also left out limits it now states: what the count of past burns covers, that a year held out is scored on a fit that includes later years, the ranges on old scars, and that sites placed on past fires of 100 acres or more did better than past starts on the large fires.</div>'
CORR_LIVEM = '<div class="draft"><b>Correction, Dec. 24, 2026.</b> The wildfire row now gives the public alert counts with the text sent to phones read too: 44 of 66 with none within six hours, and GOES first by a median 2.5 hours. This page said every rung is a test whose bar was written before the run. Most are; a few early wildfire tests and the case tables are not.</div>'
CORR_M23D = ('<div class="draft"><b>Correction, Dec. 23, 2026.</b> The wildfire row counted some fires twice, once alone and once inside a complex of fires. '
             f'With the doubles out there are {nW} town fires in the West and {nC} in California, not 69 and 44, and {nT} on the list behind the ground-day ranking, not 62. '
             f'Alerts: none within six hours for {ca_["words6"]} by the words and {ca_["codes6"]} with the codes, not {al_silent6} and {alc_silent}. Sensors: 50 sites on the federal map would have watched {100*sW["CA"]["MAP"]/nC:.0f}% of California\'s, not {100*sen["MAP"][0]:.0f}%; in the West, 350 sites on past starts {w_ps} and on the map {w_mp}, not {sw["STARTS"][1]} and {sw["MAP"][1]}. '
             f'Cameras: a line of sight over {sC["seen"]} of {nC}, not {cam_seen} of 44. GOES: half within {cg["town"]["med_min"]:.0f} minutes, not {go_med_min:.0f}, and {100*cg["town"]["share"]:.0f}% unflagged at six hours, not {100*go_blind:.0f}%. '
             f'The number of sites for half of California\'s blind hours moves furthest, from about {hn} to about {c_half}, with anywhere from {c_lo} to {c_hi} fitting. Three comparisons between groups of fires can no longer be read the way they were. The details are on the <a href="wildfire/forecast/">forecast page</a>.</div>')
STYLE = f'<style>{EXTRA}</style>'
BYL = '<p class="byline">By <a href="https://liamfreaney.com/" rel="author">Liam Freaney</a></p>'
# branch site-five (Dec 24 2026, from the design audit): on the Replays index the headline comes first. Under the byline: who made what (the
# paragraph that closed the page, moved, not reworded), then one dated line with the correction that changed a headline figure, linked to the list.
# Every notice stands open at the foot, as written. MADE must match the last paragraph of A word for word; the line's wording is Claude's - Liam's to change.
MADE = ('<p class="byline">The frame — replay as the floor, and the question of what would see harm sooner — is Liam Freaney\'s. The five-rung decomposition and this wording are Claude\'s; '
        'the tests were registered and run by Claude sessions and are listed in the ledgers.</p>')
def pub_method(list_html):
    a = A.replace(f'<a href="{SITE}/replays/wildfire/">Wildfire</a>', '<a href="wildfire/forecast/">Wildfire</a>')
    a = a.replace(f'<a href="{SITE}/replays/right-whale/">Right whale</a>', '<a href="right-whale/">Right whale</a>')
    a = a.replace('<p class="dateline">Replays · method</p>', '<div class="dateline">REPLAYS · DEC. 11, 2026</div>')
    notices = CORR_CTM + CORR_LIVEM + CORR_M23D + CORR_M23 + CORR_M22E + CORR_M22 + CORR_RW22 + CORR_M21 + CORR_M + CORR      # a new notice goes in front, as before
    ds = re.findall(r'<div class="draft"><b>Correction, ((?:Dec|Jan|Feb)\. \d+, \d{4})', notices); n = len(ds); assert n == notices.count('<div class="draft">') > 1 and n in WORD, n
    span = f'{ds[-1][:-6]} to {ds[0]}' if ds[-1][-4:] == ds[0][-4:] else f'{ds[-1]} to {ds[0]}'      # oldest to newest; the notices stand newest first
    assert 'It is ' + f'{rw_sk} of {rw_sn} ({rw_strike_pct}%)' in CORR_RW22 and 'Three of the eight were humpback whales' in CORR_M21 and 'not a clear difference' in CORR_RW22
    line = ('<p class="corr" style="border-left:3px solid var(--record);padding-left:10px;font:14px/1.45 \'Public Sans\',system-ui,sans-serif"><b>Corrected ' + RW_DAY + '.</b> '
            f'This page said 88% of right whale strikes fell in the lethal field\'s top 5%. Three of the eight whales counted were humpbacks. It is {rw_sk} of {rw_sn} ({rw_strike_pct}%), '
            f'which is not a clear difference from chance. <a href="#corrections">All {WORD[n]} corrections, {span}, in full</a>.</p>')
    assert a.count(MADE) == 1 and a.rstrip().endswith(MADE)
    a = a.replace('\n' + MADE, '', 1)
    a = a.replace('</p>\n<h2>The ladder</h2>', '</p>\n' + BYL + '\n' + MADE + '\n' + line + '\n<h2>The ladder</h2>', 1)
    a = a.replace('<h2>How every number here was made</h2>', '<h2>The replays</h2>\n' + list_html + '\n<h2>How every number here was made</h2>', 1)
    assert a.count('wildfire/forecast/') == 2 and a.count(BYL) == 1 and '<h2>The replays</h2>' in a and a.count(MADE) == 1
    foot = '<section class="corr" id="corrections"><h2>Corrections</h2><p>Every correction to this page, in full, newest first.</p>' + notices + '</section>'
    return '<main>' + STYLE + a + foot + '</main>' + TIPJS
b = B.replace('<p class="dateline">Replays · wildfire</p>', '<div class="dateline">REPLAYS · WILDFIRE · DEC. 11, 2026</div>')
b = b.replace('</p>\n<h2>The five rungs, for wildfire</h2>', '</p>\n' + BYL + '\n<h2>The five rungs, for wildfire</h2>', 1)
old = '<p class="cite">The replay map and the rest of the current page follow this top, unchanged.</p>'
assert old in b
b = b.replace(old, '<p><a href="../"><b>Open the replay map</b></a> — California\'s fires over the federal map, the spark test, and the findings. '
                   'How the tests are run: <a href="../../">Replays</a>.</p>')
assert BYL in b
def fold_corr(h):
    """Dec 22 2026 (Liam's yes): a stack of correction notices opens as one dated line at the top; every notice stays, in full, inside it."""
    ds = re.findall(r'<div class="draft"><b>Correction, ([A-Z][a-z]+\.?) (\d+), (\d{4})(?:, evening)?\.</b>.*?</div>', h, re.S); assert len(ds) == h.count('<div class="draft">') > 1, ds
    mon = 'Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split(); by = {}      # by year and month: "Dec. 11 and 23, 2026, and Jan. 4, 2027"
    for m, d, y in ds: by.setdefault((int(y), mon.index(m)), set()).add(int(d))
    def days(u): u = [str(x) for x in sorted(u)]; return ', '.join(u[:-1]) + (' and ' if len(u) > 1 else '') + u[-1]
    parts = [f'{mon[m]} {days(u)}, {y}' for (y, m), u in sorted(by.items())]; when = parts[0] if len(parts) == 1 else ', '.join(parts[:-1]) + ', and ' + parts[-1]
    return ('<details class="draft corr"><summary style="cursor:pointer"><b>Corrected ' + when + f'</b> ({len(ds)} notices). See what changed.</summary>' + h + '</details>')


open(os.path.join(PUB, 'forecast.body.html'), 'w').write('<main>' + STYLE + fold_corr(CORR_NW + CORR_CT + CORR_LIVE + CORR_F24 + CORR_F23D + CORR_F23 + CORR_F22E + CORR_F22 + CORR_F21 + CORR_D20 + CORR_FC + CORR) + b + '</main>' + TIPJS)
import subprocess
# Dec 22 2026: this checkout's replays.py on this checkout's pages (was origin/main's, whose guard read the main folder's pages and stopped whenever that folder was behind)
_rp = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'replays.py'); src = open(_rp).read().split('right_whale_guard(__import__')[0]      # the page list only: the guard runs in build.py, on the body written from this
ns = {'__file__': _rp}; exec(src.split('def render')[0], ns)
items = ['<li style="margin-bottom:14px"><a href="wildfire/forecast/"><b>Wildfire: from replay to forecast</b></a><br>The fair test of the federal map, the forecast and its score, and the hours a fire goes unseen, with every test listed.</li>']
items += [f'<li style="margin-bottom:14px"><a href="{slug}/"><b>{e(t)}</b></a><br>{e(l)}</li>' for slug, t, l in ns['PAGES']]
assert len(ns['PAGES']) == 5
open(os.path.join(PUB, 'method.body.html'), 'w').write(pub_method('<ul>' + ''.join(items) + '</ul>'))
print('pub ok')
