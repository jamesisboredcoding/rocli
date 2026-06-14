import keyring
import json
import cmds.utils as utils

def main(args):
    username = "default" if not args.username else args.username
    if args.subcommand == "set":
        try:
            if not args.value or not args.username:
                utils.log("warn", "Must specify 'value' and 'username' arguments")
                return
            
            stored_key = keyring.get_password("rocli", username)
            if stored_key:
                stored_key = json.loads(stored_key)
                stored_key = stored_key["value"]

                if not utils.confirm(f"API key already exists ({stored_key[:16]}...), do you wish to overwrite?", default=True):
                    return
                
            utils.set_config_value("username", username)
            keyring.set_password("rocli", username, json.dumps({ "value": args.value, "user": username }))
            utils.log("info", "Successfully set API key")
        except:
            utils.log("err", "Error occuredf when updating API key")
    elif args.subcommand == "check":
        username = utils.get_config_value("username")
        try:
            stored_key = keyring.get_password("rocli", username)
            if stored_key:
                stored_key = json.loads(stored_key)
                stored_key = stored_key["value"]
            
            utils.log("info", f"API key has been set: {stored_key[:16]}..." if stored_key else f"No API key has been set")
        except:
            utils.log("err", "Error occured when checking API key")
    elif args.subcommand == "rm":
        username = utils.get_config_value("username")
        try:
            keyring.delete_password("rocli", username)
            utils.log("info", "API key successfully removed")
        except keyring.errors.PasswordDeleteError:
            utils.log("err", "No stored API key found")