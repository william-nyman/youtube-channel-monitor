import logging
import tomllib


def setup_logging():
    with open("config.toml", "rb") as file:
        config = tomllib.load(file)
        log_level = config.get("log_level", "INFO")
        log_level = log_level.upper()

    logging.basicConfig(
        level=log_level,
        format="{asctime} — {levelname} [{name}] {message}",
        style="{",
        datefmt="%Y—%m—%d %H:%M:%S %z",
    )
