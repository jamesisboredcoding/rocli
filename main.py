import argparse
import requests
import cmds.utils as utils

from cmds import key
from dotenv import load_dotenv

def main():
    parser = argparse.ArgumentParser("RoCLI", description="CLI tool for accessing Roblox services", argument_default="-h")
    sub_parsers = parser.add_subparsers(dest="command")

    ping_cmd = sub_parsers.add_parser("ping", help="Test connection to Roblox servers")

    key_cmd = sub_parsers.add_parser("key", help="Configure API key")
    key_cmd.add_argument("subcommand", type=str, choices=["set", "rm", "check"])
    key_cmd.add_argument("-v", "--value", help="Roblox API key", type=str)
    key_cmd.add_argument("-u", "--username", help="Your Roblox account username", type=str)

    args = parser.parse_args()
    api_key, username = utils.get_key()

    if not utils.roblox_client:
        utils._set_client(utils.RobloxClient(api_key, username))

    if not args.command:
        parser.print_help()
        return

    if args.command == "key": key.main(args)
    if args.command == "ping":
        response = utils.roblox_client.get(f"/v2/users/{utils.roblox_client.user_id}/games", "games")
        try:
            response.raise_for_status()
            if response.status_code == 200:
                utils.log("info", "Connection OK")
        except requests.HTTPError:
            utils.log("warn", f"Could not connect to Roblox, code: {response.status_code}")

if __name__ == "__main__":
    load_dotenv()
    main()