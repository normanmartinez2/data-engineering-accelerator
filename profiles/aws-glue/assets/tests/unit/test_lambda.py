from unittest.mock import patch
from src.lambdas.file_validator.handler import handler


def test_invalid_key(monkeypatch):
    monkeypatch.setenv("BRONZE_BUCKET", "demo")
    assert handler({"key": "bad"}, None)["valid"] is False


def test_valid_file(monkeypatch):
    monkeypatch.setenv("BRONZE_BUCKET", "demo")
    with patch("src.lambdas.file_validator.handler.boto3.client") as client:
        client.return_value.head_object.return_value = {"ContentLength": 42}
        assert handler({"key": "raw/customers/customers.csv"}, None)["valid"] is True
        client.return_value.head_object.assert_called_once_with(Bucket="demo", Key="raw/customers/customers.csv")
