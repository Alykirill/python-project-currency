from decimal import Decimal
from app.models import Wallet


def test_add_expense_success(client, user, wallet):
    response = client.post("/api/v1/operations/expense",
        json={"amount": 50.0, "description": "Test expense", "wallet_name": "Card"},
        headers={"Authorization": f"Bearer {user.login}"}
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Expense added"
    assert response.json()["wallet"] == "Card"
    assert Decimal(str(response.json()["new_balance"])) == Decimal("50.0")
    assert Decimal(str(response.json()["amount"])) == Decimal("50.0")
    assert response.json()["description"] == "Test expense"


def test_add_expense_negative_amount(client, user, wallet):
    response = client.post("/api/v1/operations/expense",
        json={"amount": -50.0, "description": "Test expense", "wallet_name": "Card"},
        headers={"Authorization": f"Bearer {user.login}"}
    )
    assert response.status_code == 422  # Expecting validation error for negative amount


def test_add_expense_empty_name(client, user, wallet):
    response = client.post("/api/v1/operations/expense",
        json={"amount": 50.0, "description": "Test expense", "wallet_name": ""},
        headers={"Authorization": f"Bearer {user.login}"}
    )
    assert response.status_code == 422  # Expecting validation error for empty wallet name


def test_add_expense_wallet_not_found(client, user, wallet):
    response = client.post("/api/v1/operations/expense",
        json={"amount": 50.0, "description": "Test expense", "wallet_name": "NonExistentWallet"},
        headers={"Authorization": f"Bearer {user.login}"}
    )
    assert response.status_code == 404  # Expecting not found error for non-existent wallet


def test_add_expense_not_enough_balance(db_session, client, user):
    # Create a wallet with small balance specifically for this test
    low_balance_wallet = Wallet(name="LowBalanceWallet", user_id=user.id, balance=30.0)
    db_session.add(low_balance_wallet)
    db_session.commit()

    response = client.post("/api/v1/operations/expense",
        json={"amount": 50.0, "description": "Test expense", "wallet_name": "LowBalanceWallet"},
        headers={"Authorization": f"Bearer {user.login}"}
    )
    assert response.status_code == 400  # Expecting bad request error for insufficient balance      