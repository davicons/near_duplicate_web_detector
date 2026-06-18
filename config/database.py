from config.env import env_str, is_test_command


def database_settings(base_dir):
    if is_test_command():
        return {
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": base_dir / "test.sqlite3",
            }
        }

    return {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": env_str("POSTGRES_DB", "near_duplicate_web_detector"),
            "USER": env_str("POSTGRES_USER", "near_duplicate_user"),
            "PASSWORD": env_str("POSTGRES_PASSWORD", "near_duplicate_password"),
            "HOST": env_str("POSTGRES_HOST", "localhost"),
            "PORT": env_str("POSTGRES_PORT", "5432"),
        }
    }
