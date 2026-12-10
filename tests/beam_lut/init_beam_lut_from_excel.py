"""
Program the ORION beam LUT from the Excel made by gen_beam_lut_excel.py
(via ORION_8G_12G_hal.init_beam_lut(beam_lut_xls)), then load BEAM_ID.
"""
version = 'v2'
BEAM_LUT_XLS = r"C:\Users\silic\Github\orion_sdk\tests\beam_lut\luts\beam_lut__gain_step_5dB__phase_step_3deg__pidx_4_124__2026-12-09_14-55-41.xlsx"    # None -> newest luts/beam_lut__*.xlsx, or give a specific file path
BEAM_ID = 0# beam LUT index (0..127) to load - applies its Av and I/Q codes to all channels
ANT_SEL = 0x8        # TX0..TX3 / RX0..RX3

# ---- Beam ID sweep with VNA ----
SWEEP = True          # True: sweep ALL beam IDs 0..127 (BEAM_ID is ignored) and print gain/phase from the VNA; False: just load BEAM_ID
# VNA_CONFIG is ONLY for the VNA setup (which S-parameter is measured); it does not change the chip's TX/RX mode.
#   'TX' -> VNA measures S12 gain/phase,  'RX' -> VNA measures S21 gain/phase
VNA_CONFIG = 'RX'
VNA_PWR = {'TX': 10, 'RX': -40}   # VNA source power (dBm) used for each VNA_CONFIG
VNA_IFBW = {'TX': None, 'RX': 1e3}   # VNA IF bandwidth (Hz) for each VNA_CONFIG; None = leave the VNA default
f_min, f_max, f_step = 7, 13, 0.25   # VNA frequency span (GHz)
f_disp = 9.5           # GHz printed
d1 = 0.1               # delay after loading a beam ID
d2 = 0.2               # delay after clearing VNA averaging, before the first read
# A read is accepted only when the trace is valid (not the VNA's empty -200 dB trace) AND two
# consecutive reads at f_disp agree within settle_tol_db / settle_tol_deg (so no stale previous-beam data).
settle_poll = 0.2      # s between reads while waiting for the trace to settle
settle_tol_db = 0.2    # max gain change (dB) between two consecutive reads to accept
settle_tol_deg = 2.0   # max phase change (deg) between two consecutive reads to accept
settle_timeout = 10    # s; give up waiting, keep the last read and print a warning
vna_first_timeout = 30 # s; after VNA setup, wait up to this long for the first valid trace

import os
import sys
import glob
import csv
import time
import datetime
sys.path.append('../../include')
from ORION_8G_12G import *
from ORION_8G_12G_lut import *
from ORION_8G_12G_hal import *
from SPI import *

BEAM_LUT_DEPTH = 128


def resolve_beam_lut_xls(path=None):
    """Return path as absolute, or the newest luts/beam_lut__*.xlsx when path is None."""
    here = os.path.dirname(os.path.abspath(__file__))
    if path:
        return path if os.path.isabs(path) else os.path.join(here, path)
    files = [f for f in glob.glob(os.path.join(here, 'luts', 'beam_lut__*.xlsx'))
             if not os.path.basename(f).startswith('~$')]  # skip Excel lock files
    if not files:
        raise FileNotFoundError(f'No beam_lut__*.xlsx in {os.path.join(here, "luts")} - run gen_beam_lut_excel.py first')
    return max(files, key=os.path.getmtime)


def load_beam_id(orion_csr, orion_hal, beam_id, verbose=True):
    """Select beam LUT index beam_id; stg2_load applies its Av and I/Q codes to all channels."""
    if not 0 <= beam_id < BEAM_LUT_DEPTH:
        raise ValueError(f'BEAM_ID {beam_id} out of range 0..{BEAM_LUT_DEPTH - 1}')
    orion_csr.BEAM_CODE.beam_code = beam_id
    orion_csr.BEAM_CODE.write()
    orion_csr.RSVD1.write()
    orion_hal.stg2_load()
    if verbose:
        print(f'Loaded BEAM_ID {beam_id}')


def init_vna(vna_config):
    """Set up the VNA for S12 ('TX') or S21 ('RX') gain/phase. Only configures the VNA, not the chip."""
    from instruments import instruments
    sp = {'TX': 'S12', 'RX': 'S21'}[vna_config.upper()]
    inst = instruments(required_instruments=['vna'])
    vna = inst.vna
    vna.init()
    vna.cfg(1, f'{sp}_GAIN')
    vna.cfg(2, f'{sp}_PHASE')
    vna.cfg_freq(start=f_min*1e9, stop=f_max*1e9, step=f_step*1e9)
    vna.cfg_pwr(pwr=VNA_PWR[vna_config.upper()])
    ifbw = VNA_IFBW[vna_config.upper()]
    if ifbw:
        vna.write(f":SENS:BWID {ifbw:g}")
        print(f'VNA IF bandwidth = {ifbw:g} Hz')
    vna.write(":SENS:AVER:STAT ON")
    vna.write(":SENS:AVER:COUN 128")
    return vna, sp


EMPTY_TRACE_DB = -199  # VNA reports an empty / not-yet-swept trace as -200 dB at every point


def read_trace(vna):
    """One gain/phase read of the full trace."""
    gain = [float(v) for v in vna.query(':CALC:MEAS1:DATA:FDATA?').strip().split(',')]
    phase = [float(v) for v in vna.query(':CALC:MEAS2:DATA:FDATA?').strip().split(',')]
    return gain, phase


def trace_valid(gain):
    return any(g > EMPTY_TRACE_DB for g in gain)


def wrap_deg(x):
    return (x + 180) % 360 - 180


def read_settled(vna, fi, timeout):
    """Read until the trace is valid and two consecutive reads at index fi agree. Returns (gain, phase, ok)."""
    t_end = time.time() + timeout
    prev = None
    while True:
        gain, phase = read_trace(vna)
        if trace_valid(gain):
            if prev is not None and abs(gain[fi] - prev[0][fi]) <= settle_tol_db \
                    and abs(wrap_deg(phase[fi] - prev[1][fi])) <= settle_tol_deg:
                return gain, phase, True
            prev = (gain, phase)
        if time.time() > t_end:
            return gain, phase, False
        time.sleep(settle_poll)


def sweep_beam_ids(orion_csr, orion_hal, vna, sp, beam_ids, xls):
    """Load each beam ID, read gain/phase from the VNA, print at f_disp and save all freqs to a CSV."""
    freq_pts = int(round((f_max - f_min) / f_step)) + 1
    freqs = [f_min + f_step * k for k in range(freq_pts)]
    fi = int(round((f_disp - f_min) / f_step))
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, 'logs'), exist_ok=True)
    csv_path = os.path.join(here, 'logs', f'{VNA_CONFIG.lower()}_beam_id_sweep__{sp}__{version}__ant_sel_{ANT_SEL}__'
                            f'{os.path.splitext(os.path.basename(xls))[0]}__{datetime.datetime.now():%Y-%m-%d_%H-%M-%S}.csv')
    # after the VNA preset/setup the trace is empty (-200 dB) until the first sweep finishes - wait for it
    print('Waiting for the first valid VNA trace...')
    t_end = time.time() + vna_first_timeout
    while not trace_valid(read_trace(vna)[0]):
        if time.time() > t_end:
            raise RuntimeError(f'VNA trace still empty (-200 dB) after {vna_first_timeout} s - check VNA/cabling')
        time.sleep(settle_poll)

    print(f'\nBeam ID sweep, VNA {sp} ({VNA_CONFIG}), values @ {f_disp} GHz')
    print(f'{"Beam ID":>7} | {sp + " Gain (dB)":>14} | {sp + " Phase (deg)":>15}')
    with open(csv_path, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['Beam ID'] + [f'Gain dB {fr:g}GHz' for fr in freqs] + [f'Phase deg {fr:g}GHz' for fr in freqs])
        for beam_id in beam_ids:
            load_beam_id(orion_csr, orion_hal, beam_id, verbose=False)
            time.sleep(d1)
            vna.write(":SENS:AVER:CLE")
            time.sleep(d2)
            gain, phase, ok = read_settled(vna, fi, settle_timeout)
            w.writerow([beam_id] + gain + phase)
            fh.flush()
            warn = '' if ok else f'   <-- WARNING: not settled after {settle_timeout} s'
            print(f'{beam_id:>7} | {gain[fi]:>14.2f} | {phase[fi]:>15.2f}{warn}')
    print(f'Data saved to {csv_path}')


if __name__ == '__main__':
    xls = resolve_beam_lut_xls(BEAM_LUT_XLS)
    print(f'Using beam LUT: {xls}')

    spi = SPI()
    orion_csr = ORION_8G_12G(spi)
    orion_lut = ORION_8G_12G_lut(spi)
    orion_hal = ORION_8G_12G_hal(orion_csr, orion_lut, spi, version)



    # spi.cfg_logging(log_en=1)
    orion_hal.init_beam_lut(xls)

    orion_hal.set_tr_mode('EXT_TR')
    # orion_hal.set_trx_mode(1)
    orion_hal.init_tx('MAX')
    orion_hal.init_rx('NOM')
    orion_hal.set_tr_mask(tx_mask=ANT_SEL, rx_mask=ANT_SEL)
    orion_hal.cfg_stg2_load('REG')
    orion_hal.en_data_path(1)

    orion_csr.BEAM_CFG.use_beam_lut = 1
    orion_csr.BEAM_CFG.write()

    if SWEEP:
        spi.cfg_logging(log_en=0)   # don't log every beam ID write during the sweep
        vna, sp = init_vna(VNA_CONFIG)
        sweep_beam_ids(orion_csr, orion_hal, vna, sp, range(BEAM_LUT_DEPTH), xls)   # always 0..127
        vna.write(":OUTP OFF")
    else:
        load_beam_id(orion_csr, orion_hal, BEAM_ID)

    # spi.cfg_logging(log_en=0)
    spi.close()
