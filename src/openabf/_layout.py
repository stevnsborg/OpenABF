"""Binary layout constants for the ABF2 file format.

All values are little-endian. The file is divided into 512-byte blocks. The
first block holds a fixed header followed by a *section map*; each section
(protocol, ADC, DAC, strings, data, ...) is described by a 16-byte entry
``(first block, bytes per entry, number of entries)``.

Layout knowledge here was cross-checked against the open-source pyABF
project (MIT licensed), which is also used as a test oracle.
"""

import struct

BLOCK_SIZE = 512
SIGNATURE_ABF2 = b"ABF2"
SIGNATURE_ABF1 = b"ABF "

# Section map: byte offset of each 16-byte (uint32, uint32, int64) entry.
# The section map starts at byte 76 and holds 18 sections in this order.
SECTION_ORDER = (
    "protocol",
    "adc",
    "dac",
    "epoch",
    "adc_per_dac",
    "epoch_per_dac",
    "user_list",
    "stats_region",
    "math",
    "strings",
    "data",
    "tag",
    "scope",
    "delta",
    "voice_tag",
    "synch_array",
    "annotation",
    "stats",
)
SECTION_MAP_OFFSET = 76
SECTION_ENTRY = struct.Struct("<IIq")  # first block, bytes/entry, entry count

# Entry sizes (bytes) used when writing files.
PROTOCOL_ENTRY_SIZE = 512
ADC_ENTRY_SIZE = 128
DAC_ENTRY_SIZE = 256

# Header field offsets.
OFF_VERSION = 4
OFF_ACTUAL_EPISODES = 12
OFF_START_DATE = 16
OFF_START_TIME_MS = 20
OFF_DATA_FORMAT = 30
OFF_GUID = 40
OFF_CREATOR_VERSION = 56
OFF_CREATOR_NAME_INDEX = 60
OFF_PROTOCOL_PATH_INDEX = 72

# Protocol section field offsets (relative to the section start).
P_OPERATION_MODE = 0  # int16
P_ADC_SEQUENCE_INTERVAL = 2  # float32, microseconds
P_SYNCH_TIME_UNIT = 14  # float32, microseconds per synch-array unit
P_SAMPLES_PER_EPISODE = 22  # int32
P_EPISODES_PER_RUN = 30  # int32
P_EPISODE_START_TO_START = 62  # float32, seconds
P_ADC_RANGE = 110  # float32, volts
P_DAC_RANGE = 114  # float32, volts
P_ADC_RESOLUTION = 118  # int32
P_DAC_RESOLUTION = 122  # int32
P_FILE_COMMENT_INDEX = 132  # int32

# ADC section field offsets (relative to the start of each entry).
A_NUM = 0  # int16
A_TELEGRAPH_ENABLE = 2  # int16
A_TELEGRAPH_ADDIT_GAIN = 6  # float32
A_PTOL_CHANNEL_MAP = 24  # int16
A_SAMPLING_SEQ = 26  # int16
A_PROGRAMMABLE_GAIN = 28  # float32
A_DISPLAY_AMPLIFICATION = 32  # float32
A_INSTRUMENT_SCALE_FACTOR = 40  # float32
A_INSTRUMENT_OFFSET = 44  # float32
A_SIGNAL_GAIN = 48  # float32
A_SIGNAL_OFFSET = 52  # float32
A_NAME_INDEX = 74  # int32
A_UNITS_INDEX = 78  # int32

# DAC section field offsets (relative to the start of each entry).
D_NUM = 0  # int16
D_SCALE_FACTOR = 8  # float32
D_HOLDING_LEVEL = 12  # float32
D_NAME_INDEX = 24  # int32
D_UNITS_INDEX = 28  # int32

# Operation modes (protocol section).
MODE_VARIABLE_LENGTH_EVENT = 1
MODE_FIXED_LENGTH_EVENT = 2
MODE_GAP_FREE = 3
MODE_HIGH_SPEED_OSCILLOSCOPE = 4
MODE_EPISODIC = 5

# Data formats (header).
DATA_INT16 = 0
DATA_FLOAT32 = 1
