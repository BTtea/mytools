# script from https://github.com/teambi0s/dfunc-bypasser
import argparse
import requests

parser = argparse.ArgumentParser()
parser.add_argument("--url", help="PHPinfo URL: eg. https://example.com/phpinfo.php")
parser.add_argument("--file", help="PHPinfo localfile path: eg. dir/phpinfo")

args = parser.parse_args()

if (args.url):
    url = args.url
    phpinfo = requests.get(url).text

elif (args.file):
    phpinfofile = args.file
    phpinfo = open(phpinfofile, 'r').read()

else:
    parser.print_help()
    exit()

class colors:
    reset='\033[0m'
    red='\033[31m'
    green='\033[32m'
    orange='\033[33m'
    blue='\033[34m'
    white='\033[37m'

modules = []
inp = []

inp = phpinfo.split('disable_functions</td><td class="v">')[1].split("</")[0].replace('&nbsp;','').split(',')

print(inp)

dangerous_functions = [
    'pcntl_alarm', 'pcntl_fork', 'pcntl_waitpid', 'pcntl_wait', 'pcntl_wifexited',
    'pcntl_wifstopped', 'pcntl_wifsignaled', 'pcntl_wifcontinued', 'pcntl_wexitstatus',
    'pcntl_wtermsig', 'pcntl_wstopsig', 'pcntl_signal', 'pcntl_signal_get_handler',
    'pcntl_signal_dispatch', 'pcntl_get_last_error', 'pcntl_strerror',
    'pcntl_sigprocmask', 'pcntl_sigwaitinfo', 'pcntl_sigtimedwait', 'pcntl_exec',
    'pcntl_getpriority', 'pcntl_setpriority', 'pcntl_async_signals', 'error_log',
    'system', 'exec', 'shell_exec', 'popen', 'proc_open', 'passthru',
    f'link {colors.white}(Windows){colors.green}','symlink', 'syslog',
    f'dl {colors.white}(5.3.0~7.0.0){colors.green}', 'mail'
]

if ("mbstring.ini" in phpinfo):
    modules += ['mbstring']
    dangerous_functions += ['mb_send_mail']

if ("imap.ini" in phpinfo):
    modules += ['imap']
    dangerous_functions += ['imap_open', 'imap_mail']

if ("libvirt-php.ini" in phpinfo):
    modules += ['libvert']
    dangerous_functions += ['libvirt_connect']

if ("gnupg.ini" in phpinfo):
    modules += ['gnupg']
    dangerous_functions += ['gnupg_init']

if ("imagick.ini" in phpinfo):
    modules += ['imagick']

exploitable_functions = []

for i in dangerous_functions:
    if i not in inp:
        print(i)
        exploitable_functions.append(i)

if len(exploitable_functions) == 0:
    print('\nThe disable_functions seems strong')

else:
    print(f'\n{colors.red}Please add the following functions in your disable_functions option: {colors.green}')
    print('\n'.join(exploitable_functions))

if ("imagick" in modules):
    print(f'\n{colors.orange}PHP-imagick module is present. It can be exploited using LD_PRELOAD method')

if ("PHP-FPM"):
    print(f"\n{colors.orange}If PHP-FPM is there stream_socket_sendto,stream_socket_client,fsockopen can also be used to be exploit by poisoning the request to the unix socket")

print(colors.reset,end='')
