#!/usr/bin/env python3
"""CPU/runtime-model checks of the exact generated RDNA4 guards, scope and sync code."""
import argparse, json, os, re, subprocess, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIXTURES=HERE/'rdna3_ui/tests'

def command(cmd,env,log):
    r=subprocess.run([str(x) for x in cmd],env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    log.write(r.stdout);log.flush()
    if r.returncode:raise ValueError(f'{cmd[0]} exit {r.returncode}: '+r.stdout[-3500:])
    return r.stdout

def guard_text(path):
    code='\n'.join(line for line in path.read_text().splitlines() if not line.startswith(('#import','#include')))
    for symbol in ('IORegistryEntryIDMatching','IOServiceGetMatchingService','IOObjectConformsTo','IOObjectRelease',
                   'IORegistryEntryGetParentEntry','IORegistryEntryCreateCFProperty'):
        code=code.replace(symbol,'Fixture'+symbol)
    code=re.sub(r'\buname\(', 'FixtureUname(',code)
    code=code.replace('sysctlbyname(','FixtureSysctl(')
    return code+'\n'

def main(a):
    root=a.output.resolve()
    if root.exists():raise ValueError('preserve previous test evidence; choose a fresh directory')
    root.mkdir()
    env=os.environ.copy();env.update(DEVELOPER_DIR=str(a.clang.resolve().parents[4]),SDKROOT=str(a.sdk.resolve()))
    base=[a.clang,'-arch','x86_64','-isysroot',a.sdk,'-mmacosx-version-min=26.0','-fblocks',
          '-Wno-incompatible-pointer-types','-Wno-protocol','-Wno-objc-method-access',
          '-framework','Foundation','-framework','Metal','-framework','CoreFoundation',
          '-framework','IOKit','-framework','IOSurface']
    results={}
    with (root/'tests.log').open('w') as log:
        for label,path in [('scoped',a.components/'scoped-source/source/RDNA3DeviceGuard.m'),
                           ('sync',a.components/'sync-source/RDNA3DeviceGuard.m')]:
            unit=root/(label+'-guard.m');exe=root/(label+'-guard')
            unit.write_text((FIXTURES/'common_fixture.inc').read_text()+guard_text(path)+(FIXTURES/'guard_cases.inc').read_text())
            command(base+['-fno-objc-arc',unit,'-o',exe],env,log)
            results[label+'-device-guard']=command([exe],env,log).strip()
        profile=a.components/'scoped-source/source/profiles/ScopedRenderBoxFix-FileProvider-20261220.m'
        code=profile.read_text().replace('#import "RenderBoxSpecialization.inc"','/* specialization model; real scope body retained */')
        code=code.replace('__attribute__((constructor)) static void activateForStatusHosts(void)',
                          'static void activateForStatusHosts(void)')
        unit=root/'scoped-hosts.m';exe=root/'scoped-hosts'
        unit.write_text((FIXTURES/'scoped_prefix.inc').read_text()+code+(FIXTURES/'scoped_main.inc').read_text())
        command(base+['-fobjc-arc',unit,'-o',exe],env,log)
        # path, name, extension point, build, GPU, expected installed/worker,
        # must not create a Metal device, must not inspect NSBundle metadata.
        cases=[
          ('/System/Library/CoreServices/iconservicesagent','iconservicesagent','',1,1,1,0,0,1),
          ('/System/Library/CoreServices/ControlCenter.app/Contents/MacOS/ControlCenter','ControlCenter','',1,1,1,0,0,1),
          ('/System/Library/CoreServices/MenuBarAgent.app/Contents/MacOS/MenuBarAgent','MenuBarAgent','',1,1,1,0,0,1),
          ('/System/Library/CoreServices/Dock.app/Contents/MacOS/Dock','Dock','',1,1,1,1,0,1),
          ('/System/Library/CoreServices/NotificationCenter.app/Contents/MacOS/NotificationCenter','NotificationCenter','',1,1,1,1,0,1),
          ('/System/Library/CoreServices/SystemUIServer.app/Contents/MacOS/SystemUIServer','SystemUIServer','',1,1,1,1,0,1),
          ('/System/Library/PrivateFrameworks/ChronoCore.framework/Support/chronod','chronod','',1,1,1,1,0,1),
          ('/System/Library/CoreServices/loginwindow.app/Contents/MacOS/loginwindow','loginwindow','',1,1,1,1,0,1),
          ('/Applications/Test.app/Contents/PlugIns/Test.appex/Contents/MacOS/Test','Test','com.apple.widgetkit-extension',1,1,1,1,0,0),
          ('/System/Library/ExtensionKit/Extensions/Test.appex/Contents/MacOS/Test','Test','com.apple.widgetkit-extension',1,1,1,1,0,0),
          ('/System/Library/PrivateFrameworks/FileProvider.framework/Support/fileproviderd','fileproviderd','',1,1,0,0,1,1),
          ('/Applications/Test.app/Contents/PlugIns/File.appex/Contents/MacOS/File','File','com.apple.fileprovider-nonui',1,1,0,0,1,0),
          ('/System/Applications/System Settings.app/Contents/MacOS/System Settings','System Settings','',1,1,0,0,1,1),
          ('/System/Library/ExtensionKit/Extensions/Settings.appex/Contents/MacOS/Settings','Settings','com.apple.Settings.extension.ui',1,1,0,0,1,0),
          ('/System/Library/PrivateFrameworks/SkyLight.framework/Resources/WindowServer','WindowServer','',1,1,0,0,1,1),
          ('/Applications/Other.app/Contents/MacOS/Other','Other','',1,1,0,0,1,1),
          ('/System/Applications/Maps.app/Contents/MacOS/Maps','Maps','',1,1,0,0,1,1),
          ('/Applications/Brave Browser.app/Contents/MacOS/Brave Browser','Brave Browser','',1,1,0,0,1,1),
          ('/System/Library/CoreServices/iconservicesagent','iconservicesagent','',0,1,0,0,1,1),
          ('/System/Library/CoreServices/iconservicesagent','iconservicesagent','',1,0,0,0,0,1),
        ]
        for row in cases:command([exe]+[str(v) for v in row],env,log)
        results['scoped-host-cases']=len(cases)
        if a.phase=='all':
            sync=(a.components/'sync-source/rdna4-full-sync.m').read_text()
            sync='\n'.join(l for l in sync.splitlines() if l!='#import "RDNA3DeviceGuard.h"')
            sync=sync.replace('__attribute__((constructor)) static void hao_rdna3_sync_init(void)',
                              'static void hao_rdna3_sync_init(void)')
            for old,new in [('getprogname()','FixtureProgramName()'),('MTLCreateSystemDefaultDevice()','FixtureCreateDevice()'),('MTLCopyAllDevices()','FixtureCopyDevices()'),
                            ('pthread_create(','FixtureThreadCreate('),('pthread_detach(','FixtureThreadDetach('),
                            ('IOSurfaceGetID(','FixtureSurfaceID('),('IOSurfaceCopyValue(','FixtureSurfaceValue(')]:
                sync=sync.replace(old,new)
            unit=root/'sync-model.m';exe=root/'sync-model'
            unit.write_text((FIXTURES/'common_fixture.inc').read_text()+(FIXTURES/'sync_prefix.inc').read_text()+
                guard_text(a.components/'sync-source/RDNA3DeviceGuard.m')+sync+(FIXTURES/'sync_main.inc').read_text())
            command(base+['-fno-objc-arc','-I',a.components/'sync-source',unit,'-o',exe],env,log)
            results['full-sync-model']=command([exe],env,log).strip()
    report={'status':'PASS','phase':a.phase,'results':results,
            'scope':'Actual common UI source with modelled registry/kernel proof. The actual producer is compiled and requires real boot probes; no RDNA3 hardware result.'}
    (root/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('components','clang','sdk','output'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--phase',choices=('guards','all'),default='all')
    try:main(p.parse_args())
    except (OSError,ValueError) as e:p.exit(1,'STOP: '+str(e)+'\n')
