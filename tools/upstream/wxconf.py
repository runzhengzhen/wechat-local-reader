"""Private external paths for the adapted upstream capture helpers."""
import os
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT))
from wechat_local_reader.config import Config, account_name
CONFIG = Config.environment()
PRIVATE = CONFIG.data
CONTAINER = CONFIG.source
ACCOUNT = account_name(os.environ.get("WX_UID", "unselected"))
TMP = CONFIG.account_dir(ACCOUNT) / "capture"

def find_db_dir():
    if ACCOUNT == "unselected":
        raise SystemExit("Set WX_UID to the account selected from inspect")
    path = CONFIG.account_dir(ACCOUNT, original=True) / "db_storage"
    if not path.is_dir():
        raise SystemExit("Selected account has no local db_storage")
    return str(path)

def out_base():
    return str(CONFIG.account_dir(ACCOUNT) / "export")

def keys_file():
    if ACCOUNT == "unselected":
        raise SystemExit("Set WX_UID before deriving keys")
    return str(CONFIG.account_dir(ACCOUNT) / "all_keys.json")
