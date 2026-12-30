#!/usr/bin/env python3
"""Failure-path tests for native snapshot selection and backing restoration."""
from contextlib import contextmanager,ExitStack
from pathlib import Path
from unittest import mock
from types import SimpleNamespace
import importlib.util,json,plistlib,shutil,tempfile,unittest

SPEC=importlib.util.spec_from_file_location('snapshot_tool',Path(__file__).with_name('snapshot.py'))
tool=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(tool)

class Guards(unittest.TestCase):
    def test_flag_portability_does_not_weaken_darwin_inventory(self):
        with mock.patch.object(tool.sys,'platform','linux'):
            self.assertEqual(tool.file_flags(SimpleNamespace()),0)
            self.assertEqual(tool.file_flags(SimpleNamespace(st_flags=0x26)),0x06)
        with mock.patch.object(tool.sys,'platform','darwin'):
            self.assertEqual(tool.file_flags(SimpleNamespace(st_flags=0x26)),0x06)
            with self.assertRaises(AttributeError):tool.file_flags(SimpleNamespace())

    def test_inventory_with_linux_stat_objects_without_bsd_flags(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'tree').mkdir();(root/'tree/file').write_bytes(b'test')
            (root/'tree/link').symlink_to('/not-followed')
            original=Path.lstat
            def linux_stat(path,*args,**kwargs):
                st=original(path,*args,**kwargs)
                return SimpleNamespace(st_mode=st.st_mode,st_uid=st.st_uid,st_gid=st.st_gid)
            with mock.patch.object(tool.sys,'platform','linux'),mock.patch.object(Path,'lstat',new=linux_stat):
                found=tool.inventory(root,['tree'],[])
            self.assertTrue(all(row['flags']==0 for row in found.values()))
            self.assertEqual(found['tree/link']['kind'],'link')
            self.assertEqual(found['tree/file']['sha256'],tool.sha(root/'tree/file'))

    def test_userspace_scope(self):
        self.assertEqual(tool.userspace_path('System/Library/Extensions/GPU.bundle/Contents/MacOS/GPU'),'System/Library/Extensions/GPU.bundle/Contents/MacOS/GPU')
        for p in ('/absolute','../escape','Library/LaunchAgents/user.plist','EFI/OC/config.plist','System/Library/Extensions/GPU.kext/Contents/MacOS/GPU','System/Library/KernelCollections/BootKernelExtensions.kc','usr/lib/dyld'):
            with self.subTest(p=p),self.assertRaises(RuntimeError):tool.userspace_path(p)

    def test_uuid_xid_and_ambiguous_selection(self):
        row={'SnapshotUUID':'uuid','SnapshotName':'name','SnapshotXID':7,'RootTo':True}
        self.assertEqual(tool.find_snapshot([row],row),row)
        for rows in ([],[row|{'SnapshotXID':8}],[row,row]):
            with self.assertRaises(RuntimeError):tool.find_snapshot(rows,row)
        with self.assertRaises(RuntimeError):tool.selected([row,row])

    def test_native_selection_checked(self):
        wrong={'SnapshotUUID':'wrong','RootTo':True}
        with mock.patch.object(tool,'run',return_value=b'') as run,mock.patch.object(tool,'snapshots',return_value=[wrong]):
            with self.assertRaises(RuntimeError):tool.bless(Path('/verified-root'),'wanted')
            self.assertEqual(run.call_args.args,('/usr/sbin/bless','--folder',Path('/verified-root/System/Library/CoreServices'),'--bootefi','--snapshot','wanted'))

    def test_parent_permissions_and_unplanned_files(self):
        before={'System':{'kind':'dir','mode':493},'System/file':{'kind':'file','sha256':'old'}}
        tool.validate_candidate(before,before|{'System/file':{'kind':'file','sha256':'new'}},['System/file'])
        for changed in (before|{'System':{'kind':'dir','mode':511}},before|{'System/other':{'kind':'file'}}):
            with self.assertRaises(RuntimeError):tool.validate_candidate(before,changed,['System/file'])

    def test_symlink_inventory_does_not_follow(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'tree').mkdir();(root/'tree/link').symlink_to('/not-a-target')
            inv=tool.inventory(root,['tree'],[])
            self.assertEqual(inv['tree/link']['kind'],'link');self.assertEqual(inv['tree/link']['target'],'/not-a-target')

    def test_cached_framework_verifies_its_standalone_libraries(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);framework=root/'OpenCL.framework';framework.mkdir()
            paths=['OpenCL.framework','OpenCL.framework/Libraries/plugin.dylib']
            self.assertEqual(tool.signature_paths(root,paths),paths[1:])
            (framework/'OpenCL').write_bytes(b'executable')
            self.assertEqual(tool.signature_paths(root,paths),paths)

    def test_snapshot_listing_requires_mounted_backing_catalogue(self):
        with tempfile.TemporaryDirectory() as d:
            state=Path(d)/'state';state.mkdir();view=Path(d)/'snapshot';(view/'System/Library/CoreServices').mkdir(parents=True)
            (view/tool.VERSION).write_bytes(plistlib.dumps({'ProductBuildVersion':'26B131'}))
            fallback={'SnapshotUUID':'stable','SnapshotXID':7,'SnapshotName':'name'}
            plan={'target':{'group_uuid':'group'},'fallback':fallback,'build':'26B131','roots':[],'files':[],
                  'overlay_paths':['System/filter'],'signature_roots':[]}
            @contextmanager
            def mount(device,point,**kwargs):
                yield view if kwargs.get('snapshot') else Path('/registered-backing-mount')
            class LP:
                @staticmethod
                def Attributes(*args):return None
                @staticmethod
                def plan(*args):return {'write':[],'attrs':[],'same':[],'needs_recovery':[],'mkdirs':[]}
            def rows(device):
                self.assertEqual(device,Path('/registered-backing-mount'))
                return [fallback]
            patches={'target':lambda p:('system-device','preboot-device'),'load_lp':lambda p:(LP,[]),
                     'disk':lambda *a:{'APFSVolumeGroupID':'group'},'mounted':mount,'snapshots':rows,
                     'inventory':lambda *a:{},'executable_present':lambda *a:False,'strict':lambda *a:None,
                     'preboot_hashes':lambda *a:{'boot.kc':'hash'}}
            with ExitStack() as stack:
                for name,value in patches.items():stack.enter_context(mock.patch.object(tool,name,value))
                tool.full_check(plan,state,Path(d)/'temp')
            self.assertTrue((state/'plan.json').exists())

    def test_inherited_overlay_cannot_overwrite_new_signed_driver(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);src=root/'hao';src.mkdir();(src/'livepatch.py').write_text('# test')
            old=root/'old';new=root/'new';old.mkdir();new.mkdir()
            for path in (old,new):(path/'manifest.json').write_text('{}')
            class LP:
                @staticmethod
                def load_overlay(path):
                    return {'files':{'System/driver':{},'System/mpshelper' if path==str(old) else 'System/ringhelper':{}},'dirs':{}}
            plan={'hao_source':str(src),'hao_sha256':tool.sha(src/'livepatch.py'),
                  'inherited_overlays':[{'path':str(old),'manifest_sha256':tool.sha(old/'manifest.json'),'keep':['System/driver','System/mpshelper']}],
                  'overlays':[{'path':str(new),'manifest_sha256':tool.sha(new/'manifest.json')}]}
            spec=mock.Mock();spec.loader.exec_module=lambda m:setattr(m,'load_overlay',LP.load_overlay)
            with mock.patch.object(tool.importlib.util,'spec_from_file_location',return_value=spec),mock.patch.object(tool.importlib.util,'module_from_spec',return_value=mock.Mock()):
                _,overlays=tool.load_lp(plan)
            self.assertEqual(set(overlays[0]['files']),{'System/mpshelper'})
            self.assertEqual(set(overlays[1]['files']),{'System/driver','System/ringhelper'})

class ExistingMounts(unittest.TestCase):
    def facts(self):
        info={'APFSVolumeGroupID':'group','APFSContainerReference':'container'}
        root=info|{'APFSSnapshot':True,'APFSSnapshotUUID':'UUID',
                   'APFSSnapshotName':'stable','WritableVolume':False}
        snapshot={'SnapshotUUID':'uuid','SnapshotName':'stable','SnapshotXID':7}
        return info,root,snapshot

    def test_booted_fallback_is_reused_without_mount_or_unmount(self):
        info,root,snapshot=self.facts()
        with tempfile.TemporaryDirectory() as d:
            point=Path(d)/'unused'
            with mock.patch.object(tool,'disk',side_effect=lambda *a:root if a[-1]=='/' else info),mock.patch.object(tool,'run') as run:
                with tool.mounted('system',point,snapshot=snapshot) as view:
                    self.assertEqual(view,Path('/'))
                run.assert_not_called();self.assertFalse(point.exists())

    def test_matching_uuid_does_not_override_name_or_target_identity(self):
        info,root,snapshot=self.facts()
        for change in ({'APFSSnapshotName':'other'},{'APFSVolumeGroupID':'other'},
                       {'APFSContainerReference':'other'},{'WritableVolume':True}):
            with self.subTest(change=change),tempfile.TemporaryDirectory() as d:
                with mock.patch.object(tool,'disk',side_effect=lambda *a:(root|change) if a[-1]=='/' else info),mock.patch.object(tool,'run') as run:
                    with self.assertRaises(RuntimeError):
                        with tool.mounted('system',Path(d)/'unused',snapshot=snapshot):pass
                    run.assert_not_called()

    def test_snapshot_cannot_be_requested_writable(self):
        info,root,snapshot=self.facts()
        with mock.patch.object(tool,'disk',return_value=info),mock.patch.object(tool,'run') as run:
            with self.assertRaises(RuntimeError):
                with tool.mounted('system',Path('/not-created'),snapshot=snapshot,writable=True):pass
            run.assert_not_called()

    def test_other_snapshot_still_uses_private_read_only_mount(self):
        info,root,snapshot=self.facts();root['APFSSnapshotUUID']='other'
        with tempfile.TemporaryDirectory() as d:
            point=Path(d)/'private';calls=[]
            def run(*args):
                calls.append(args)
                if args==('/sbin/mount',):return f'stable on {point} (apfs, read-only)\n'.encode()
                return b''
            with mock.patch.object(tool,'disk',side_effect=lambda *a:root if a[-1]=='/' else info),mock.patch.object(tool,'run',side_effect=run):
                with tool.mounted('system',point,snapshot=snapshot) as view:self.assertEqual(view,point)
            self.assertEqual(calls[0],('/sbin/mount_apfs','-s','stable','-o','rdonly,nobrowse','/dev/system',point))
            self.assertEqual(calls[-1],('/sbin/umount',point))

    def test_removed_maintenance_mountpoint_is_recreated_before_restore(self):
        with tempfile.TemporaryDirectory() as d:
            previous=Path(d)/'old';previous.mkdir();point=Path(d)/'private';calls=[]
            info={'MountPoint':str(previous),'WritableVolume':False}
            def disk(*args):
                return {'DeviceIdentifier':'system','WritableVolume':True} if args[-1]==point else info
            def run(*args):
                calls.append(args)
                if args[:2]==('/usr/sbin/diskutil','unmount'):previous.rmdir()
                if args==('/sbin/mount',):return f'/dev/system on {point} (apfs, local)\n'.encode()
                if args[:3]==('/usr/sbin/diskutil','mount','readOnly'):self.assertTrue(previous.is_dir())
                return b''
            with mock.patch.object(tool,'disk',side_effect=disk),mock.patch.object(tool,'run',side_effect=run):
                with tool.mounted('system',point,writable=True):pass
            self.assertTrue(previous.is_dir())
            self.assertEqual(calls[-1][-2:],(str(previous),'system'))

class Transaction(unittest.TestCase):
    def exercise(self,fail_signature=False,fail_create=False,no_op=False,rollback=False,cumulative=False):
        with tempfile.TemporaryDirectory() as d:
            top=Path(d);backing=top/'backing';backing.mkdir();state=top/'state';state.mkdir();mounts=top/'mounts';mounts.mkdir()
            (backing/'System').mkdir();(backing/'System/filter').write_bytes(b'old')
            stable=top/'stable';shutil.copytree(backing,stable)
            if cumulative:(stable/'System/mpshelper').write_bytes(b'inherited')
            fallback={'SnapshotUUID':'stable','SnapshotXID':7,'SnapshotName':'stable-name'}
            rows=[fallback|{'RootTo':True}];views={'stable':stable};calls=[]
            plan={'target':{'group_uuid':'group'},'fallback':fallback,'roots':['System'],'files':[],
                  'overlay_paths':['System/filter'],'signature_roots':[],'baseline_signature_roots':[],
                  'baseline_inventory':tool.inventory(stable,['System'],[]),'preboot_sha256':{'boot.kc':'fixed'}}
            plan['backing_inventory']=tool.inventory(backing,['System'],[])
            if cumulative:plan['overlay_paths'].append('System/mpshelper')
            class LP:
                @staticmethod
                def apply(overlays,root,journal,**kwargs):
                    calls.append('apply');(root/'System/filter').write_bytes(b'new')
                    if cumulative:(root/'System/mpshelper').write_bytes(b'inherited')
                    return {'id':'patch','files':[{'not_set':[]}]}
                @staticmethod
                def revert(root,journal,**kwargs):
                    calls.append('restore');(root/'System/filter').write_bytes(b'old')
                    if cumulative:(root/'System/mpshelper').unlink()
                @staticmethod
                def plan(*args):return {'write':[],'attrs':[],'mkdirs':[]}
                @staticmethod
                def Attributes(root):return None
            def choose(root,uuid=None):
                calls.append(('select',uuid))
                if uuid is None:
                    if fail_create:raise RuntimeError('create failed')
                    uuid='candidate';shutil.copytree(backing,top/'candidate');views[uuid]=top/'candidate'
                    rows.append({'SnapshotUUID':uuid,'SnapshotXID':8,'SnapshotName':'candidate-name'})
                for r in rows:r['RootTo']=r['SnapshotUUID']==uuid
                return tool.selected(rows)
            @contextmanager
            def mount(device,point,*,snapshot=None,writable=False):
                yield views[snapshot['SnapshotUUID']] if snapshot else backing
            def check(*args):return LP,[{}],{'write':[] if no_op else [{'path':'System/filter'}],'attrs':[]}
            def strict(*args):
                if fail_signature:raise RuntimeError('candidate signature failed')
            patches={'full_check':check,'target':lambda p:('system','preboot'),'mounted':mount,'bless':choose,
                     'snapshots':lambda p:rows,'preboot_hashes':lambda *a:{'boot.kc':'fixed'},
                     'disk':lambda *a:{'APFSSnapshotUUID':'running'},'strict':strict}
            with ExitStack() as stack:
                for name,value in patches.items():stack.enter_context(mock.patch.object(tool,name,value))
                if rollback:
                    with mock.patch.object(tool,'load_lp',side_effect=AssertionError('rollback must not import HAO')):tool.rollback(plan,state,mounts)
                elif fail_signature or fail_create or no_op:
                    with self.assertRaises(RuntimeError):tool.deploy(plan,state,mounts)
                else:tool.deploy(plan,state,mounts)
            self.assertEqual((backing/'System/filter').read_bytes(),b'old')
            if rollback:
                self.assertEqual(len(rows),1);self.assertNotIn('apply',calls)
                self.assertEqual(tool.selected(rows)['SnapshotUUID'],'stable')
            elif fail_signature or fail_create:
                self.assertIn('restore',calls);self.assertEqual(tool.selected(rows)['SnapshotUUID'],'stable')
                self.assertFalse((state/'deployed.json').exists())
            elif no_op:self.assertEqual(calls,[])
            else:
                self.assertEqual((views['candidate']/'System/filter').read_bytes(),b'new')
                if cumulative:
                    self.assertEqual((views['candidate']/'System/mpshelper').read_bytes(),b'inherited')
                    self.assertFalse((backing/'System/mpshelper').exists())
                self.assertEqual(tool.selected(rows)['SnapshotUUID'],'candidate')
                self.assertTrue(json.loads((state/'deployed.json').read_text())['backing_restored'])
    def test_deploy_restores_backing_and_selects_candidate(self):self.exercise()
    def test_signature_failure_keeps_stable_selected(self):self.exercise(fail_signature=True)
    def test_create_failure_restores_backing(self):self.exercise(fail_create=True)
    def test_noop_does_not_change_selection(self):self.exercise(no_op=True)
    def test_rollback_only_selects_existing_without_hao(self):self.exercise(rollback=True)
    def test_next_stage_carries_prior_helper_and_restores_backing(self):self.exercise(cumulative=True)

if __name__=='__main__':unittest.main()
