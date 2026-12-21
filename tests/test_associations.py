import pytest

from openabf import ADCChannel, AssociationTable, ChannelAssociation, DACChannel
from openabf.associations import association_helpers as helpers
from openabf.errors import AssociationError

ADC = [ADCChannel.from_symbol(n, f"in{n}", "mV") for n in range(3)]
DAC = [DACChannel.from_symbol(n, f"out{n}", "pA") for n in range(2)]


def test_matching_numbers():
    table = AssociationTable.matching_numbers(ADC, DAC)
    assert len(table) == 3
    assert table.dac_for(1) == DAC[1]
    assert table.dac_for(2) is None
    assert table.adc_for(0) == ADC[0]
    assert table.adc_for(9) is None
    assert [a.adc.number for a in table.unpaired] == [2]
    assert len(table.paired) == 2
    assert table.dac_channels == tuple(DAC)


def test_explicit_pairs():
    table = AssociationTable.from_pairs(ADC, DAC, {0: 1, 1: 0})
    assert table.dac_for(0) == DAC[1]
    assert table.dac_for(2) is None


def test_explicit_pairs_unknown_channels():
    with pytest.raises(AssociationError):
        AssociationTable.from_pairs(ADC, DAC, {7: 0})
    with pytest.raises(AssociationError):
        AssociationTable.from_pairs(ADC, DAC, {0: 7})


def test_dac_reuse_rejected():
    with pytest.raises(AssociationError):
        AssociationTable.from_pairs(ADC, DAC, {0: 0, 1: 0})


def test_duplicate_adc_rejected():
    with pytest.raises(AssociationError):
        AssociationTable([ChannelAssociation(ADC[0]), ChannelAssociation(ADC[0])])


def test_lookup_missing_and_contains():
    table = AssociationTable.matching_numbers(ADC, DAC)
    assert 0 in table and 9 not in table
    with pytest.raises(AssociationError):
        table[9]


def test_with_association_replaces():
    table = AssociationTable.matching_numbers(ADC, DAC)
    new = table.with_association(ChannelAssociation(ADC[0], None))
    assert new.dac_for(0) is None and table.dac_for(0) == DAC[0]
    assert len(new) == 3


def test_equality_and_hash():
    a = AssociationTable.matching_numbers(ADC, DAC)
    b = AssociationTable.matching_numbers(ADC, DAC)
    assert a == b and hash(a) == hash(b)


def test_channel_association_basics():
    assoc = ChannelAssociation(ADC[0], DAC[0])
    assert assoc.is_paired and assoc.numbers == (0, 0)
    assert not ChannelAssociation.unpaired(ADC[0]).is_paired
    assert assoc.with_dac(None).dac is None
    assert "<->" in str(assoc)
    with pytest.raises(TypeError):
        ChannelAssociation(DAC[0])
    with pytest.raises(TypeError):
        ChannelAssociation(ADC[0], ADC[1])


def test_index_helpers():
    assocs = helpers.pair_by_number(ADC, DAC)
    assert set(helpers.index_by_adc(assocs)) == {0, 1, 2}
    assert set(helpers.index_by_dac(assocs)) == {0, 1}
