from decimal import Decimal
import pytest
from apps.transactions.models import Transaction
from apps.transactions.services import record_transaction

@pytest.mark.django_db
def test_record_transaction_generates_reference(role_users, core_pds_data):
    tx = record_transaction(
        transaction_type="STOCK_ADJUSTED",
        actor=role_users["wh1"],
        warehouse=core_pds_data["wh1"],
        commodity=core_pds_data["rice"],
        quantity=Decimal("10.000"),
    )
    assert tx.reference_number.startswith("TXN-")
    assert Transaction.objects.filter(pk=tx.pk).exists()
