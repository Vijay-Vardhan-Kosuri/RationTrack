import pytest
from apps.common.models import District, Mandal, State, Village

@pytest.mark.django_db
def test_geo_hierarchy_str_representations(geo_hierarchy):
    assert "Telangana" in str(geo_hierarchy["state"])
    assert "Hyderabad" in str(geo_hierarchy["district1"])
    assert "Amberpet" in str(geo_hierarchy["mandal1"])
    assert "Golnaka" in str(geo_hierarchy["village1"])
