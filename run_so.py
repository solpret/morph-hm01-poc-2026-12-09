import subprocess, sys, os
os.chdir('/home/hatch/workspace/bug-hunt-learn/notes/scratch-morph-h-m-01-poc-2026-12-09/poc')
brief = open('so-brief.md', encoding='utf-8').read()
print('brief bytes:', len(brief.encode()), flush=True)
r = subprocess.run([sys.executable, '/home/hatch/workspace/bug-hunt-learn/notes/scratch-morph-fase1-2026-12-07/nim600.py',
    'chat', '--model', 'nvidia/nemotron-3-ultra-550b-a55b', '--prompt', brief, '--max-tokens', '12000'],
    capture_output=True, text=True, timeout=900)
open('so-nim.txt','w').write('RC='+str(r.returncode)+'\nSTDOUT:\n'+r.stdout+'\nSTDERR:\n'+r.stderr)
print('NIM done rc=', r.returncode, 'out_len=', len(r.stdout), flush=True)
r = subprocess.run([sys.executable, '/home/hatch/workspace/custom-connectors/custom.cohere/bin/cohere.py',
    'chat', '--model', 'command-a-03-2025', '--prompt', brief, '--max-tokens', '4000'],
    capture_output=True, text=True, timeout=600)
open('so-cohere.txt','w').write('RC='+str(r.returncode)+'\nSTDOUT:\n'+r.stdout+'\nSTDERR:\n'+r.stderr)
print('COHERE done rc=', r.returncode, 'out_len=', len(r.stdout), flush=True)
