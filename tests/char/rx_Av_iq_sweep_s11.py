# -- coding: utf-8 --
chip_name = 'x052'   # DUT label, prefixed to the file name
version = 'v2'
temp_c = 25   # DUT temperature in C, written into the file name as temp_25C
bias_mode = 'curr'     # 'preset': orion_hal.init_rx(bias), 'curr': orion_hal.set_rx_bias(i_curr, q_curr) only (no init_rx)
bias = 'NOM'    # preset mode: RX bias 'NOM' or 'LOW'
i_curr_lut1 = 3      # curr mode: RX combiner I tail current for the 1st LUT (9G), 2-bit (0...3)
q_curr_lut1 = 3      # curr mode: RX combiner Q tail current for the 1st LUT (9G), 2-bit (0...3)
i_curr_lut2 = 0      # curr mode: I tail current applied together with the 2nd LUT (11G) switch; same as lut1 = no change
q_curr_lut2 = 1      # curr mode: Q tail current applied together with the 2nd LUT (11G) switch; same as lut1 = no change
ant_sel = 0x1 # RX0: 0x1, RX1: 0x2, RX2: 0x4, RX3: 0x8
ant_sel_all = False   # True: hardware calls always get 0xF and ant_sel is only used for the file name; False: ant_sel is applied to the hardware

f_min, f_max, f_step = 7, 13, 0.25
f_mark = 9.5   # GHz: marker and printed values
show_rms = 1   # 1: print rms along with sd in the error stats, 0: sd only
sweep = 'both_gain'   # 'phase' (p_idx p_start...p_stop), 'gain' (g_idx 0...63), 'both_ph' (gain outer loop, phase inner loop) or 'both_gain' (phase outer loop, gain sweep inner loop)
g_start, g_stop, g_step = 0, 63, 10  # gain code range (inclusive) and step, used when sweep is 'gain', 'both_ph' or 'both_gain'
g_fixed = 0   # gain code held while sweep is 'phase'
p_start, p_stop, p_step = 4, 124, 15  # phase code range (inclusive, valid 4...124) and step, used when sweep is 'phase' or 'both_ph'; p_start is also the first phase of 'both_gain'
p_gain_step = 15   # 'both_gain': phase code step between the gain sweeps (121 states, 360/121 = 2.975 deg each, so 15 = 44.6 deg)
n_p_gain = 8       # 'both_gain': number of phases, p_idx = 4, 4 + p_gain_step, ... (8 x 45 deg covers the circle; p_idx 124 would repeat p_idx 4)
lut_switch = 10 # gain codes above this use the 2nd RX LUT (set_freq('11G'))
lut2_backoff_db = 4   # backoff of the 2nd LUT: after the switch the programmed gain index is reduced by backoff/0.5 steps

# gain_lut1 = r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_gain_lut__freq_9p5__algo_joint_max__iq_[264,464]__bias_nom__vdd_3p3__temp_25C.xlsx'   # RX gain LUT (phase correction codes = 0)
# gain_lut1 = r'C:\Users\silic\Github\orion_sdk\scripts/logs/chip_55__4ch__v2__rx_gain_lut__freq_9p5__algo_joint_max__iq_[204,-204]__bias_nom__vdd_2p7__temp_25C.xlsx'
gain_lut1 = r'C:\Users\silic\Github\orion_sdk\scripts\logs\chip_55__4ch__v2__rx_gain_lut__freq_9p5__algo_joint_max__iq_[248,4]__bias_nom__vdd_2p7__temp_25C__max_code_41.xlsx'   # RX gain LUT for the 1st LUT (9G)
# gain_lut2 = r'C:\Users\silic\Github\orion_sdk\scripts\logs\chip_55__4ch__v2__rx_gain_lut__freq_9p5__algo_joint_max__iq_[80,96]__bias_i0_q1__vdd_2p7__temp_25C.xlsx'
gain_lut2 = r'C:\Users\silic\Github\orion_sdk\scripts\logs\1ch__v1__rx_gain_lut__freq_9p5__algo_joint_max__iq_[16,204]__bias_i0_q1__vdd_2p7__temp_25C.xlsx'

ph_lut = 'switch'   # 'lut1', 'lut2', or 'switch' (switch LUTs at lut_switch gain code)
# ph_lut1 = r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_2047__bias_nom__vdd_3p3__temp_25C__chip_[51,52,53,54].xlsx'
ph_lut1 = r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_2047__bias_i3_q3__vdd_2p7__temp_25C__chip_51_55.xlsx'
# ph_lut1 = r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_2047__bias_i0_q1__vdd_2p7__temp_25C__bias_i0_q1__rotate_45.xlsx'
# ph_lut1 = r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_228__bias_nom__vdd_2p7__temp_25C__step_1__chip_55_ant_[1,2,4]__av_228.xlsx'
# ph_lut2 = r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_phase_lut__freq_9p5__gm_1__backoff_5__algo_joint_max__av_2047__bias_nom__vdd_3p3__temp_25C.xlsx'
# ph_lut2 = r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_phase_lut__freq_9p5__gm_1__backoff_5__algo_joint_max__av_2047__bias_nom__vdd_2p7__temp_25C__step_1.xlsx'
# ph_lut2 = r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_phase_lut__freq_9p5__gm_1__backoff_5__algo_joint_max__av_228__bias_nom__vdd_2p7__temp_25C__step_1__chip_55_ant_[1,2,4]__av_228.xlsx'
# ph_lut2 = r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_2047__bias_i0_q1__vdd_2p7__temp_25C__bias_i0_q1__rotate_45.xlsx'
ph_lut2 = r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_2047__bias_i0_q1__vdd_2p7__temp_25C__chip_51_52_55.xlsx'
d1 = 0.1
d2 = 0.2   # delay after clearing averaging
d_settle = 1.0   # s: before each phase code loop the first phase code is set and held this long, without a measurement

import sys
sys.path.append('../../include')

from instruments import instruments
from ORION_8G_12G import *
from ORION_8G_12G_lut import *
from ORION_8G_12G_hal import *
from SPI import *
import numpy as np
import csv
import datetime
import os
import time

instruments = instruments(required_instruments=['vna'])
instruments.vna.init(num_win=4)
instruments.vna.cfg(1, 'S21_GAIN')
instruments.vna.cfg(2, 'S21_PHASE')
instruments.vna.cfg(3, 'S11_GAIN')    # S11 magnitude (dB)
instruments.vna.cfg(4, 'S11_PHASE')   # S11 phase (deg)
instruments.vna.cfg_freq(start=f_min*1e9, stop=f_max*1e9, step=f_step*1e9)
instruments.vna.cfg_pwr(pwr=-40)
instruments.vna.add_marker(win_id=1, marker_id=1, val=f_mark*1e9)
instruments.vna.add_marker(win_id=2, marker_id=1, val=f_mark*1e9)
instruments.vna.add_marker(win_id=3, marker_id=1, val=f_mark*1e9)
instruments.vna.add_marker(win_id=4, marker_id=1, val=f_mark*1e9)
instruments.vna.write(":SENS:AVER:STAT ON")
instruments.vna.write(":SENS:AVER:COUN 128")

spi = SPI()
orion_csr = ORION_8G_12G(spi)
orion_lut = ORION_8G_12G_lut(spi)
orion_hal = ORION_8G_12G_hal(orion_csr, orion_lut, spi, version)

lut1, lut2 = {'lut1': (ph_lut1, ph_lut1),
             'lut2': (ph_lut2, ph_lut2),
             'switch': (ph_lut1, ph_lut2)}[ph_lut]   # phase LUTs for the 1st (9G) and 2nd (11G) RX LUT
# spi.cfg_logging(log_en=1)
orion_hal.init_lut_new(r'C:\Users\silic\Github\orion_sdk\scripts\logs\chip_55__4ch__v2__tx_gain_lut__freq_9p5__algo_joint_max__iq_[172,-180]__bias_max__pin_10__vdd_2p7__temp_25C.xlsx',
                           r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__tx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_2047__bias_max__pin_10__vdd_2p7__temp_25C__chip55__ant_0123.xlsx',
                           gain_lut1,
                           lut1,
                           gain_lut2,
                           lut2)
# spi.cfg_logging(log_en=0)
hw_ant_sel = 0xF if ant_sel_all else ant_sel   # value passed to every hardware call
ant_tag = f'all_{ant_sel}' if ant_sel_all else f'{ant_sel}'   # file name: all_1 = all RX on, ant_sel only labels the DUT channel

orion_hal.set_tr_mode('INT_TR')
orion_hal.set_trx_mode(0)
if bias_mode == 'preset':
    orion_hal.init_rx(bias)
    bias_tag = bias
else:
    orion_hal.set_rx_bias(i_curr_lut1, q_curr_lut1, hw_ant_sel)
    bias_tag = f'i{i_curr_lut1}_q{q_curr_lut1}'
    if ph_lut == 'switch' and (i_curr_lut2, q_curr_lut2) != (i_curr_lut1, q_curr_lut1):
        bias_tag += f'_lut2_i{i_curr_lut2}_q{q_curr_lut2}'
orion_hal.set_tr_mask(rx_mask=hw_ant_sel)
orion_hal.set_freq('9G')
orion_hal.cfg_stg2_load('REG')
orion_hal.enable_rx_correction(1)
orion_hal.en_data_path(1)
# orion_hal.dac_cfg(pa_sel=ant_sel, lna_sel=ant_sel, LNA0=19)

spi.cfg_logging(log_en=0)

orion_hal.set_lut_idx(4,0, hw_ant_sel)
orion_hal.stg2_load()
time.sleep(d1)
instruments.vna.write(":SENS:AVER:CLE")
time.sleep(d2)
instruments.vna.norm(win_id=2)

fi = int(round((f_mark-f_min)/f_step))
freqs = f_min + f_step*np.arange(int(round((f_max-f_min)/f_step)) + 1)   # GHz, one entry per VNA point
trace = lambda m: np.array(instruments.vna.query(f':CALC:MEAS{m}:DATA:FDATA?').strip().split(","), dtype=float)
step = 360/121   # deg per LUT state
wrap = lambda d: (d + 180) % 360 - 180

if sweep not in ('phase', 'gain', 'both_ph', 'both_gain'):
    raise SystemExit(f"sweep must be 'phase', 'gain', 'both_ph' or 'both_gain', got {sweep!r}")
if not 4 <= p_start <= p_stop <= 124 or p_step < 1:
    raise SystemExit(f'phase range must satisfy 4 <= p_start <= p_stop <= 124 and p_step >= 1, got {p_start}, {p_stop}, {p_step}')
if sweep == 'both_gain':
    p_step = p_gain_step
    p_idxs = range(p_start, p_start + p_gain_step*n_p_gain, p_gain_step)
    if p_idxs[-1] > 124:
        raise SystemExit(f"'both_gain': last phase code {p_idxs[-1]} > 124, lower p_start, p_gain_step or n_p_gain")
else:
    p_idxs = range(p_start, p_stop + 1, p_step) if sweep in ('phase', 'both_ph') else [4]
g_idxs = range(g_start, g_stop + 1, g_step) if sweep in ('gain', 'both_ph', 'both_gain') else [g_fixed if sweep == 'phase' else 0]

tag = lambda x: f'{x:g}'.replace('.', 'p')
g_tag = f'{g_idxs[0]}' if len(g_idxs) == 1 else f'{g_idxs[0]},{g_step},{g_idxs[-1]}'
p_tag = f'{p_idxs[0]}' if len(p_idxs) == 1 else f'{p_idxs[0]},{p_step},{p_idxs[-1]}'
os.makedirs('./logs', exist_ok=True)
csv_path = f'./logs/{chip_name}__rx_Av_iq_sweep_s11__{version}__temp_{tag(temp_c)}C__ant_sel_{ant_tag}__bias_{bias_tag}__sweep_{sweep}__g_[{g_tag}]__p_[{p_tag}]__freq_[{tag(f_min)},{tag(f_step)},{tag(f_max)}]__{datetime.datetime.now():%Y-%m-%d_%H-%M-%S}.csv'
csv_fh = open(csv_path, 'w', newline='')
csv_out = csv.writer(csv_fh)
csv_out.writerow(['Freq GHz', 'g_idx', 'p_idx', 'Gain dB', 'Phase deg', 'Gain err dB', 'Phase err deg', 'g_prog',
                  'S11 dB', 'S11 phase deg', 'S11 dB chg', 'S11 phase chg deg'])

rms = lambda e: f', rms = {np.sqrt(np.mean(np.square(e))):.2f}' if show_rms else ''
stats = lambda e: f'sd = {np.std(e):.2f}{rms(e)}'
gain_err, phase_err = [], []
s11_chg, s11_ph_chg = [], []   # S11 change relative to the reference state (gain idx 0, phase state 4)
# spi.dump_regs(start_addr=0, end_addr=255, path='./logs/reg_dump_before_switch.csv')
lut_state = {'lut': 1}   # RX LUT currently selected: 1 (9G) or 2 (11G)

def select_lut(g_idx):
    "select the RX LUT for gain code g_idx (2nd LUT above lut_switch) and return the gain index to program"
    if ph_lut == 'switch' and g_idx > lut_switch:   # switch to the 2nd LUT
        orion_hal.set_freq('11G')
        if bias_mode == 'curr':
            orion_hal.set_rx_bias(i_curr_lut2, q_curr_lut2, hw_ant_sel)
        lut_state['lut'] = 2
        # spi.dump_regs(start_addr=0, end_addr=255, path='./logs/reg_dump_after_switch.csv')
        return max(g_idx - int(round(lut2_backoff_db / 0.5)), 0)
    if lut_state['lut'] == 2:   # back to the 1st LUT: a 'both_gain' sweep restarts the gain codes for every phase
        orion_hal.set_freq('9G')
        if bias_mode == 'curr':
            orion_hal.set_rx_bias(i_curr_lut1, q_curr_lut1, hw_ant_sel)
        lut_state['lut'] = 1
    return g_idx

both_gain = sweep == 'both_gain'
outer_vals, inner_vals = (list(p_idxs), list(g_idxs)) if both_gain else (list(g_idxs), list(p_idxs))
for outer in outer_vals:
    n0 = len(gain_err)
    if both_gain:
        p_out = outer   # phase code held during this gain sweep
        g_prog = select_lut(g_idxs[0])   # gain index actually programmed
        orion_hal.set_lut_idx(p_out, g_prog, hw_ant_sel)   # settle on the first gain code at this phase, no measurement
    else:
        g_idx = outer
        g_prog = select_lut(g_idx)   # gain index actually programmed
        orion_hal.set_lut_idx(p_idxs[0], g_prog, hw_ant_sel)   # settle on the first phase code, no measurement
    orion_hal.stg2_load()
    time.sleep(d_settle)
    for k, inner in enumerate(inner_vals):
        if both_gain:
            g_idx, p_idx = inner, p_out
            g_prog = select_lut(g_idx)
        else:
            p_idx = inner
        orion_hal.set_lut_idx(p_idx, g_prog, hw_ant_sel)
        orion_hal.stg2_load()
        time.sleep(d1)
        instruments.vna.write(":SENS:AVER:CLE")
        time.sleep(d2)

        gain_t, phase_t, s11_t, s11_ph_t = (trace(m) for m in (1, 2, 3, 4))   # full traces, f_min...f_max
        if len(gain_t) != len(freqs):
            raise RuntimeError(f'VNA returned {len(gain_t)} points, expected {len(freqs)} ({f_min}...{f_max} GHz, step {f_step})')
        if (g_idx, p_idx) == (g_idxs[0], p_idxs[0]):
            ref_gain_t, ref_phase_t = gain_t, phase_t   # reference: first gain code, first phase code after normalization, per frequency
            ref_s11_t, ref_s11_ph_t = s11_t, s11_ph_t   # S11 is not normalized, so its reference is the first point
        if both_gain and k == 0:
            ref_gain_t, ref_phase_t = gain_t, phase_t   # 'both_gain': reference of each phase is its own first gain code
        elif not both_gain and p_idx == p_idxs[0] and sweep != 'gain':
            ref_phase_t = phase_t   # phase error is relative to the first phase code (p_start) of the same gain code; in a gain sweep it stays relative to the starting phase
        g_err_t = gain_t - ref_gain_t + (g_idx - g_idxs[0])*0.5
        ph_err_t = wrap(phase_t - ref_phase_t - (0 if both_gain else (p_idx-p_idxs[0])*step))
        s11_d_t = s11_t - ref_s11_t
        s11_ph_d_t = wrap(s11_ph_t - ref_s11_ph_t)
        csv_out.writerows([f'{freqs[k]:g}', g_idx, p_idx, gain_t[k], phase_t[k], g_err_t[k], ph_err_t[k], g_prog,
                           s11_t[k], s11_ph_t[k], s11_d_t[k], s11_ph_d_t[k]] for k in range(len(freqs)))
        csv_fh.flush()
        # console and the error stats are for the marker frequency f_mark
        gain, phase, s11, s11_ph = gain_t[fi], phase_t[fi], s11_t[fi], s11_ph_t[fi]
        g_err, ph_err, s11_d, s11_ph_d = g_err_t[fi], ph_err_t[fi], s11_d_t[fi], s11_ph_d_t[fi]
        gain_err.append(g_err)
        phase_err.append(ph_err)
        s11_chg.append(s11_d)
        s11_ph_chg.append(s11_ph_d)
        print(f'g_idx = {g_idx:2d} (prog {g_prog:2d})  p_idx = {p_idx:3d}  ||  Gain = {gain:7.2f} dB  |  Phase = {phase:8.2f} deg  ||  Gain err = {g_err:+6.2f} dB  |  Phase err = {ph_err:+7.2f} deg  ||  S11 = {s11:7.2f} dB ({s11_d:+6.2f})  |  S11 phase = {s11_ph:8.2f} deg ({s11_ph_d:+7.2f})')

    if both_gain:   # errors across the gain codes of this phase
        print(f'p_idx = {p_out:3d}  ||  this phase: phase {stats(phase_err[n0:])} deg, gain {stats(gain_err[n0:])} dB  |  up to this phase: phase {stats(phase_err)} deg, gain {stats(gain_err)} dB')
        print(f'p_idx = {p_out:3d}  ||  S11 change: mag {stats(s11_chg[n0:])} dB, phase {stats(s11_ph_chg[n0:])} deg')
    elif sweep != 'gain':   # in a gain sweep the errors are reported across the gain codes at the end
        this = ('this code: ' + f'phase {stats(phase_err[n0:])} deg, gain {stats(gain_err[n0:])} dB  |  ') if len(p_idxs) > 1 else ''
        print(f'g_idx = {g_idx:2d}  ||  {this}up to this code: phase {stats(phase_err)} deg, gain {stats(gain_err)} dB')
        print(f'g_idx = {g_idx:2d}  ||  S11 change: mag {stats(s11_chg[n0:])} dB, phase {stats(s11_ph_chg[n0:])} deg')

csv_fh.close()
gain_err, phase_err = np.array(gain_err), np.array(phase_err)
s11_chg, s11_ph_chg = np.array(s11_chg), np.array(s11_ph_chg)
print(f'\nPhase error: sd = {phase_err.std():.2f}{rms(phase_err)} deg')
print(f'Gain error:  sd = {gain_err.std():.2f}{rms(gain_err)} dB')
print(f'S11 mag change:   sd = {s11_chg.std():.2f}{rms(s11_chg)} dB, min {s11_chg.min():+.2f}, max {s11_chg.max():+.2f}')
print(f'S11 phase change: sd = {s11_ph_chg.std():.2f}{rms(s11_ph_chg)} deg, min {s11_ph_chg.min():+.2f}, max {s11_ph_chg.max():+.2f}')
print(f'Data saved to {csv_path}')

spi.close()

