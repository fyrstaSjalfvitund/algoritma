"""MediFlow - command-line menu.   py main.py [data_dir] [modules...]   e.g. py main.py ../data_small 1 2 5"""
import os, sys
import util

args = sys.argv[1:]
if args and os.path.isdir(args[0]):
    util.DATA = args.pop(0)

MODULES = {'1': ('Patient registry', 'm1'), '2': ('ER triage', 'm2'), '3': ('Clinical tools', 'm3'),
           '4': ('Timeline and referral loops', 'm4'), '5': ('Lab results engine', 'm5'),
           '6': ('Outbreak tracker', 'm6'), '7': ('Campus network and org chart', 'm7'),
           '8': ('Pharmacy, data exchange, genomics', 'm8')}


def run_module(key):
    title, mod = MODULES[key]
    print('\n' + '=' * 70 + f'\nModule {key}: {title}\n' + '=' * 70)
    __import__(mod).run()


if args:
    for k in args:
        run_module(k)
else:
    while True:
        print('\nMediFlow  (data: %s)' % os.path.abspath(util.DATA))
        for k, (t, _) in MODULES.items():
            print(f'  {k}  {t}')
        print('  a  all modules      q  quit')
        c = input('> ').strip().lower()
        if c == 'q':
            break
        for k in (MODULES if c == 'a' else [c] if c in MODULES else []):
            run_module(k)
