#!/usr/bin/env python3
"""Read-only inventory/signature checks; never loads a driver or probes a GPU."""
import argparse, hashlib, json, os, stat, struct, subprocess
from pathlib import Path

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def inventory(root):
    result=[]
    for p in sorted(root.rglob('*')):
        name=p.relative_to(root).as_posix()
        st=p.lstat()
        row={'path':name,'mode':f'{stat.S_IMODE(st.st_mode):04o}'}
        if p.is_symlink():
            row.update(type='symlink',target=os.readlink(p))
            target=(p.parent/os.readlink(p)).resolve()
            if not target.is_relative_to(root.resolve()): raise ValueError('escaping link: '+name)
        elif p.is_dir(): row['type']='directory'
        elif p.is_file():
            if st.st_nlink!=1: raise ValueError('hardlinked payload: '+name)
            row.update(type='file',size=st.st_size,sha256=sha(p))
        else: raise ValueError('special file: '+name)
        result.append(row)
    return result

def commands(data,base=0):
    if data[base:base+8]!=struct.pack('<II',0xfeedfacf,0x1000007):
        raise ValueError('expected thin x86_64 Mach-O')
    n,length=struct.unpack_from('<II',data,base+16)
    cursor=base+32; end=cursor+length
    if end>len(data): raise ValueError('truncated load commands')
    for _ in range(n):
        if cursor+8>end: raise ValueError('truncated command')
        cmd,size=struct.unpack_from('<II',data,cursor)
        if size<8 or cursor+size>end: raise ValueError('invalid command size')
        yield cmd,cursor,size
        cursor+=size
    if cursor!=end: raise ValueError('command count/size mismatch')

def uuid(data,base=0):
    # Lilu's official archive carries i386 and x86_64; retain it unchanged and
    # select the x86_64 slice when checking its linked member identity.
    if base==0 and data[:4]==b'\xca\xfe\xba\xbe':
        count=struct.unpack_from('>I',data,4)[0]
        if count>64 or 8+20*count>len(data): raise ValueError('bad fat header')
        slices=[]
        for i in range(count):
            cpu,sub,offset,size,align=struct.unpack_from('>IIIII',data,8+20*i)
            if offset+size>len(data): raise ValueError('fat slice out of bounds')
            if cpu==0x1000007:slices.append(offset)
        if len(slices)!=1: raise ValueError('one x86_64 slice required')
        base=slices[0]
    values=[data[off+8:off+24].hex() for cmd,off,size in commands(data,base) if cmd==0x1b and size==24]
    if len(values)!=1: raise ValueError('one Mach-O UUID required')
    return values[0]

def members(path):
    data=path.read_bytes()
    if struct.unpack_from('<I',data,12)[0]!=12: raise ValueError('expected MH_FILESET')
    rows={}
    for cmd,off,size in commands(data):
        if cmd!=0x80000035: continue
        if size<32: raise ValueError('truncated fileset entry')
        pos=struct.unpack_from('<Q',data,off+16)[0]
        nameoff=struct.unpack_from('<I',data,off+24)[0]
        if not 32<=nameoff<size: raise ValueError('bad fileset name offset')
        raw=data[off+nameoff:off+size]
        if b'\0' not in raw: raise ValueError('unterminated fileset name')
        name=raw.split(b'\0',1)[0].decode('ascii')
        if name in rows: raise ValueError('duplicate fileset ID')
        rows[name]=uuid(data,pos)
    return rows
