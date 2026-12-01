# -- coding: utf-8 --
"""
Sweep the RX combiner tail currents (icurr, qcurr: 0...3) at a fixed I/Q and capture S21 gain/phase from the VNA:
  1) S21 vs freq at a fixed Av for each (icurr, qcurr)   -> csv
  2) Av sweep at a fixed I/Q for each (icurr, qcurr)     -> xlsx (summary sheet + one sheet per combo)
Both are plotted at the end of the test.
"""
chip_name = 'chip_55'   # DUT label, prefixed to the file name
version = 'v2'
vdd = '2p7'     # supply voltage, label for the file name only
temp = '85C'    # temperature, label for the file name only
ant_sel = 0xF   # RX0: 0x1, RX1: 0x2, RX2: 0x4, RX3: 0x8
i_code, q_code = 204, -204   # (I, Q) codes, -255...255
av = 2047                 # RX gain code for the S21 vs freq sweep
av_max = 2047             # Av sweep: from av_max down to 0
av_step = 16              # step while av > av_switch
av_switch = 32
av_fine_step = 1          # step once av <= av_switch
av_codes = []
_av = av_max
while _av >= 0:
    av_codes.append(_av)
    _av -= av_step if _av > av_switch else av_fine_step
icurr_list = [0, 1, 2, 3]
qcurr_list = [0, 1, 2, 3]

f_min, f_max, f_step = 7, 13, 0.25
f_disp = 11.5   # GHz printed

d1 = 0.1   # delay after setting bias
d2 = 0.2   # delay after clearing averaging

import sys
sys.path.append('../../include')

from instruments import instruments
from ORION_8G_12G import *
from ORION_8G_12G_lut import *
from ORION_8G_12G_hal import *
from SPI import *
import numpy as np
import csv
import os
import time
import datetime
import pandas as pd
import matplotlib.pyplot as plt

freq_pts = int((f_max-f_min)/f_step)+1
freqs = f_min + f_step*np.arange(freq_pts)
fi = int(round((f_disp-f_min)/f_step))

instruments = instruments(required_instruments=['vna'])
instruments.vna.init()
instruments.vna.cfg(1, 'S21_GAIN')
instruments.vna.cfg(2, 'S21_PHASE')
instruments.vna.cfg_freq(start=f_min*1e9, stop=f_max*1e9, step=f_step*1e9)
instruments.vna.cfg_pwr(pwr=-40)
instruments.vna.write(":SENS:AVER:STAT ON")
instruments.vna.write(":SENS:AVER:COUN 128")

spi = SPI()
orion_csr = ORION_8G_12G(spi)
orion_lut = ORION_8G_12G_lut(spi)
orion_hal = ORION_8G_12G_hal(orion_csr, orion_lut, spi, version)

orion_hal.set_tr_mode('INT_TR')
orion_hal.set_trx_mode(0)
orion_hal.init_rx('NOM')   # sets up the RX path; icurr/qcurr are overridden by set_rx_bias in the sweep
orion_hal.set_tr_mask(rx_mask=ant_sel)
orion_hal.set_freq('9G')
orion_hal.cfg_stg2_load('REG')
orion_hal.enable_rx_correction(1)
orion_hal.en_data_path(1)

def iq_code(v):
    return 256 - v if v < 0 else v   # bit 8 = sign, low 8 bits = magnitude

os.makedirs('./logs', exist_ok=True)
stamp = f'{datetime.datetime.now():%Y-%m-%d_%H-%M-%S}'
base = f'./logs/{chip_name}__rx_bias_char__{version}__ant_sel_{ant_sel}__vdd_{vdd}__temp_{temp}__iq_[{i_code},{q_code}]'
csv_path = f'{base}__av_{av}__{stamp}.csv'
xlsx_path = f'{base}__av_sweep_[{av_max},{av_step},{av_switch},{av_fine_step},0]__{stamp}.xlsx'
combos = [(ic, qc) for ic in icurr_list for qc in qcurr_list]

def measure():
    instruments.vna.write(":SENS:AVER:CLE")
    time.sleep(d2)
    gain = np.array(instruments.vna.query(':CALC:MEAS1:DATA:FDATA?').strip().split(","), dtype=float)
    phase = np.array(instruments.vna.query(':CALC:MEAS2:DATA:FDATA?').strip().split(","), dtype=float)
    return gain, phase

freq_cols = [f'Gain dB {fr:g}GHz' for fr in freqs] + [f'Phase deg {fr:g}GHz' for fr in freqs]

# ---- 1) S21 vs freq at fixed Av, all (icurr, qcurr) ----
orion_hal.set_iq_val(iq_code(i_code), iq_code(q_code), av, ant_sel)
orion_hal.stg2_load()
spec = {}   # (icurr, qcurr) -> (gain, phase)
with open(csv_path, 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['icurr', 'qcurr'] + freq_cols)
    for n, (icurr, qcurr) in enumerate(combos, 1):
        orion_hal.set_rx_bias(icurr, qcurr, ant_sel=ant_sel)
        time.sleep(d1)
        gain, phase = measure()
        spec[(icurr, qcurr)] = (gain, phase)
        w.writerow([icurr, qcurr] + gain.tolist() + phase.tolist())
        fh.flush()
        print(f'[freq sweep {n}/{len(combos)}] icurr = {icurr}, qcurr = {qcurr}  ||  Gain @ {f_disp} GHz = {gain[fi]:7.2f} dB  |  Phase = {phase[fi]:8.2f} deg')
print(f'Data saved to {csv_path}')

# ---- 2) Av sweep at fixed I/Q, all (icurr, qcurr) ----
av_data = {}   # (icurr, qcurr) -> DataFrame
start = time.time()
for n, (icurr, qcurr) in enumerate(combos, 1):
    orion_hal.set_rx_bias(icurr, qcurr, ant_sel=ant_sel)
    rows = []
    for k, a in enumerate(av_codes, 1):
        orion_hal.set_iq_val(iq_code(i_code), iq_code(q_code), a, ant_sel)
        orion_hal.stg2_load()
        time.sleep(d1)
        gain, phase = measure()
        rows.append([a] + gain.tolist() + phase.tolist())
        print(f'\r[Av sweep {n}/{len(combos)}] icurr = {icurr}, qcurr = {qcurr}  Av = {a:4d}  ({k}/{len(av_codes)})  Gain @ {f_disp} GHz = {gain[fi]:7.2f} dB  |  Phase = {phase[fi]:8.2f} deg', end='', flush=True)
    print()
    av_data[(icurr, qcurr)] = pd.DataFrame(rows, columns=['Av'] + freq_cols)
    elapsed = time.time() - start
    print(f'  elapsed {datetime.timedelta(seconds=round(elapsed))}, ETA {datetime.timedelta(seconds=round(elapsed / n * (len(combos) - n)))}')

gcol, pcol = f'Gain dB {freqs[fi]:g}GHz', f'Phase deg {freqs[fi]:g}GHz'
summary = pd.concat([df[['Av', gcol, pcol]].rename(columns={gcol: f'Gain dB {f_disp:g}GHz', pcol: f'Phase deg {f_disp:g}GHz'}).assign(icurr=ic, qcurr=qc)
                     for (ic, qc), df in av_data.items()])
summary = summary[['icurr', 'qcurr'] + [c for c in summary.columns if c not in ('icurr', 'qcurr')]]
with pd.ExcelWriter(xlsx_path) as xw:
    summary.to_excel(xw, sheet_name='summary', index=False)
    for (ic, qc), df in av_data.items():
        df.to_excel(xw, sheet_name=f'I{ic}_Q{qc}', index=False)
print(f'Av sweep saved to {xlsx_path}')

instruments.vna.write(":OUTP OFF")
spi.close()

# ---- plots ----
cmap = plt.get_cmap('viridis')
styles = ['-', '--', '-.', ':']
def sty(ic, qc):
    return dict(color=cmap(ic / 3), ls=styles[qc], label=f'I={ic} Q={qc}')

fig, axs = plt.subplots(1, 2, figsize=(14, 5.5), sharex=True)
for (ic, qc), (gain, phase) in spec.items():
    axs[0].plot(freqs, gain, **sty(ic, qc))
    axs[1].plot(freqs, phase, **sty(ic, qc))
axs[0].set_ylabel('S21 gain (dB)'); axs[1].set_ylabel('S21 phase (deg)')
axs[0].legend(ncol=2, fontsize=7)
for ax in axs:
    ax.set_xlabel('Frequency (GHz)'); ax.grid(alpha=.3)
fig.suptitle(f'S21 vs freq, Av = {av}, I/Q = ({i_code},{q_code}), ant_sel = {ant_sel}', fontsize=9)
fig.tight_layout()
fig.savefig(f'{base}__s21_vs_freq__{stamp}.png', dpi=130)

fig, axs = plt.subplots(1, 2, figsize=(14, 5.5), sharex=True)
for (ic, qc), df in av_data.items():
    axs[0].plot(df['Av'], df[gcol], **sty(ic, qc))
    axs[1].plot(df['Av'], df[pcol], **sty(ic, qc))
axs[0].set_ylabel(f'S21 gain @ {f_disp:g} GHz (dB)'); axs[1].set_ylabel(f'S21 phase @ {f_disp:g} GHz (deg)')
axs[0].legend(ncol=2, fontsize=7)
for ax in axs:
    ax.set_xlabel('Av code'); ax.grid(alpha=.3)
fig.suptitle(f'Av sweep, I/Q = ({i_code},{q_code}), ant_sel = {ant_sel}', fontsize=9)
fig.tight_layout()
fig.savefig(f'{base}__av_sweep__{stamp}.png', dpi=130)
print('Plots saved to ./logs')
plt.show()
