import pytest
from apps.common.models import SystemConfiguration

@pytest.mark.django_db
def test_system_configuration_creation():
    cfg = SystemConfiguration.objects.create(key="MAX_RETRY", value="3", is_public=True)
    assert str(cfg) == "MAX_RETRY"
