"""
Program the ORION beam LUT from the Excel made by gen_beam_lut_excel.py
(via ORION_8G_12G_hal.init_beam_lut(beam_lut_xls)), then load BEAM_ID.
"""
version = 'v2'
BEAM_LUT_XLS = r"C:\Users\avina\Documents\Git\orion_sdk\tests\beam_lut\luts\beam_lut__gain_step_5dB__phase_step_3deg__pidx_4_124__2026-12-08_12-17-40.xlsx"    # None -> newest luts/beam_lut__*.xlsx, or give a specific file path
BEAM_ID = 0            # beam LUT index (0..127) to load - applies its Av and I/Q codes to all channels
ANT_SEL = 0xF         # TX0..TX3 / RX0..RX3

import os
import sys
import glob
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


def load_beam_id(orion_csr, orion_hal, beam_id):
    """Select beam LUT index beam_id; stg2_load applies its Av and I/Q codes to all channels."""
    if not 0 <= beam_id < BEAM_LUT_DEPTH:
        raise ValueError(f'BEAM_ID {beam_id} out of range 0..{BEAM_LUT_DEPTH - 1}')
    orion_csr.BEAM_CODE.beam_code = beam_id
    orion_csr.BEAM_CODE.write()
    orion_csr.RSVD1.write()
    orion_hal.stg2_load()
    print(f'Loaded BEAM_ID {beam_id}')


if __name__ == '__main__':
    xls = resolve_beam_lut_xls(BEAM_LUT_XLS)
    print(f'Using beam LUT: {xls}')

    spi = SPI()
    orion_csr = ORION_8G_12G(spi)
    orion_lut = ORION_8G_12G_lut(spi)
    orion_hal = ORION_8G_12G_hal(orion_csr, orion_lut, spi, version)

    orion_hal.sync_rst()
    spi.cfg_logging(log_en=0)

    orion_hal.init_beam_lut(xls)

    orion_hal.set_tr_mode('INT_TR')
    orion_hal.set_trx_mode(1)
    orion_hal.init_tx('MAX')
    orion_hal.init_rx('NOM')
    orion_hal.set_tr_mask(tx_mask=ANT_SEL, rx_mask=ANT_SEL)
    orion_hal.cfg_stg2_load('REG')
    orion_hal.en_data_path(1)

    orion_csr.BEAM_CFG.use_beam_lut = 1
    orion_csr.BEAM_CFG.write()

    load_beam_id(orion_csr, orion_hal, BEAM_ID)

    spi.close()
