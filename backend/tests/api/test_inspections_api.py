import pytest
from rest_framework import status

@pytest.mark.django_db
def test_inspection_schedule_and_submit_api(api_client, role_users, core_pds_data):
    api_client.force_authenticate(user=role_users["insp1"])
    sched = api_client.post("/api/v1/inspections/records/", {
        "shop": core_pds_data["shop1"].id, "inspector": role_users["insp1"].id, "scheduled_date": "2026-12-22"
    })
    assert sched.status_code == status.HTTP_201_CREATED
    iid = sched.data["id"]
    sub = api_client.post(f"/api/v1/inspections/records/{iid}/submit/", {
        "status": "COMPLETED", "compliance_status": "COMPLIANT", "stock_verified": True, "records_verified": True
    }, format="json")
    assert sub.status_code == status.HTTP_200_OK
    assert sub.data["status"] == "COMPLETED"
