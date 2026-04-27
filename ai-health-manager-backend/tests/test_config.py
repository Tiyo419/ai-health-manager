from app.config import Settings


def test_settings_loads_defaults():
    s = Settings(deepseek_api_key="k", jwt_secret_key="s")
    assert s.deepseek_base_url == "https://api.deepseek.com"
    assert s.jwt_algorithm == "HS256"
    assert s.jwt_expire_hours == 24
    assert s.rate_limit_general == 100


def test_settings_override():
    s = Settings(
        deepseek_api_key="k",
        jwt_secret_key="s",
        jwt_expire_hours=48,
    )
    assert s.jwt_expire_hours == 48
