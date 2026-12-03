version = 'v2'
ant_sel = 0xF # Antenna selection for TX0: 0x1, TX1: 0x2, TX2: 0x4, TX3: 0x8
p_idx = 4   # 4...124
g_idx = 0  # Use g_idx=0 for 0dB attenuation, g_idx=53 for 16dB attenuation
mode = "dual_lut" # single_lut, dual_lut


d1 = 0.1   # delay after setting IQ
import sys
sys.path.append('../../include')

from ORION_8G_12G import *
from SPI import *
from ORION_8G_12G_lut import *
from ORION_8G_12G_hal import *

spi = SPI(log_en=1)
orion = ORION_8G_12G(spi)
orion_lut = ORION_8G_12G_lut(spi)
orion_hal = ORION_8G_12G_hal(orion, orion_lut, spi, version)

orion_hal.init_lut_new(r'C:/Users/silic/GitHub/orion/final_lut/TX_Gain_LUT_10p5GHz.xlsx',
                       r'C:/Users/silic/GitHub/orion/results/LUT/tx_phase_lut_9p5_pm_0p5_gm_0p4.xlsx',
                       r'C:\Users\silic\Github\orion_sdk\scripts\logs\chip_55__4ch__v2__rx_gain_lut__freq_9p5__algo_joint_max__iq_[248,4]__bias_nom__vdd_2p7__temp_25C__max_code_41.xlsx',
                       r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_2047__bias_nom__vdd_2p7__temp_25C__step_1.xlsx',
                       r'C:\Users\silic\Github\orion_sdk\scripts\logs\chip_55__4ch__v2__rx_gain_lut__freq_9p5__algo_joint_max__iq_[248,4]__bias_nom__vdd_2p7__temp_25C__max_code_41.xlsx',
                       r'C:\Users\silic\Github\orion_sdk\scripts\logs\v2__rx_phase_lut__freq_9p5__gm_1__backoff_0__algo_joint_max__av_2047__bias_nom__vdd_2p7__temp_25C__step_1.xlsx')



#
# orion_hal.set_tr_mode('INT_TR')
# orion_hal.set_trx_mode(1)
# orion_hal.init_tx('MAX')
# orion_hal.set_tr_mask(tx_mask=ant_sel)
# # orion_csr.TR_MASK.write()
# orion_hal.cfg_stg2_load('REG')
# orion_hal.en_data_path(1)
# orion_hal.set_lut_idx(p_idx,g_idx,ant_sel)
# orion_hal.stg2_load()

#
orion_hal.set_tr_mode('INT_TR')
orion_hal.set_trx_mode(0)
orion_hal.init_rx('NOM')
orion_hal.set_tr_mask(rx_mask=ant_sel)
orion_hal.set_freq('9G')
orion_hal.cfg_stg2_load('REG')
orion_hal.enable_rx_correction(1)
orion_hal.en_data_path(1)
if mode == "dual_lut":
    if g_idx <= 31:
        orion_hal.set_freq('9G')
        orion_hal.init_rx('NOM')
    else:
        orion_hal.set_freq('11G')
        orion_hal.init_rx('LOW')
else:
    orion_hal.set_freq('9G')
    orion_hal.init_rx('LOW')

orion_hal.set_lut_idx(p_idx,g_idx,ant_sel)
orion_hal.stg2_load()


# orion.REG0_RX2.rx2_cmb_icurr_ctrl = 3
# orion.REG0_RX2.rx2_cmb_qcurr_ctrl = 3
# orion.REG0_RX2.write()
#
# orion.TR_MASK.rx_mask = 0x1
# orion.TR_MASK.write()
#
# orion.STG2_CFG.use_reg_for_stg2_update = 1
# orion.STG2_CFG.write()
#
# orion.TR_CFG.tr_mode_sel = 1
# orion.TR_CFG.data_path_en = 1
# orion.TR_CFG.write()
# orion.FREQ_ID.freq_id = 1
# # orion.RX2_I_LSB_TEMP0.rx2_i_lsb_temp0 = 0xA8
# # orion.RX2_Q_LSB_TEMP0.rx2_q_lsb_temp0 = 0x54
# # orion.RX2_AV_LSB_TEMP0.rx2_av_lsb_temp0 = 0xFF
# # orion.RX2_MSB_TEMP0.rx2_i_msb_temp0 = 0x1
# # orion.RX2_MSB_TEMP0.rx2_q_msb_temp0 = 0x1
# # orion.RX2_MSB_TEMP0.rx2_av_msb_temp0 = 0x7
# # orion.RX2_I_LSB_TEMP0.write()
# # orion.RX2_Q_LSB_TEMP0.write()
# # orion.RX2_AV_LSB_TEMP0.write()
# # orion.RX2_MSB_TEMP0.write()
# orion.PHASE_CODE_RX2.phase_code_rx2 = 0x14
# orion.PHASE_CODE_RX2.write()
# orion.GAIN_CODE_RX2.gain_code_rx2 = 30
# orion.GAIN_CODE_RX2.write()
#
#
# # orion.RX2_I_LSB_TEMP0.rx2_i_lsb_temp0 = 0xF8
# # orion.RX2_Q_LSB_TEMP0.rx2_q_lsb_temp0 = 0x10
# # orion.RX2_AV_LSB_TEMP0.rx2_av_lsb_temp0 = 0xFF
# # orion.RX2_MSB_TEMP0.rx2_i_msb_temp0 = 0x1
# # orion.RX2_MSB_TEMP0.rx2_q_msb_temp0 = 0x0
# # orion.RX2_MSB_TEMP0.rx2_av_msb_temp0 = 0x7
# # orion.RX2_I_LSB_TEMP0.write()
# # orion.RX2_Q_LSB_TEMP0.write()
# # orion.RX2_AV_LSB_TEMP0.write()
# # orion.RX2_MSB_TEMP0.write()
#
# orion.UPDATE_CODE.update_code = 1
# orion.UPDATE_CODE.write()
# orion.UPDATE_CODE.update_code = 0
# orion.UPDATE_CODE.write()

spi.cfg_logging(log_en=0)
spi.close()




