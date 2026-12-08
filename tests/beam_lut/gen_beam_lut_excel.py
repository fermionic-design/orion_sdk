"""
Generate a Beam LUT Excel from common RX/TX phase and gain LUTs.

Beam code k (0..BEAM_LUT_DEPTH-1):
    target attenuation = (k * GAIN_STEP_DB)  dB below the first (max) gain code
    target phase       = (k * PHASE_STEP_DEG) deg

  * Gain : the gain-LUT entry whose measured 'Gain' (dB) is closest to
           Gain[0] - target attenuation is picked. If the target attenuation
           is beyond what the gain LUT covers, the sequence restarts from the
           starting gain code (attenuation 0 dB).
  * Phase: phase-LUT index = round(target_phase / (360 / N_phase)). The
           phase LUT covers 0..360 deg, so once the target reaches 360 deg the
           sequence restarts from the starting phase code (0 deg).

The same values are written for all NUM_CH channels.

Output 'Sheet1': one row per beam code, with the actual codes per channel
    Beam Code | RX0 Gain | RX0 Phase I | RX0 Phase Q | ... | TX0 Gain | TX0 Phase I | TX0 Phase Q | ...
Gain = Av (RX) / Gain Code (TX) from the gain LUT, Phase I/Q = I-Code/Q-Code from the phase LUT.
init_beam_lut_from_excel.py writes these codes directly into the beam LUT memory.
"""
import os
import sys
import math
from datetime import datetime
import numpy as np
import pandas as pd

# ------------------------------------------------------------------------------
# User inputs - point these to the common RX/TX phase and gain LUTs
# ------------------------------------------------------------------------------
LUT_DIR = r'../../final_lut/9.5LUTs'
RX_PHASE_LUT_XLS = os.path.join(LUT_DIR, 'v2__rx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_2047__bias_nom__vdd_2p7__temp_25C__step_1.xlsx')
RX_GAIN_LUT_XLS  = os.path.join(LUT_DIR, 'chips_52_53_54_55__16ch__v2__rx_gain_lut__freq_9p5__algo_joint_max__iq_[80,96]__bias_i0_q1__vdd_2p7__temp_25C.xlsx')
TX_PHASE_LUT_XLS = os.path.join(LUT_DIR, 'v2__tx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_2047__bias_max__pin_10__vdd_2p7__temp_25C__chip55__ant_0123.xlsx')
TX_GAIN_LUT_XLS  = os.path.join(LUT_DIR, 'chip_55__1ch__v2__tx_gain_lut__freq_9p5__algo_joint_max__iq_[240,188]__bias_max__pin_10__vdd_2p7__temp_25C.xlsx')

GAIN_STEP_DB   = 5.0    # gain change from one beam code to the next
PHASE_STEP_DEG = 3.0    # phase change from one beam code to the next
PHASE_IDX_MIN  = 4      # usable phase-LUT index range (inclusive); beam code 0 starts at PHASE_IDX_MIN
PHASE_IDX_MAX  = 124    # and restarts from PHASE_IDX_MIN once PHASE_IDX_MAX is exceeded
BEAM_LUT_DEPTH = 128
NUM_CH         = 4
SHEET_NAME     = 'Sheet1'

OUT_DIR  = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'luts')
def _p(x):
    return f'{x:g}'.replace('.', 'p')
TIMESTAMP = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
OUT_XLS  = os.path.join(OUT_DIR, f'beam_lut__gain_step_{_p(GAIN_STEP_DB)}dB__phase_step_{_p(PHASE_STEP_DEG)}deg'
                                 f'__pidx_{PHASE_IDX_MIN}_{PHASE_IDX_MAX}__{TIMESTAMP}.xlsx')

GAIN_CODE_COLS = ['Av', 'Gain Code', 'Gain_Code', 'Av Code']  # first one found is used
GAIN_DB_COL    = 'Gain'
EPS = 1e-9


def _resolve(path):
    if not os.path.isabs(path):
        path = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), path))
    if not os.path.isfile(path):
        d = os.path.dirname(path)
        hint = f'\n  folder exists, files in it:\n    ' + '\n    '.join(sorted(os.listdir(d))) if os.path.isdir(d) \
            else f'\n  folder does not exist: {d}'
        raise FileNotFoundError(f'LUT file not found: {path}{hint}')
    return path


def read_phase_lut(path):
    df = pd.read_excel(_resolve(path), sheet_name=SHEET_NAME)
    return df['I-Code'].astype(int).to_numpy(), df['Q-Code'].astype(int).to_numpy()


def read_gain_lut(path):
    df = pd.read_excel(_resolve(path), sheet_name=SHEET_NAME)
    code_col = next((c for c in GAIN_CODE_COLS if c in df.columns), None)
    if code_col is None:
        raise KeyError(f'{path}: none of {GAIN_CODE_COLS} found, columns = {list(df.columns)}')
    codes = df[code_col].astype(int).to_numpy()
    if GAIN_DB_COL in df.columns:
        gain_db = df[GAIN_DB_COL].astype(float).to_numpy()
    else:  # no measured gain -> assume nominal 0.5 dB / code
        gain_db = -0.5 * np.arange(len(codes))
    atten_db = gain_db[0] - gain_db  # attenuation relative to starting code
    return codes, gain_db, atten_db


def gain_index_for(atten_lut_db, k):
    """Gain-LUT index for beam code k, restarting from code 0 when out of range."""
    n_steps = int(math.floor((atten_lut_db.max() + EPS) / GAIN_STEP_DB)) + 1
    step = k % n_steps
    target = step * GAIN_STEP_DB
    return int(np.argmin(np.abs(atten_lut_db - target))), target


def phase_index_for(n_phase, k):
    """Phase-LUT index for beam code k within PHASE_IDX_MIN..PHASE_IDX_MAX.

    Phase is relative to PHASE_IDX_MIN; restarts from PHASE_IDX_MIN when the
    target goes beyond PHASE_IDX_MAX.
    """
    if not 0 <= PHASE_IDX_MIN <= PHASE_IDX_MAX < n_phase:
        raise ValueError(f'PHASE_IDX_MIN/MAX = {PHASE_IDX_MIN}/{PHASE_IDX_MAX} not valid for a {n_phase}-entry phase LUT')
    lsb = 360.0 / n_phase
    span_deg = (PHASE_IDX_MAX - PHASE_IDX_MIN + 0.5) * lsb  # last step may round to PHASE_IDX_MAX
    n_steps = int(math.floor((span_deg - EPS) / PHASE_STEP_DEG)) + 1
    step = k % n_steps
    target = step * PHASE_STEP_DEG
    return min(PHASE_IDX_MIN + int(round(target / lsb)), PHASE_IDX_MAX), target


def build_beam_lut():
    rx_i, rx_q = read_phase_lut(RX_PHASE_LUT_XLS)
    tx_i, tx_q = read_phase_lut(TX_PHASE_LUT_XLS)
    rx_g, rx_gdb, rx_att = read_gain_lut(RX_GAIN_LUT_XLS)
    tx_g, tx_gdb, tx_att = read_gain_lut(TX_GAIN_LUT_XLS)
    if len(rx_i) != len(tx_i):
        raise ValueError(f'RX phase LUT has {len(rx_i)} entries, TX has {len(tx_i)}')

    rows = []
    for k in range(BEAM_LUT_DEPTH):
        p_idx, _ = phase_index_for(len(rx_i), k)
        rg_idx, _ = gain_index_for(rx_att, k)
        tg_idx, _ = gain_index_for(tx_att, k)
        row = {'Beam Code': k}
        for ch in range(NUM_CH):
            row[f'RX{ch} Gain']    = int(rx_g[rg_idx])
            row[f'RX{ch} Phase I'] = int(rx_i[p_idx])
            row[f'RX{ch} Phase Q'] = int(rx_q[p_idx])
        for ch in range(NUM_CH):
            row[f'TX{ch} Gain']    = int(tx_g[tg_idx])
            row[f'TX{ch} Phase I'] = int(tx_i[p_idx])
            row[f'TX{ch} Phase Q'] = int(tx_q[p_idx])
        rows.append(row)
    return pd.DataFrame(rows)


if __name__ == '__main__':
    df = build_beam_lut()
    os.makedirs(OUT_DIR, exist_ok=True)
    try:
        open(OUT_XLS, 'ab').close()
    except PermissionError:
        sys.exit(f'Cannot write {OUT_XLS} - it is probably open in Excel. Close it and run again.')
    with pd.ExcelWriter(OUT_XLS) as w:
        df.to_excel(w, sheet_name=SHEET_NAME, index=False)
        pd.DataFrame({
            'Parameter': ['RX_PHASE_LUT_XLS', 'RX_GAIN_LUT_XLS', 'TX_PHASE_LUT_XLS', 'TX_GAIN_LUT_XLS',
                          'GAIN_STEP_DB', 'PHASE_STEP_DEG', 'PHASE_IDX_MIN', 'PHASE_IDX_MAX', 'BEAM_LUT_DEPTH', 'NUM_CH'],
            # LUT paths are stored relative to this folder; init_beam_lut_from_excel.py reads them back
            'Value': [RX_PHASE_LUT_XLS, RX_GAIN_LUT_XLS, TX_PHASE_LUT_XLS, TX_GAIN_LUT_XLS,
                      GAIN_STEP_DB, PHASE_STEP_DEG, PHASE_IDX_MIN, PHASE_IDX_MAX, BEAM_LUT_DEPTH, NUM_CH],
        }).to_excel(w, sheet_name='Config', index=False)
    print(f'Beam LUT written: {OUT_XLS}')
    print(df.head(12).to_string(index=False))
