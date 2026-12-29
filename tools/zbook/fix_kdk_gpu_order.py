#!/usr/bin/env python3
"""Install the Kaby post-KDK/pre-KC source correction; never edit an image/EFI."""
import argparse
import hashlib
from pathlib import Path
import subprocess

PIN='b3367205d7244fb4289a186cb487fea3f3a40235'
ANCHOR='    ditto --rsrc --extattr --acl "$WORK/kdk-intel" "$SYSTEM/System/Library/Extensions"\n'
MARKER='# HAO Kaby post-KDK/pre-KC finalization v1'
END='# End HAO Kaby post-KDK/pre-KC finalization'


def hook():
    here=Path(__file__).resolve().parent
    body='\n'.join((here/n).read_text() for n in ('compiler_fix.py','finalize_kaby_gpu.py'))
    return ('    '+MARKER+'\n'
            '    "$PYTHON" -I -B - "$EXTENSIONS_ARTIFACT" "$SYSTEM" "$DONOR_CLI" <<\'HAO_KABY_FINALIZE\'\n'+
            body+'\nfinalize(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))\n'
            'HAO_KABY_FINALIZE\n    '+END+'\n')


def patch(hao,apply=False):
    actual=subprocess.check_output(['git','-C',str(hao),'rev-parse','HEAD'],text=True).strip()
    if actual!=PIN:raise ValueError('Expected the pinned HAO source')
    path=hao/'pipeline/stages/golden-pristine.sh';text=path.read_text();expected=hook()
    if expected in text:
        if text.count(expected)!=1:raise ValueError('Duplicate finalization hook')
        return False
    if MARKER in text or END in text:raise ValueError('A different finalization hook exists; preserved for review')
    if text.count(ANCHOR)!=1:raise ValueError('Expected exactly one pinned KDK merge')
    if not apply:raise ValueError('Missing post-KDK/pre-KC correction; run this source helper with --apply before staging')
    backup=path.with_name(path.name+'.before-kaby-post-kdk')
    if backup.exists():raise ValueError('Source backup exists; preserved')
    backup.write_text(text);path.write_text(text.replace(ANCHOR,ANCHOR+expected))
    return True


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--hao',type=Path,required=True);p.add_argument('--apply',action='store_true')
    a=p.parse_args()
    try:
        changed=patch(a.hao.resolve(),a.apply)
        print('PASS: post-KDK/pre-KC source correction '+('installed' if changed else 'already current'))
        print('No image, Runtime, source role, EFI or boot setting changed.')
    except (OSError,ValueError,subprocess.CalledProcessError) as e:p.exit(1,'STOP: '+str(e)+'\n')
