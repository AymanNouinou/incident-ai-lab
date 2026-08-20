from app.redaction import redact_sensitive_data


def test_redacts_common_sensitive_values() -> None:
    source = (
        "client_ip=10.20.30.40 email=ops@example.test "
        "Authorization: Bearer abc123 password=hunter2 api_key=key-123"
    )
    result = redact_sensitive_data(source)

    assert "10.20.30.40" not in result.text
    assert "ops@example.test" not in result.text
    assert "abc123" not in result.text
    assert "hunter2" not in result.text
    assert "key-123" not in result.text
    assert result.count == 5
