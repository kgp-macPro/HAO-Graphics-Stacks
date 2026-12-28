"""Derive the RDNA4 public-Metal adaptation from the pinned, locally supplied v20 source.

The upstream source/shader/license must be supplied locally. This module is
original HAO integration; it contains no upstream shader or complete source.
"""
from pathlib import Path
import sys

CLASSES={
    'DEVICE':'RDNA4MTLDevice', 'CB':'RDNA4MTLCommandBuffer',
    'ENCODER':'RDNA4MTLRenderEncoder', 'COMPUTE':'RDNA4MTLComputeEncoder',
}

TAIL=r'''
// Original HAO RDNA4 activation boundary. No Metal call from the dependency's
// constructor: the driver bundle may still be loading on WindowServer's thread.
static volatile int hao_v20_ready_state;
static pthread_mutex_t hao_rdna4_install_mu = PTHREAD_MUTEX_INITIALIZER;
static int hao_rdna4_install_checked(void) {
    const char *process = getprogname();
    if (!process || strcmp(process,"WindowServer") || !HAORDNA4BuildAllowed() ||
        getenv("HAO_RDNA4_SYNC_OFF")) return -1;
    if (pthread_mutex_trylock(&hao_rdna4_install_mu)) return 0;
    int result=0;
    id<MTLDevice> target=nil;
    if (hao_v20_ready_state) { result=1; goto done; }
    {
        Class dev=objc_lookUpClass(HAO_V20_DEVICE), cb=objc_lookUpClass(HAO_V20_CB);
        Class enc=objc_lookUpClass(HAO_V20_ENCODER), comp=objc_lookUpClass(HAO_V20_COMPUTE);
        Class buf=objc_lookUpClass("RDNA4MTLBuffer");
        if (!dev || !cb || !enc || !comp || !buf) goto done;
        SEL ds[]={@selector(newCommandQueue),@selector(newCommandQueueWithMaxCommandBufferCount:),
                  NSSelectorFromString(@"newCommandQueueWithDescriptor:")};
        SEL cs[]={@selector(commit),@selector(addScheduledHandler:),@selector(addCompletedHandler:),
                  @selector(renderCommandEncoderWithDescriptor:),@selector(computeCommandEncoder),
                  @selector(computeCommandEncoderWithDispatchType:),@selector(blitCommandEncoder)};
        SEL es[]={@selector(setFragmentBuffer:offset:atIndex:),@selector(setVertexBuffer:offset:atIndex:),
                  @selector(setRenderPipelineState:),@selector(setFragmentTexture:atIndex:),
                  @selector(drawPrimitives:vertexStart:vertexCount:)};
        for(unsigned i=0;i<sizeof(ds)/sizeof(ds[0]);i++) if(!class_getInstanceMethod(dev,ds[i])) {result=-1;goto done;}
        for(unsigned i=0;i<sizeof(cs)/sizeof(cs[0]);i++) if(!class_getInstanceMethod(cb,cs[i])) {result=-1;goto done;}
        for(unsigned i=0;i<sizeof(es)/sizeof(es[0]);i++) if(!class_getInstanceMethod(enc,es[i])) {result=-1;goto done;}
        if(!class_getInstanceMethod(comp,@selector(setBuffer:offset:atIndex:)) ||
           !class_getInstanceMethod(buf,@selector(didModifyRange:))) {result=-1;goto done;}
        target=MTLCreateSystemDefaultDevice();
        if(!target) goto done;
        if(!HAORDNA4DeviceAllowed(target)) {result=-1;goto done;}
        if(!install()) {result=-1;goto done;}
        hao_v20_ready_state=1;
        os_log(OS_LOG_DEFAULT,"hao-rdna4-full-sync: installed; RDNA4-only queue=1 ring=2 dmfix=%d completed=25000us legacy-layouts=off",g_dmfix_on);
        result=1;
    }
done:
    [target release];
    pthread_mutex_unlock(&hao_rdna4_install_mu);
    return result;
}
static void *hao_rdna4_wait(void *unused) {
    (void)unused;
    for(unsigned i=0;i<4000;i++) {
        @autoreleasepool { int result=hao_rdna4_install_checked(); if(result) return NULL; }
        usleep(15000);
    }
    os_log_error(OS_LOG_DEFAULT,"hao-rdna4-full-sync: native device/classes unavailable; inactive");
    return NULL;
}
__attribute__((visibility("default"))) int hao_rdna4_sync_ready(void){return hao_v20_ready_state;}
__attribute__((visibility("default"))) unsigned long hao_rdna4_sync_flushes(void){return g_dmfix_flushes;}
__attribute__((visibility("default"))) unsigned long hao_rdna4_sync_queue_requests(void){return g_q_reqs;}
__attribute__((visibility("default"))) unsigned long hao_rdna4_sync_scanout_copies(void){return g_rs_copies;}
__attribute__((visibility("default"))) unsigned long hao_rdna4_sync_assembly_copies(void){return g_rs_asm_copies;}
__attribute__((constructor)) static void hao_rdna4_sync_init(void) {
    const char *p=getprogname();
    if(!p || strcmp(p,"WindowServer") || !HAORDNA4BuildAllowed() || getenv("HAO_RDNA4_SYNC_OFF"))return;
    pthread_t thread;
    if(!pthread_create(&thread,NULL,hao_rdna4_wait,NULL))pthread_detach(thread);
}
'''

def one(text,before,after):
    if text.count(before)!=1:raise ValueError('RDNA4 source anchor differs: '+before[:80])
    return text.replace(before,after)

def body(text,signature,replacement):
    """Replace one C function body while respecting comments and string literals."""
    import re
    found=list(re.finditer(re.escape(signature)+r'\s*\{',text))
    if len(found)!=1:raise ValueError('function definition anchor differs: '+signature)
    opening=found[0].end()-1;depth=1;i=opening+1;state='code'
    while i<len(text):
        c=text[i];nextc=text[i:i+2]
        if state=='line':
            if c=='\n':state='code'
        elif state=='comment':
            if nextc=='*/':state='code';i+=1
        elif state in ('"',"'"):
            if c=='\\':i+=1
            elif c==state:state='code'
        elif nextc=='//':state='line';i+=1
        elif nextc=='/*':state='comment';i+=1
        elif c in ('"',"'"):state=c
        elif c=='{':depth+=1
        elif c=='}':
            depth-=1
            if not depth:return text[:opening]+'{\n'+replacement+'\n}'+text[i+1:]
        i+=1
    raise ValueError('unterminated function body')

def derive(gfx,kit):
    sys.path.insert(0,str(Path(gfx)/'tools'))
    import metal_sync_engine as engine
    pins=engine.check_kit(Path(kit))
    code=engine.derive_engine(Path(kit)/'Sources/amd_onequeue.m','Intel')
    code=code[:code.index('static void *wait_for_class(void *arg) {')]
    code=one(code,'//      Installs hooks BEFORE dlopen(rbdest.dylib), exports TLS caller RA (amd_onequeue_last_enc_caller)',
             '//      RDNA4: directly carried by its native Metal bundle; UI adapter remains separately scoped.')
    for key,name in CLASSES.items():
        import re
        code,n=re.subn(r'#define HAO_V20_'+key+r' "[^"]+"','#define HAO_V20_'+key+' "'+name+'"',code,count=1)
        if n!=1:raise ValueError('missing class macro '+key)
    code=one(code,'Class bc = objc_getClass("GFXAAMD_MtlBuffer");\n    if (!bc) bc = objc_getClass("MTLIOAccelBuffer");',
             'Class bc = objc_getClass("RDNA4MTLBuffer");')
    start=code.index('    if (g_is_gfx10) {\n        Class cbBase')
    end=code.index('    for (uint32_t i = 0, n = _dyld_image_count()',start)
    code=code[:start]+'    /* RDNA4: no legacy command-buffer member layout. */\n'+code[end:]
    start=code.index('// Fix false-positive vertex buffer write flag')
    end=code.index('static int install(void) {',start)
    code=code[:start]+code[end:]
    code=one(code,'    if (g_is_gfx10) install_pso_v1_fix();','    /* RDNA4 owns its pipeline metadata. */')
    start=code.index('// Align cb protectionOptions with GFXAAMD_')
    end=code.index('static void before_commit(',start)
    code=code[:start]+'''// RDNA4 uses public Metal operations; no legacy finalization or layout writes.
static void fprot_align_before_commit(id cb) {(void)cb;}
static void fprot_flush_deferred_after_commit(id cb) {(void)cb;}

'''+code[end:]
    code=one(code,'            real_set_prot = swap_imp(c, NSSelectorFromString(@"setProtectionOptions:"), fake_set_prot);',
             '            /* Protection flags are owned by the RDNA4 driver. */')
    for signature,no_op in (
        ('static void obj_set_prot_opts(id obj, NSUInteger p)','    (void)obj; (void)p;'),
        ('static void prot_sync_before_render(id cb, id desc)','    (void)cb; (void)desc;'),
        ('static void prot_record_pass(id cb, id desc)','    (void)cb; (void)desc;'),
        ('static void prot_record_ev(id cb, char kind, unsigned long v0, unsigned long v1)',
         '    (void)cb; (void)kind; (void)v0; (void)v1;')):
        code=body(code,signature,no_op)
    start=code.index('        if (!strcmp(class_getName([enc class]), "RBDEnc")) {')
    end=code.index('        attach_enc_state(self, realEnc, pid);',start)
    code=code[:start]+code[end:]
    start=code.index('static void ring_name_refresh(void) {')
    end=code.index('static void surface_name_uncached',start)
    code=code[:start]+'''static void ring_name_refresh(void) {
    snprintf(g_ring_name,sizeof(g_ring_name),"CoreDisplay Scanout");
}
'''+code[end:]
    # Ring synchronization handles ordinary UI surfaces only, in both scanout
    # formats. Resource protection flags are never changed by this adaptation.
    code=one(code,'    if (!t || ![t iosurface] || [t textureType] != MTLTextureType2D) return;',
             '    if (!t || obj_prot_opts(t) || obj_prot_opts(cb) || ![t iosurface] || [t textureType] != MTLTextureType2D) return;')
    code=one(code,'        if (!t || (r == 0 && objc_getAssociatedObject(t, &overlay_key))) continue;',
             '        if (!t || obj_prot_opts(t) || obj_prot_opts(cb) || (r == 0 && objc_getAssociatedObject(t, &overlay_key))) continue;')
    code=code.replace('HAOV20CBMBufList','HAORDNA4CBMBufList').replace('HAOV20EncState','HAORDNA4EncState')
    code=code.replace('amd_onequeue_last_enc_caller','hao_rdna4_last_encoder_caller')
    code=code.replace('"AMD_','"HAO_RDNA4_')
    code='#import "RDNA4DeviceGuard.h"\n'+code+TAIL
    for forbidden in ('class_getInstanceVariable(','g_finalize_vec_off +','install_pso_v1_fix(',
                      'dlopen(', 'sigaction(', 'rbdest.dylib', 'setenv('):
        if forbidden in code:raise ValueError('unexpected legacy activation in RDNA4 source: '+forbidden)
    return code,pins
