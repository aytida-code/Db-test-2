# Request-payload factories used by the API test suite.
from uuid import uuid4


def user_payload() -> dict[str, str]:
    return {"email": f"user-{uuid4().hex}@example.com", "password": "password123"}


def table_payload(number: int = 5) -> dict[str, int]:
    return {"number": number}


def multiply_payload(left: int = 6, right: int = 7) -> dict[str, int]:
    return {"left": left, "right": right}
