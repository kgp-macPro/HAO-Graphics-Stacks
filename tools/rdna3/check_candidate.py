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

def check(candidate):
    record=json.loads((candidate/'manifest.json').read_text())
    if inventory(candidate/'payload')!=record['entries']: raise ValueError('payload inventory differs')
    machos=[];shaders=[]
    for p in (candidate/'payload').rglob('*'):
        if not p.is_file() or p.is_symlink(): continue
        data=p.read_bytes()
        # Native Metal archives may use a fat Mach-O container with Apple-GPU
        # CPU types. They are pinned shader resources, not x86 host binaries.
        if p.suffix=='.metallib':
            shaders.append({'path':str(p.relative_to(candidate/'payload')),'sha256':sha(p)})
            continue
        if data[:4] in (b'\xcf\xfa\xed\xfe',b'\xca\xfe\xba\xbe',b'\xbe\xba\xfe\xca'):
            ident=uuid(data)
            subprocess.run(['/usr/bin/codesign','--verify','--strict',str(p)],check=True,
                           stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            machos.append({'path':str(p.relative_to(candidate/'payload')),'uuid':ident})
    bundles=[candidate/'payload/efi/OC/Kexts/AMDRadeonRDNA4.kext',
             candidate/'payload/data/Library/GPUBundles/AMDRadeonRDNA4MTLDriver.bundle']
    scoped=candidate/'payload/system/System/Library/PrivateFrameworks/RenderBox.framework'
    if scoped.exists():bundles.append(scoped)
    for b in bundles:
        subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',str(b)],check=True,
                       stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    report={'inventory':'PASS','mach_o':machos,'strict_bundles':len(bundles),'shader_resources':shaders,
            'scope':'offline only; no RDNA3 hardware or boot result'}
    print(f'PASS: exact {len(record["entries"])}-entry payload; {len(machos)} x86_64 Mach-O signatures; {len(bundles)} strict bundles')
    return report

def check_native_fixture(candidate, fixture):
    fixture=fixture.resolve()
    proof=json.loads((fixture/'exact-kc-proof.json').read_text())
    expected=json.loads((fixture/'expected-members.json').read_text())
    if proof['status']!='PASS' or proof['expected']!=expected:
        raise ValueError('native proof status/member record differs')
    relative='System/Library/Extensions/AMDRadeonRDNA4.kext/Contents/MacOS/AMDRadeonRDNA4'
    driver=candidate/'payload/efi/OC/Kexts/AMDRadeonRDNA4.kext/Contents/MacOS/AMDRadeonRDNA4'
    if expected.get('com.hackintosh.AMDRadeonRDNA4')!=uuid(driver.read_bytes()) or sha(driver)!=sha(fixture/'root'/relative):
        raise ValueError('native proof does not cover this actual candidate driver')
    suffix='.rdna3-kc-user-proof' if proof['execution_mode'].startswith('ordinary-user') else '.rdna3-kc-proof'
    collection=fixture/'root'/suffix/'BootKernelExtensions.kc'
    if sha(collection)!=proof['collection_sha256']:
        raise ValueError('native collection digest differs')
    found=members(collection)
    if any(found.get(name)!=value for name,value in expected.items()):
        raise ValueError('actual native collection members differ')
    print('PASS: this exact candidate and Lilu UUIDs in the actual native 26B131 collection')
    return {'status':'PASS','expected':expected,'collection_sha256':proof['collection_sha256'],
            'scope':'offline member link, not a physical boot'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--candidate',type=Path,required=True); p.add_argument('--report',type=Path)
    p.add_argument('--native-fixture',type=Path)
    a=p.parse_args()
    try:
        report=check(a.candidate.resolve())
        if a.native_fixture:report['native_link']=check_native_fixture(a.candidate.resolve(),a.native_fixture)
        if a.report: a.report.write_text(json.dumps(report,indent=2)+'\n')
    except (OSError,ValueError,KeyError,struct.error,subprocess.CalledProcessError) as e:
        p.exit(1,'STOP: '+str(e)+'\n')
