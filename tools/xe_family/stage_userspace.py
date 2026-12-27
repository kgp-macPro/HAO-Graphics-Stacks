#!/usr/bin/env python3
"""Build local Golden Gate Xe userspace from exact released package inputs.

No installed paths are written. Three OS/ABI companions are adapted in a copy;
native API/descriptor checks and complete backend hash comparisons remain.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from macho_read import Image

BASE=Path('Library/GPUBundles')
ADAPTER=BASE/'XeCompilerAdapter.bundle/Contents/MacOS/adapter.dylib'
IMPOSTOR=BASE/'AppleIntelTGLGraphicsMTLDriver.bundle/Contents/MacOS/impostor.dylib'
VA=BASE/'AppleIntelTGLGraphicsVADriver.bundle/Contents/MacOS/TGLVA'
INPUTS={
 ADAPTER:'86e952ba60f3ccabe555b6586e2445b21eaff2f76ba2a7b92054673f8cca382f',
 IMPOSTOR:'cd415a30e111d9ad48e6dd1936d848c1e809821aa3770c93ae7c759a4454567c',
 VA:'390991b3a0467c0f98992b90e2ec64b0218b551d3348fc54cc03df15aaf46500',
}
PASS_OLD=b'r^{MTLRenderPassDescriptorPrivate=@@QQQccccQQQ(?=QQ)QQ[8{?=ff}]Q@@cqc}16@0:8'
PASS_NEW=PASS_OLD.replace(b'Q@@cqc}',b'Q@@cqcc}')

def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def run(*command):
    r=subprocess.run([str(x) for x in command],capture_output=True,text=True)
    if r.returncode:raise ValueError(f'{command[0]} failed: {r.stderr[-1800:]}')
    return r.stdout

def edit(data,image,address,before,after,changes,label):
    if len(before)!=len(after):raise ValueError('in-place length differs')
    off=image.offset(address,len(before))
    if data[off:off+len(before)]!=before:raise ValueError('input instruction differs: '+label)
    data[off:off+len(before)]=after
    changes.append({'purpose':label,'vm_address':hex(address),'before':before.hex(),'after':after.hex()})

def jump_if_not_equal(site,target):
    return b'\x0f\x85'+struct.pack('<i',target-(site+6))

def patch(root,route):
    changes={}
    for relative,digest in INPUTS.items():
        path=root/relative
        if sha(path)!=digest:raise ValueError('released input hash differs: '+str(relative))
        image=Image(path.read_bytes());data=bytearray(image.data);items=[]
        if relative==ADAPTER:
            address,original=image.function('_xe_compiler_route')
            if address!=0x19d0 or len(original)!=0x120 or len(route)>len(original):
                raise ValueError('compiler route layout differs')
            edit(data,image,address,original,route+b'\x90'*(len(original)-len(route)),items,
                 'explicit 27.2.0 native AIR route; old 21-25 routes retained')
        elif relative==IMPOSTOR:
            edit(data,image,0xba1,b'\x83\xfa\x06',b'\x83\xfa\x02',items,'archive minor 2')
            edit(data,image,0xba4,b'\x0f\x82',b'\x0f\x85',items,'archive exact minor equality')
            address=0xbb3;before=image.read(address,0xbcd-address)
            guard=b'\x83\xf8\x1b'+jump_if_not_equal(address+3,0xad0)+b'\x85\xff'+jump_if_not_equal(address+11,0xad0)
            edit(data,image,address,before,guard+b'\x90'*(len(before)-len(guard)),items,
                 'archive exact Golden Gate 27.2.0; original parser and native-client checks retained')
            address=0x1206
            guard=(b'\x83\xf9\x1b'+jump_if_not_equal(address+3,0x1128)+
                   b'\x83\xfa\x02'+jump_if_not_equal(address+12,0x1128)+
                   b'\x09\xf7'+jump_if_not_equal(address+20,0x1128))
            original=image.read(address,0x1221-address)
            edit(data,image,address,original,guard+b'\x90'*(len(original)-len(guard)),items,
                 'descriptor exact 27.2.0 and zero terminator; native ABI checks retained')
            string_section=image.section('__cstring')
            strings=image.read(string_section['addr'],string_section['size'])
            if strings.count(PASS_OLD+b'\0')!=1:raise ValueError('original RenderPass encoding differs')
            old=string_section['addr']+strings.index(PASS_OLD+b'\0')
            # The extra trailing char occupies existing alignment padding. The
            # native descriptor remains 0xd0 bytes; the adapter's legacy copy
            # remains 0xc0. Keep every other type and descriptor-size guard.
            padding=(32+struct.unpack_from('<I',data,20)[0]+7)&~7
            first=min(s['offset'] for s in image.sections if s['offset'])
            if padding+len(PASS_NEW)+1>first or any(data[padding:padding+len(PASS_NEW)+1]):
                raise ValueError('no verified zero padding for the new exact type string')
            data[padding:padding+len(PASS_NEW)+1]=PASS_NEW+b'\0'
            fn,body=image.function('_installTahoeDescriptorCompatibility')
            references=[]
            for i in range(len(body)-6):
                if body[i:i+3]==b'\x48\x8d\x35' and fn+i+7+struct.unpack_from('<i',body,i+3)[0]==old:
                    references.append(fn+i)
            if len(references)!=1:raise ValueError('RenderPass type pointer is not unique')
            at=references[0]
            edit(data,image,at,image.read(at,7),b'\x48\x8d\x35'+struct.pack('<i',padding-(at+7)),items,
                 'exact observed Golden Gate RenderPass type; unchanged prefix, size and legacy copy')
            items.append({'purpose':'new exact type string in unused header padding',
                          'file_offset':padding,'value':PASS_NEW.decode()})
        else:
            address=0x3048
            guard=(b'\x83\xf8\x1b'+jump_if_not_equal(address+3,0x31e1)+
                   b'\x83\xfa\x02'+jump_if_not_equal(address+12,0x31e1)+
                   b'\x09\xcf'+jump_if_not_equal(address+20,0x31e1))
            original=image.read(address,0x3062-address)
            edit(data,image,address,original,guard,items,
                 'VA exact 27.2.0 and zero terminator; image and client checks retained')
        # Give changed code a deterministic identity, distinct from upstream.
        if 0x1b in image.commands:
            pos,_=image.commands[0x1b];uuid=bytearray(hashlib.sha256(data).digest()[:16])
            uuid[6]=(uuid[6]&15)|0x50;uuid[8]=(uuid[8]&63)|0x80
            data[pos+8:pos+24]=uuid
        path.write_bytes(data);changes[str(relative)]=items
    return changes

def sign_with_pins(root,original_hashes):
    images={str(p.relative_to(root)):p for p in root.rglob('*')
            if p.is_file() and not p.is_symlink() and p.read_bytes()[:4]==bytes.fromhex('cffaedfe')}
    # Find whole-file content pins in the original code/data. Re-sign dependencies
    # first, then update the same complete-file hash expected by each consumer.
    # Checks and algorithms are retained, never bypassed or changed to prefixes.
    graph={name:{} for name in images}
    for consumer,path in images.items():
        data=path.read_bytes()
        for dependency,digest in original_hashes.items():
            if dependency in images and dependency!=consumer:
                value=bytes.fromhex(digest)
                if value in data:graph[consumer][dependency]=value
    seals={name:set() for name in images}
    import plistlib
    for bundle in (root/BASE).iterdir():
        info=bundle/'Contents/Info.plist'
        if not info.is_file():continue
        executable=plistlib.loads(info.read_bytes()).get('CFBundleExecutable')
        if not executable:continue
        main=str((bundle/'Contents/MacOS'/executable).relative_to(root))
        if main in images:
            seals[main]={name for name in images if name!=main and images[name].is_relative_to(bundle)}
    signed=set();visiting=set();records={}
    def sign(name):
        if name in signed:return
        if name in visiting:raise ValueError('cyclic whole-file pins')
        visiting.add(name)
        for dep in set(graph[name])|seals[name]:sign(dep)
        path=images[name];image=Image(path.read_bytes());before_text=image.read(image.section('__text')['addr'],image.section('__text')['size'])
        data=bytearray(image.data);pins=[]
        for dep,old in graph[name].items():
            new=bytes.fromhex(sha(images[dep]));count=data.count(old)
            if count!=1:raise ValueError('non-unique complete-file pin: '+name+' -> '+dep)
            data=data.replace(old,new);pins.append({'dependency':dep,'sha256':new.hex()})
        path.write_bytes(data)
        run('/usr/bin/codesign','--force','--sign','-','--timestamp=none','--signature-size','0',path)
        after=Image(path.read_bytes());s=after.section('__text')
        if after.read(s['addr'],s['size'])!=before_text:
            raise ValueError('signing/content-pin update changed executable code: '+name)
        records[name]={'sha256':sha(path),'complete_file_pins':pins,'code_unchanged_during_signing':True}
        visiting.remove(name);signed.add(name)
    for name in images:sign(name)
    for bundle in sorted((p for p in (root/BASE).iterdir() if (p/'Contents/Info.plist').is_file()),reverse=True):
        run('/usr/bin/codesign','--force','--sign','-','--timestamp=none','--signature-size','0',bundle)
        run('/usr/bin/codesign','--verify','--deep','--strict',bundle)
    for name,path in images.items():
        run('/usr/bin/codesign','--verify','--strict',path)
        records[name]['sha256']=sha(path)
    # Enclosing bundle sealing must not silently invalidate a consumer's hash.
    for consumer,deps in graph.items():
        data=images[consumer].read_bytes()
        for dep in deps:
            if bytes.fromhex(sha(images[dep])) not in data:
                raise ValueError('bundle sealing changed a pinned dependency: '+dep)
    return records

def build(args):
    if os.geteuid()==0:raise ValueError('run without sudo')
    if args.output.exists():raise ValueError('output already exists')
    for source in (args.common,args.tahoe):
        if not (source/BASE).is_dir():raise ValueError('expanded upstream payload missing')
        if args.output.resolve().is_relative_to(source.resolve()) or source.resolve().is_relative_to(args.output.resolve()):
            raise ValueError('output overlaps input')
    args.output.mkdir(parents=True)
    for source in (args.common,args.tahoe):
        shutil.copytree(source/BASE,args.output/BASE,dirs_exist_ok=True,symlinks=True)
    original={str(p.relative_to(args.output)):sha(p) for p in args.output.rglob('*') if p.is_file() and not p.is_symlink()}
    route=Image(args.route_object.read_bytes());section=route.section('__text')
    if section['relocations']:raise ValueError('replacement compiler route has relocations')
    _,code=route.function('_hao_xe_compiler_route')
    changes=patch(args.output,code)
    signed=sign_with_pins(args.output,original)
    record={'target':'Shared XeD GG2 / 26B131; exact target constrained by kernel role and RenderBox guards','status':'offline userspace candidate; physical Xe result pending',
            'input_sha256':original,'functional_changes':changes,'signed_images':signed,
            'output_sha256':{str(p.relative_to(args.output)):sha(p) for p in args.output.rglob('*') if p.is_file() and not p.is_symlink()},
            'new_renderpass_tail_feature':'not represented by the legacy TGL copy; hardware/workload qualification pending',
            'installed_system_efi_snapshot_changes':False}
    (args.output/'userspace-record.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
    print('PASS: staged Xe Golden Gate userspace; strict signatures and complete-file dependency pins')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ('common','tahoe','route-object','output'):cli.add_argument('--'+name,dest=name.replace('-','_'),type=Path,required=True)
    try:build(cli.parse_args())
    except (OSError,ValueError) as error:cli.exit(1,f'STOP: {error}\n')
