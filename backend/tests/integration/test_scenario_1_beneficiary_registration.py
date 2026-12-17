import pytest
from rest_framework import status
from apps.audit.models import AuditLog

@pytest.mark.django_db
def test_scenario_1_beneficiary_registration_and_approval(api_client, role_users, geo_hierarchy, core_pds_data):
    api_client.force_authenticate(user=role_users["mso1"])
    hh = api_client.post("/api/v1/households/households/", {
        "household_code": "HH-SC1", "head_name": "Sita Devi", "address_line": "Street 1",
        "state": geo_hierarchy["state"].id, "district": geo_hierarchy["district1"].id,
        "mandal": geo_hierarchy["mandal1"].id, "village": geo_hierarchy["village1"].id,
    }).data
    ben = api_client.post("/api/v1/beneficiaries/records/", {
        "household": hh["id"], "assigned_shop": core_pds_data["shop1"].id,
        "full_name": "Sita Devi", "phone": "9888877777", "aadhaar_input": "777788889999",
        "state": geo_hierarchy["state"].id, "district": geo_hierarchy["district1"].id,
        "mandal": geo_hierarchy["mandal1"].id, "village": geo_hierarchy["village1"].id,
    })
    assert ben.status_code == status.HTTP_201_CREATED
    app = api_client.post(f"/api/v1/beneficiaries/records/{ben.data['id']}/approve/")
    assert app.status_code == status.HTTP_200_OK
    assert app.data["approval_status"] == "APPROVED"
    assert AuditLog.objects.filter(action="BENEFICIARY_APPROVED", target_id=str(ben.data["id"])).exists()
