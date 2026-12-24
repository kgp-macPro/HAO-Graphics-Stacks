#!/usr/bin/env python3
"""Derive local WindowServer Metal synchronization source from pinned upstream inputs.

Only source transformations live here; upstream source and embedded shaders
remain in the caller-supplied licensed local Kit.
"""
from pathlib import Path
import hashlib,json,struct

SOURCE_SHA='aae4e7b96446654cc0de7484314256d77dc23b6b8c1bafde7bfd1bc16d46e9d0'
COPY_SHA='f16072ed0b5e514152f57c61828914af06eb3efcc493e6b54b1ad14272284285'
UPSTREAM_HASHES={
    'Sources/amd_onequeue.m':SOURCE_SHA,
    'Sources/rs_copy_metallib.h':COPY_SHA,
    'Upstream/LICENSE':'1b5c7a92697863d38fd2779af76732acfb8f521b758781eab057ad966701b0b7',
    'Upstream/NOTICE.md':'306ca7fe1b2547ce402347f2a73103037213c4b4dddc944e816a2c915e3e20f3',
}

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def need(ok,message):
    if not ok:raise RuntimeError(message)
def check_kit(kit):
    for relative,digest in UPSTREAM_HASHES.items():
        need(sha(kit/relative)==digest,'upstream file hash differs: '+relative)
    return dict(UPSTREAM_HASHES)
def replace(source,before,after):
    need(source.count(before)==1,'source anchor differs: '+before[:65]);return source.replace(before,after)
def text_hash(path):
    data=Path(path).read_bytes();need(struct.unpack_from('<I',data)[0]==0xfeedfacf,'expected x86_64 Mach-O')
    count=struct.unpack_from('<I',data,16)[0];cursor=32
    for _ in range(count):
        cmd,size=struct.unpack_from('<II',data,cursor)
        if cmd==0x19:
            sections=struct.unpack_from('<I',data,cursor+64)[0]
            for i in range(sections):
                off=cursor+72+80*i
                if data[off:off+16].split(b'\0')[0]==b'__text':
                    length=struct.unpack_from('<Q',data,off+40)[0];start=struct.unpack_from('<I',data,off+48)[0]
                    return hashlib.sha256(data[start:start+length]).hexdigest()
        cursor+=size
    raise RuntimeError('missing __text')

TAIL=r'''
// HAO adaptation: one WindowServer Metal engine. Keep the existing scoped
// RenderBox and separately installed MPSGraph adapter. No rbdest/a2x runtime
// preload, Data configuration writes or signal-handler changes.
static volatile int hao_v20_ready_state;
static int hao_v20_install_checked(void) {
    Class dev=objc_lookUpClass(HAO_V20_DEVICE),cb=objc_lookUpClass(HAO_V20_CB),ec=objc_lookUpClass(HAO_V20_ENCODER);
    if (!dev || !cb || !ec) return 0;
    SEL ds[]={@selector(newCommandQueue),@selector(newCommandQueueWithMaxCommandBufferCount:),NSSelectorFromString(@"newCommandQueueWithDescriptor:")};
    SEL cs[]={@selector(commit),@selector(addScheduledHandler:),@selector(addCompletedHandler:),@selector(renderCommandEncoderWithDescriptor:)};
    for(unsigned i=0;i<3;i++)if(!class_getInstanceMethod(dev,ds[i]))return 0;
    for(unsigned i=0;i<4;i++)if(!class_getInstanceMethod(cb,cs[i]))return 0;
    if(!class_getInstanceMethod(ec,@selector(setFragmentBuffer:offset:atIndex:)))return 0;
    if(!install())return 0;
    hao_v20_ready_state=1;
    os_log(OS_LOG_DEFAULT,"hao-v20-metal: installed on %{public}s; queue=%d ring=1 dmfix=%d wait=completed cap_us=25000; scoped RenderBox retained",
        HAO_V20_DEVICE,real_plain!=NULL,g_dmfix_on);
    return 1;
}
static void *hao_v20_wait(void *unused) {
    (void)unused;
    for(unsigned i=0;i<4000;i++){if(hao_v20_install_checked())return NULL;usleep(15000);}
    os_log_error(OS_LOG_DEFAULT,"hao-v20-metal: required classes/selectors unavailable; trial inactive");return NULL;
}
__attribute__((visibility("default"))) int hao_v20_ready(void){return hao_v20_ready_state;}
__attribute__((visibility("default"))) unsigned long hao_v20_flushes(void){return g_dmfix_flushes;}
__attribute__((visibility("default"))) unsigned long hao_v20_queue_requests(void){return g_q_reqs;}
__attribute__((constructor)) static void hao_v20_init(void) {
    const char *p=getprogname();int control=getenv("HAO_V20_METAL_CONTROL")!=NULL;
    if(!p || (strcmp(p,"WindowServer") && !control) || getenv("HAO_V20_METAL_OFF"))return;
    if(control)setenv("AMD_ONEQUEUE_TEST","1",1);
    setenv("AMD_RINGSYNC","CoreDisplay Scanout",1);
    if(hao_v20_install_checked())return;
    pthread_t thread;if(!pthread_create(&thread,NULL,hao_v20_wait,NULL))pthread_detach(thread);
}
'''

def derive(path,gfx):
    source=path.read_text();need(sha(path)==SOURCE_SHA,'v20 Metal source hash differs')
    marker='__attribute__((constructor)) static void amd_onequeue_init(void) {'
    need(source.count(marker)==1,'constructor anchor differs');source=source[:source.index(marker)]
    source=replace(source,'#import "mpsgraph_fix.h"','// MPSGraph stays in the already verified separate HAO helper.')
    source=replace(source,'Class c = objc_getClass("GFX10_MtlDevice");\n    if (!c) c = objc_getClass("BronzeMtlDevice");','Class c = objc_getClass(HAO_V20_DEVICE);')
    source=replace(source,'Class c = objc_getClass("GFX10_MtlCmdBuffer");\n    g_is_gfx10 = (c != Nil);\n    if (!c) c = objc_getClass("BronzeMtlCmdBuffer");','Class c = objc_getClass(HAO_V20_CB);\n    g_is_gfx10 = HAO_V20_GFX10 && (c != Nil);')
    source=replace(source,'Class ec = objc_getClass("GFX10_MtlRenderCmdEncoder");','Class ec = objc_getClass(HAO_V20_ENCODER);')
    source=replace(source,'Class cc = objc_getClass("GFX10_MtlComputeCmdEncoder");\n        if (!cc) cc = objc_getClass("BronzeMtlComputeCmdEncoder");','Class cc = objc_getClass(HAO_V20_COMPUTE);')
    start=source.index('static void wait_cfg_refresh(void) {');end=source.index('static dispatch_semaphore_t prepare_wait',start)
    source=source[:start]+'''static void wait_cfg_refresh(void) {
    // Exactly the v20 Settings defaults, local to this library: completed, 25 ms.
    g_wait_mode=2;sched_polls=500;
}

'''+source[end:]
    source=replace(source,'static unsigned long g_q_reqs;','static unsigned long g_q_reqs;\nstatic __thread int hao_v20_creating;')
    source=replace(source,'q = make();                                   // +1','hao_v20_creating++; q = make(); hao_v20_creating--; // +1; guard nested queue factories on GFX9')
    for name,args,call in [('plain','id self, SEL _cmd','real_plain(self, _cmd)'),('count','id self, SEL _cmd, NSUInteger n','real_count(self, _cmd, n)'),('desc','id self, SEL _cmd, id d','real_desc(self, _cmd, d)')]:
        old='static id fake_'+name+'('+args+') { return shared_queue(self, ^{ return '+call+'; }); }'
        new='static id fake_'+name+'('+args+') { if(hao_v20_creating)return '+call+'; return shared_queue(self, ^{ return '+call+'; }); }'
        source=replace(source,old,new)
    source=replace(source,'int dmfix_off = (getenv("AMD_DMFIX_OFF") != NULL) || (access("/Library/NullMoth/amd-dmfix-off", F_OK) == 0);','int dmfix_off = getenv("HAO_V20_DMFIX_OFF") != NULL;')
    source=replace(source,'sched_wait = !getenv("AMD_SCHEDWAIT_OFF");','sched_wait = !getenv("HAO_V20_WAIT_OFF");')
    source=replace(source,'no_asm = (getenv("AMD_RINGSYNC_NO_ASM") != NULL) || (access("/Library/NullMoth/amd-ringsync-no-asm", F_OK) == 0);','no_asm = getenv("HAO_V20_NO_ASM") != NULL;')
    # Avoid test-process class collisions with the installed old RingSync helper.
    source=source.replace('AMDCBMBufList','HAOV20CBMBufList').replace('AMDEncState','HAOV20EncState')
    defines='\n'.join('#define '+k+' '+json.dumps(v) for k,v in {'HAO_V20_DEVICE':gfx+'_MtlDevice','HAO_V20_CB':gfx+'_MtlCmdBuffer','HAO_V20_ENCODER':gfx+'_MtlRenderCmdEncoder','HAO_V20_COMPUTE':gfx+'_MtlComputeCmdEncoder'}.items())
    return defines+'\n#define HAO_V20_GFX10 '+str(int(gfx=='GFX10'))+'\n'+source+TAIL


def derive_engine(path, engine):
    """Keep the physically tested GFX9/GFX10 derivation unchanged."""
    if engine in ('GFX9', 'GFX10'):
        return derive(path, engine)
    source = derive(path, 'Bronze' if engine == 'Bronze' else 'Intel')
    if engine == 'Bronze':
        names = ('BronzeMtlDevice', 'BronzeMtlCmdBuffer', 'BronzeMtlRenderCmdEncoder', 'BronzeMtlComputeCmdEncoder')
        prefix = 'Bronze'
    elif engine == 'Intel':
        names = ('MTLIGAccelDevice', 'MTLIGAccelCommandBuffer', 'MTLIGAccelRenderCommandEncoder', 'MTLIGAccelComputeCommandEncoder')
        prefix = 'Intel'
    else:
        raise ValueError('unsupported engine: ' + engine)
    for key, suffix, name in zip(('DEVICE', 'CB', 'ENCODER', 'COMPUTE'), ('MtlDevice', 'MtlCmdBuffer', 'MtlRenderCmdEncoder', 'MtlComputeCmdEncoder'), names):
        source = replace(source, '#define HAO_V20_' + key + ' "' + prefix + '_' + suffix + '"', '#define HAO_V20_' + key + ' "' + name + '"')
    # Older drivers need only the plain factory; swap_imp already treats
    # unavailable optional queue factory selectors as absent. Keep the two
    # physically tested AMD derivations above byte-identical.
    source = replace(source, 'for(unsigned i=0;i<3;i++)if(!class_getInstanceMethod(dev,ds[i]))return 0;', 'for(unsigned i=0;i<1;i++)if(!class_getInstanceMethod(dev,ds[i]))return 0;')
    return source
