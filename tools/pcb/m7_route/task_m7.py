"""M7: critical signals. Local nets first (crystal, encoder SPI), then the nets that must cross the DC-link band on
L3 (amplifier outputs, ADC inputs, thresholds, bus divider, PWM, FAULT, brake), then the rest. 0.15 mm on L1/L3/L6."""
S = ["L1", "L3", "L6"]
W = 0.15
ORDER = ["OSC_IN", "OSC_OUT",
         "ENC_SCK", "ENC_MOSI", "ENC_MISO", "ENC_CS_N",
         "AMP_W", "ADC_IW", "AMP_V", "ADC_IV", "AMP_U", "ADC_IU",
         "TH_HI", "TH_LO", "TH_IBUS", "TH_OV", "VBUS_MID", "VBUS_SNS", "ADC_VBUS",
         "PWM_U", "PWM_V", "PWM_W", "FAULT_N", "BRAKE_PWM",
         "AMP_IBUS", "ADC_IBUS", "ADC_NTC_BRD", "ADC_NTC_MOT", "MOT_NTC",
         "NRST", "ECAT_RST_N", "BOOT0", "DRV_EN"]
LAYERS_OF = {"OSC_IN": ["L1"], "OSC_OUT": ["L1", "L6"]}
TASKS = [("join", n, LAYERS_OF.get(n, S), W) for n in ORDER]
