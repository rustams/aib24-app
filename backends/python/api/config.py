from dataclasses import dataclass
from environs import Env

env = Env()


@dataclass
class Config:
    # Django
    debug: bool

    # Database
    db_type: str
    db_name: str
    db_user: str
    db_password: str
    db_host: str
    db_port: int

    # Cloudpub
    cloudpub_token: str

    # JWT
    jwt_secret: str
    jwt_algorithm: str

    # B24 Application
    client_id: str
    client_secret: str

    # VIRTUAL_HOST
    app_base_url: str

    # Logging
    log_level: str
    log_file: str

    # Bugsnag
    bugsnag_api_key: str
    bugsnag_release_stage: str


def load_config() -> Config:
    build_target = env.str("BUILD_TARGET", "dev")  # dev or production
    db_type = env.str("DB_TYPE", "postgresql").lower()
    default_db_port = 3306 if db_type == "mysql" else 5432

    return Config(
        debug=build_target.lower() == "dev",
        db_type=db_type,
        db_name=env.str("DB_NAME", "appdb"),
        db_user=env.str("DB_USER", "appuser"),
        db_password=env.str("DB_PASSWORD", "apppass"),
        db_host=env.str("DB_HOST", "database"),
        db_port=env.int("DB_PORT", default_db_port),
        cloudpub_token=env.str("CLOUDPUB_TOKEN", ""),
        jwt_secret=env.str("JWT_SECRET", "default_jwt_secret"),
        jwt_algorithm=env.str("JWT_ALGORITHM", "HS256"),
        client_id=env.str("CLIENT_ID", "client_id"),
        client_secret=env.str("CLIENT_SECRET", "client_secret"),
        app_base_url=env.str("VIRTUAL_HOST", "app_base_url"),
        log_level=env.str("LOG_LEVEL", "INFO").upper(),
        log_file=env.str("LOG_FILE", "/var/log/python/app.log"),
        bugsnag_api_key=env.str("BUGSNAG_API_KEY", ""),
        bugsnag_release_stage=env.str("BUGSNAG_RELEASE_STAGE", "development"),
    )


config = load_config()
