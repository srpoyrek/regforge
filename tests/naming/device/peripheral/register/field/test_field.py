from regforge.ir import Dim, Field
from regforge.naming import FieldNaming


def test_field_labels_keep_array_length():
    assert FieldNaming.label(Field("EN", 0, 1)) == "EN"
    assert FieldNaming.label(Field("EN", 0, 1, dim=Dim(4, 1))) == "EN[4]"
