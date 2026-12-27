#!/usr/bin/env python3
"""Read-only Xe UUID membership proof for the final Boot/System collections."""
import argparse
import json
from pathlib import Path
import struct
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from macho_read import Image

IDS={'com.apple.driver.AppleIntelTGLGraphics':'AppleIntelTGLGraphics',
     'com.apple.driver.AppleIntelTGLGraphicsFramebuffer':'AppleIntelTGLGraphicsFramebuffer',
     'org.b00t0x.AppleIntelTGLCompat':'AppleIntelTGLCompat'}

def commands(data,base=0):
 if len(data)<base+32 or struct.unpack_from('<II',data,base)!=(0xfeedfacf,0x1000007):raise ValueError('not thin x86_64 Mach-O')
 n,length=struct.unpack_from('<II',data,base+16);cursor=base+32;end=cursor+length
 if end>len(data):raise ValueError('load command table truncated')
 for _ in range(n):
  if cursor+8>end:raise ValueError('command truncated')
  cmd,size=struct.unpack_from('<II',data,cursor)
  if size<8 or cursor+size>end:raise ValueError('command bounds differ')
  yield cmd,cursor,size
  cursor+=size
 if cursor!=end:raise ValueError('command table length differs')

def uuid(data,base=0):
 values=[data[off+8:off+24].hex() for cmd,off,size in commands(data,base) if cmd==0x1b and size==24]
 if len(values)!=1:raise ValueError('one UUID required')
 return values[0]

def members(path):
 data=path.read_bytes()
 if len(data)<16 or struct.unpack_from('<I',data,12)[0]!=12:raise ValueError('expected MH_FILESET')
 result={}
 for cmd,off,size in commands(data):
  if cmd!=0x80000035:continue
  if size<32:raise ValueError('fileset entry truncated')
  fileoff=struct.unpack_from('<Q',data,off+16)[0];nameoff=struct.unpack_from('<I',data,off+24)[0]
  if nameoff<32 or nameoff>=size:raise ValueError('fileset name offset differs')
  raw=data[off+nameoff:off+size]
  if b'\0' not in raw:raise ValueError('unterminated fileset name')
  name=raw.split(b'\0',1)[0].decode('ascii')
  if name in result:raise ValueError('duplicate fileset identifier')
  result[name]=uuid(data,fileoff)
 return result

def check(a):
 root=a.candidate/'kernel/extensions-role/payload/extensions/System/Library/Extensions'
 expected={ident:uuid((root/(name+'.kext')/'Contents/MacOS'/name).read_bytes()) for ident,name in IDS.items()}
 found={};allmembers={}
 for path in a.collection:
  rows=members(path);allmembers[str(path)]=rows
  for ident,want in expected.items():
   if ident in rows:
    if ident in found:raise ValueError('Xe member duplicated across collections: '+ident)
    if rows[ident]!=want:raise ValueError('embedded Xe UUID differs: '+ident)
    found[ident]=str(path)
 if set(found)!=set(expected):raise ValueError('missing Xe collection members: '+', '.join(set(expected)-set(found)))
 report={'expected_xe_uuid':expected,'found':found,'collections':allmembers,
         'scope':'final collection membership/UUID only; no boot or loaded-driver result'}
 if a.report:a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print('PASS: all three exact Xe UUIDs present once across the supplied collections')
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--candidate',type=Path,required=True)
 p.add_argument('--collection',type=Path,action='append',required=True);p.add_argument('--report',type=Path)
 try:check(p.parse_args())
 except (OSError,ValueError,KeyError,struct.error) as e:p.exit(1,'STOP: '+str(e)+'\n')
