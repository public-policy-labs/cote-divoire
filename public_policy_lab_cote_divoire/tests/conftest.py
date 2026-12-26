"""Tests sans données en CI, tests sur données en local.

Les enquêtes harmonisées (TaxeIneq) et la nomenclature des produits ne sont pas publiques : elles sont lues
hors dépôt par la configuration d'openfisca-data-manager (``raw_data.ini`` ; ancien dossier
openfisca-survey-manager en repli ; sections ``[ceq]`` et
``[cote_d_ivoire]``). Sans elles, le module de test qui les lit dès l'import est ignoré à la collecte.
"""

import configparser
import os
from pathlib import Path

COUNTRY = "cote_d_ivoire"
DATA_TEST_MODULES = ["test_cote_divoire_app_donnees.py"]


def _config_directory() -> Path:
    """Dossier de configuration, dans l'ordre d'openfisca-data-manager >= 7.8 : ``$OPENFISCA_DATA_MANAGER_CONFIG_DIR``,
    puis ``<XDG>/openfisca-data-manager`` s'il existe, sinon l'ancien ``<XDG>/openfisca-survey-manager`` (repli)."""
    explicit = os.environ.get("OPENFISCA_DATA_MANAGER_CONFIG_DIR")
    if explicit:
        return Path(explicit)
    home = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    new = home / "openfisca-data-manager"
    return new if new.is_dir() else home / "openfisca-survey-manager"


def _config() -> configparser.ConfigParser:
    parser = configparser.ConfigParser()
    parser.read(_config_directory() / "raw_data.ini")
    return parser


def missing_data(country: str | None = None) -> str | None:
    """Raison pour laquelle les données manquent (``None`` si elles sont là)."""
    parser = _config()
    if not parser.has_section("ceq"):
        return "raw_data.ini sans section [ceq] (données non publiques)"
    directory = parser.get("ceq", "consumption_items_directory", fallback="")
    if not os.path.isdir(directory):
        return f"nomenclature des produits absente : {directory!r}"
    if country is None:
        return None
    if not parser.has_section(country):
        return f"raw_data.ini sans section [{country}]"
    absent = [path for _, path in parser.items(country) if not os.path.exists(path)]
    return f"fichiers absents : {absent}" if absent else None


collect_ignore = DATA_TEST_MODULES if missing_data(COUNTRY) else []
