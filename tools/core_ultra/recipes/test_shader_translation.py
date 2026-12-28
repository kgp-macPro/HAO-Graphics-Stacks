import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *
"""CPU-only: translate the actual v20 copy-ring AIR to SPIR-V, no Metal factory."""
from pathlib import Path
import ctypes as C,re,struct,json,hashlib,sys

packaged=sys.argv[1:]==['--package']
if sys.argv[1:] and not packaged:raise ValueError('only --package is supported')
out=w/('out/translation-tests-packaged' if packaged else 'out/translation-tests');out.mkdir(exist_ok=True)
carrier=w/'candidate/payload/data/Library/GPUBundles/HAOWTLMetal.bundle/Contents/MacOS'
llvm=C.CDLL(str(carrier/'air-runtime/libLLVM.dylib' if packaged else w/'inputs/macports-root/opt/local/libexec/llvm-20/lib/libLLVM.dylib'),mode=C.RTLD_LOCAL)
def api(name,rest,args):
 f=getattr(llvm,name);f.restype=rest;f.argtypes=args;return f
new=api('LLVMContextCreate',C.c_void_p,[])
buf=api('LLVMCreateMemoryBufferWithMemoryRangeCopy',C.c_void_p,[C.c_char_p,C.c_size_t,C.c_char_p])
parse=api('LLVMParseBitcodeInContext2',C.c_int,[C.c_void_p,C.c_void_p,C.POINTER(C.c_void_p)])
text=api('LLVMPrintModuleToString',C.c_void_p,[C.c_void_p])
disposeText=api('LLVMDisposeMessage',None,[C.c_void_p])
disposeModule=api('LLVMDisposeModule',None,[C.c_void_p])
disposeBuffer=api('LLVMDisposeMemoryBuffer',None,[C.c_void_p])
disposeContext=api('LLVMContextDispose',None,[C.c_void_p])
tr=C.CDLL(str(carrier/'libnvmtl_translate.dylib' if packaged else w/'out/xlate-target/release/libnvmtl_translate.dylib'),mode=C.RTLD_LOCAL)
tr.nvmtl_translate.argtypes=[C.c_char_p,C.c_char_p,C.POINTER(C.c_void_p),C.POINTER(C.c_size_t),C.c_char_p,C.c_size_t]
tr.nvmtl_translate.restype=C.c_int
tr.nvmtl_translate_free.argtypes=[C.c_void_p,C.c_size_t]
h=(w/'out/ui/sync-source/rs_copy_metallib.h').read_text()
array=h[h.index('{')+1:h.index('}')]
data=bytes(int(x,16) for x in re.findall(r'0x([0-9a-fA-F]{2})',array))
results=[]
for m in re.finditer(re.escape(bytes.fromhex('dec0170b')),data):
 pos=m.start();magic,version,offset,size,cpu=struct.unpack_from('<5I',data,pos)
 if offset!=20 or pos+offset+size>len(data):raise ValueError('bad AIR wrapper')
 air=data[pos+offset:pos+offset+size];ctx=new();b=buf(air,len(air),b'full-sync-copy');module=C.c_void_p()
 if parse(ctx,b,C.byref(module)):raise ValueError('actual copy-ring AIR not readable by LLVM 20')
 p=text(module);ll=C.string_at(p);disposeText(p)
 stage=b'vertex' if b'!air.vertex =' in ll else b'fragment' if b'!air.fragment =' in ll else None
 if stage is None:raise ValueError('unknown actual copy shader stage')
 n=len(results);(out/f'{n}-{stage.decode()}.ll').write_bytes(ll)
 spv=C.c_void_p();length=C.c_size_t();err=C.create_string_buffer(16384)
 rc=tr.nvmtl_translate(ll,stage,C.byref(spv),C.byref(length),err,len(err))
 if rc:raise ValueError(stage.decode()+': '+err.value.decode())
 blob=C.string_at(spv,length.value);tr.nvmtl_translate_free(spv,length.value)
 if len(blob)<20 or struct.unpack_from('<I',blob)[0]!=0x07230203:raise ValueError('invalid SPIR-V header')
 (out/f'{n}-{stage.decode()}.spv').write_bytes(blob)
 results.append({'stage':stage.decode(),'air_sha256':hashlib.sha256(air).hexdigest(),'spirv_sha256':hashlib.sha256(blob).hexdigest(),'size':len(blob)})
 disposeModule(module);disposeBuffer(b);disposeContext(ctx)
if len(results)!=2 or {x['stage'] for x in results}!={'vertex','fragment'}:raise ValueError('both actual copy-ring stages required')
(out/'result.json').write_text(json.dumps({'status':'PASS','packaged_runtime':packaged,'actual_copy_shaders':results,'scope':'AIR reading and translation on CPU only; no GPU/driver/device submission'},indent=2)+'\n')
print('PASS:',len(results),'actual Full-Sync copy-ring AIR modules translated to SPIR-V on CPU')
