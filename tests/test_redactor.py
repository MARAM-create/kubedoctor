from kubedoctor.redactor import MASK, redact


def test_password_value_is_hidden_but_key_is_kept():
    out = redact("Connecting with DB_PASSWORD=SuperSecret123")
    assert "SuperSecret123" not in out
    assert "DB_PASSWORD=" in out


def test_yaml_style_secret():
    assert "s3cr3t" not in redact('api_key: "s3cr3t"')


def test_bearer_token():
    out = redact("Authorization: Bearer abc123.xyz789")
    assert "abc123" not in out
    assert "Bearer" in out


def test_password_in_url():
    out = redact("postgres://admin:pa55word@db:5432/app")
    assert "pa55word" not in out
    assert "@db:5432" in out


def test_aws_key():
    assert "AKIAABCDEFGHIJKLMNOP" not in redact("key AKIAABCDEFGHIJKLMNOP used")


def test_private_key():
    pem = "-----BEGIN RSA PRIVATE KEY-----\nMIIabc\n-----END RSA PRIVATE KEY-----"
    assert redact(pem) == MASK


def test_normal_log_is_not_changed():
    line = "GET /health 200 3ms"
    assert redact(line) == line