version = 'v2'
ant_sel = 0xF # Antenna selection for TX0: 0x1, TX1: 0x2, TX2: 0x4, TX3: 0x8
p_idx = 4   # 4...124
g_idx = 35  # Use g_idx=0 for 0dB attenuation, g_idx=53 for 16dB attenuation
mode = "dual_lut" # single_lut, dual_lut


d1 = 0.1   # delay after setting IQ
import sys
sys.path.append('../../include')

from ORION_8G_12G import *
from SPI import *
from ORION_8G_12G_lut import *
from ORION_8G_12G_hal import *

spi = SPI()
orion = ORION_8G_12G(spi)
orion_lut = ORION_8G_12G_lut(spi)
orion_hal = ORION_8G_12G_hal(orion, orion_lut, spi, version)

orion_hal.init_lut_new(r'C:\Users\silic\GitHub\orion_sdk\final_lut\9.5LUTs\chip_55__1ch__v2__tx_gain_lut__freq_9p5__algo_joint_max__iq_[240,188]__bias_max__pin_10__vdd_2p7__temp_25C.xlsx',
                       r'C:\Users\silic\GitHub\orion_sdk\final_lut\9.5LUTs\v2__tx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_2047__bias_max__pin_10__vdd_2p7__temp_25C__chip55__ant_0123.xlsx',
                       r'C:\Users\silic\Github\orion_sdk\scripts\logs\chip_55__4ch__v2__rx_gain_lut__freq_9p5__algo_joint_max__iq_[248,4]__bias_nom__vdd_2p7__temp_25C__max_code_41.xlsx',
                       r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_2047__bias_nom__vdd_2p7__temp_25C__step_1.xlsx',
                       r'C:\Users\silic\Github\orion_sdk\scripts\logs\chip_55__4ch__v2__rx_gain_lut__freq_9p5__algo_joint_max__iq_[248,4]__bias_nom__vdd_2p7__temp_25C__max_code_41.xlsx',
                       r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_2047__bias_nom__vdd_2p7__temp_25C__step_1.xlsx')

orion_hal.set_tr_mode('EXT_TR')
# orion_hal.set_trx_mode(1)
orion_hal.init_rx('NOM')
orion_hal.init_tx('MAX')
orion_hal.set_tr_mask(rx_mask=ant_sel,tx_mask=ant_sel)
orion_hal.set_freq('9G')
orion_hal.cfg_stg2_load('REG')
orion_hal.enable_rx_correction(1)
orion_hal.en_data_path(1)
if mode == "dual_lut":
    if g_idx <= 31:
        orion_hal.set_freq('9G')
        orion_hal.init_rx('NOM')
    else:
        spi.cfg_logging(log_en=1)
        orion_hal.set_freq('11G')
        orion_hal.init_rx('LOW')
        spi.cfg_logging(log_en=0)
else:
    orion_hal.set_freq('9G')
    orion_hal.init_rx('LOW')

orion_hal.set_lut_idx(p_idx,g_idx,ant_sel,mode='RX')
orion_hal.set_lut_idx(p_idx,g_idx,ant_sel,mode='TX')
orion_hal.stg2_load()

spi.close()