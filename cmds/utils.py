import colorama as col
import keyring
import requests
import json

from pathlib import Path
from platformdirs import user_config_dir

roblox_client: RobloxClient | None = None
CONFIG_DIR = Path(user_config_dir("rocli"))
CONFIG_FILE = CONFIG_DIR / "config.json"

def load_config():
    if not CONFIG_FILE.exists():
        return {}

    with CONFIG_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)

def save_config(data: dict):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    with CONFIG_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def get_config_value(key, default=None):
    return load_config().get(key, default)

def set_config_value(key, value):
    config = load_config()
    config[key] = value
    save_config(config)

def _set_client(c):
    global roblox_client
    roblox_client = c

class RobloxClient:
    def __init__(self, api_key: str, username: str):
        self.username = username
        self.session = requests.Session()
        self.session.headers.update({
            "x-api-key": api_key,
            "Content-Type": "application/json",
        })

        _set_client(self)
        self._update_id()
    
    def _update_id(self):
        r = requests.post("https://users.roblox.com/v1/usernames/users", json={
            "usernames": [self.username],
            "excludeBannedUsers": False
        })

        try:
            r.raise_for_status()
            data = r.json().get("data", [])

            if not data:
                return
            self.user_id = data[0]["id"]
        except:
            log("err", "Error occured when setting up Roblox client")

    def get(self, path: str, prefix="apis", **kwargs) -> requests.Response:
        return self.session.get(f"https://{prefix}.roblox.com{path}", timeout=30, **kwargs)

    def patch(self, path: str, prefix="apis", **kwargs) -> requests.Response:
        return self.session.patch(f"https://{prefix}.roblox.com{path}", timeout=30, **kwargs)

    def post(self, path: str, prefix="apis", **kwargs) -> requests.Response:
        return self.session.post(f"https://{prefix}.roblox.com{path}", timeout=30, **kwargs)

    def delete(self, path: str, prefix="apis", **kwargs) -> requests.Response:
        return self.session.delete(f"https://{prefix}.roblox.com{path}", timeout=30, **kwargs)

def confirm(prompt: str, default: bool | None = None) -> bool:
    if default is True:
        suffix = " [Y/n] "
    elif default is False:
        suffix = " [y/N] "
    else:
        suffix = " [y/n] "

    while True:
        answer = input(f"{col.Back.WHITE}{col.Fore.BLACK} CONFIRM {col.Back.RESET}{col.Fore.RESET} " + prompt + suffix).strip().lower()

        if not answer:
            if default is not None:
                return default
        elif answer in ("y", "yes"):
            return True
        elif answer in ("n", "no"):
            return False

        log("WARN", "Please enter y or n.")

def log(t=["info", "warn", "err"], content=""):
    if t == "warn":
        print(f"{col.Back.YELLOW} WARN {col.Back.RESET} {content}")
    elif t == "err":
        print(f"{col.Back.RED} ERR {col.Back.RESET} {content}")
    elif t == "info":
        print(f"{col.Back.BLUE} INFO {col.Back.RESET} {content}")

def get_key():
    api_key = None
    username = get_config_value("username")

    try:
        parsed = json.loads(keyring.get_password("rocli", "default" if not username else username))
        api_key = parsed["value"]
    except Exception as err:
        log("err", f"Error occured when trying to parse API key: {err}")
    return api_key, username