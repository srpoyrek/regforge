"""Bank addresses used in generated NVIC helpers."""

from regforge.architecture import NVIC_REGISTER_BANKS


def test_nvic_register_names_refer_to_unique_addresses():
    banks = {bank["name"]: bank["address"] for bank in NVIC_REGISTER_BANKS}
    assert banks["ISER"] == 0xE000E100
    assert banks["IPR"] == 0xE000E400
    assert len(banks) == len(set(banks.values())) == len(NVIC_REGISTER_BANKS)
