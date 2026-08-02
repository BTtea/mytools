#!/usr/bin/env python3

"""
PHP disable_functions bypass checker

Based on:
https://github.com/teambi0s/dfunc-bypasser
"""

import argparse
import requests
import re


# =====================
# Color
# =====================

class Colors:
    RESET = "\033[0m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    WHITE = "\033[37m"


# =====================
# Dangerous functions
# =====================

DANGEROUS_FUNCTIONS = {

    # pcntl
    "pcntl_alarm",
    "pcntl_fork",
    "pcntl_waitpid",
    "pcntl_wait",
    "pcntl_wifexited",
    "pcntl_wifstopped",
    "pcntl_wifsignaled",
    "pcntl_wifcontinued",
    "pcntl_wexitstatus",
    "pcntl_wtermsig",
    "pcntl_wstopsig",
    "pcntl_signal",
    "pcntl_signal_get_handler",
    "pcntl_signal_dispatch",
    "pcntl_get_last_error",
    "pcntl_strerror",
    "pcntl_sigprocmask",
    "pcntl_sigwaitinfo",
    "pcntl_sigtimedwait",
    "pcntl_exec",
    "pcntl_getpriority",
    "pcntl_setpriority",
    "pcntl_async_signals",


    # Command execution
    "system",
    "exec",
    "shell_exec",
    "passthru",
    "popen",
    "proc_open",


    # Logging / file
    "error_log",
    "syslog",
    "mail",
    "symlink",
    "link",

    # PHP old version
    "dl",
}


FUNCTION_NOTE = {

    "link": "(Windows)",
    "dl": "(PHP 5.3.0 ~ 7.0.0)"

}


# =====================
# Extension checks
# =====================

EXTENSIONS = {

    "mbstring.ini": {
        "name": "mbstring",
        "functions": [
            "mb_send_mail"
        ]
    },

    "imap.ini": {
        "name": "imap",
        "functions": [
            "imap_open",
            "imap_mail"
        ]
    },

    "libvirt-php.ini": {
        "name": "libvirt",
        "functions": [
            "libvirt_connect"
        ]
    },

    "gnupg.ini": {
        "name": "gnupg",
        "functions": [
            "gnupg_init"
        ]
    },

    "imagick.ini": {
        "name": "imagick",
        "functions": []
    }

}



# =====================
# Argument
# =====================

def parse_args():

    parser = argparse.ArgumentParser(
        description="Check PHP disable_functions configuration"
    )


    group = parser.add_mutually_exclusive_group(
        required=True
    )


    group.add_argument(
        "--url",
        help="phpinfo URL"
    )


    group.add_argument(
        "--file",
        help="Local phpinfo file"
    )


    return parser.parse_args()



# =====================
# Load phpinfo
# =====================

def load_phpinfo(args):

    if args.url:

        r = requests.get(
            args.url,
            timeout=10
        )

        r.raise_for_status()

        return r.text


    with open(
        args.file,
        encoding="utf-8",
        errors="ignore"
    ) as f:

        return f.read()



# =====================
# Parse phpinfo
# =====================

def extract_setting(data, name):

    pattern = (
        rf"{name}"
        r".*?"
        r'<td class="v">(.*?)</td>'
    )


    result = re.search(
        pattern,
        data,
        re.I | re.S
    )


    if result:

        return (
            result.group(1)
            .replace("&nbsp;", "")
            .strip()
        )


    return ""



def get_disabled_functions(data):

    value = extract_setting(
        data,
        "disable_functions"
    )


    if not value:
        return []


    return [
        x.strip()
        for x in value.split(",")
        if x.strip()
    ]



def get_disabled_classes(data):

    value = extract_setting(
        data,
        "disable_functions"
    )


    if not value:
        return []


    return [
        x.strip()
        for x in value.split(",")
        if x.strip()
    ]



# =====================
# Extension detection
# =====================

def detect_extensions(data):

    modules = []
    functions = []


    for keyword, info in EXTENSIONS.items():

        if keyword in data:

            modules.append(
                info["name"]
            )

            functions.extend(
                info["functions"]
            )


    return modules, functions



# =====================
# Output
# =====================

def print_functions(functions):

    for func in functions:

        note = FUNCTION_NOTE.get(
            func,
            ""
        )


        if note:

            print(
                f"{Colors.GREEN}"
                f"{func} "
                f"{Colors.WHITE}{note}"
                f"{Colors.RESET}"
            )

        else:

            print(
                f"{Colors.GREEN}"
                f"{func}"
                f"{Colors.RESET}"
            )



# =====================
# Main
# =====================

def main():

    args = parse_args()


    phpinfo = load_phpinfo(args)


    disabled_functions = get_disabled_functions(
        phpinfo
    )


    disabled_classes = get_disabled_classes(
        phpinfo
    )


    modules, extension_functions = detect_extensions(
        phpinfo
    )


    check_list = (
        DANGEROUS_FUNCTIONS |
        set(extension_functions)
    )


    exploitable = sorted(
        [
            x
            for x in check_list
            if x not in disabled_functions
        ]
    )


    print()


    if exploitable:

        print(
            f"{Colors.RED}"
            "[+] Dangerous functions not disabled:"
            f"{Colors.RESET}"
        )

        print_functions(
            exploitable
        )


    else:

        print(
            f"{Colors.GREEN}"
            "[+] disable_functions looks strong"
            f"{Colors.RESET}"
        )



    print()


    if modules:

        print(
            f"{Colors.YELLOW}"
            "[+] Dangerous extensions detected:"
            f"{Colors.RESET}"
        )


        for m in modules:

            print(
                f"{Colors.YELLOW}"
                f" - {m}"
                f"{Colors.RESET}"
            )



    if "imagick" in modules:

        print(
            f"\n{Colors.RED}"
            "[!] imagick detected:"
            " possible LD_PRELOAD bypass"
            f"{Colors.RESET}"
        )



    if "PHP-FPM" in phpinfo:

        print(
            f"\n{Colors.YELLOW}"
            "[!] PHP-FPM detected:"
            " check stream_socket_client,"
            " fsockopen,"
            " stream_socket_sendto"
            f"{Colors.RESET}"
        )

    if disabled_classes:
        print(
            f"\n{Colors.BLUE}"
            "[+] Disabled classes:"
            f"{Colors.RESET}"
        )
        print(", ".join(disabled_classes))
    print(Colors.RESET,end="")

if __name__ == "__main__":
    main()
