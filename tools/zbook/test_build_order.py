"""Portable regression checks for the post-KDK source hook and compiler headers."""
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import compiler_fix
import fix_kdk_gpu_order as order
import check_image_gpu as image
import finalize_kaby_gpu as gpu


def compiler_fixture(section=1):
    b=bytearray(1024)
    segment=struct.pack('<II16sQQQQIIII',0x19,312,b'__TEXT',0x100000000,1024,0,896,7,5,3,0)
    for i,name in enumerate((b'__text',b'__const',b'__cstring')):
        offset=512+i*16
        segment+=struct.pack('<16s16sQQIIIIIIII',name,b'__TEXT',0x100000000+offset,16,offset,0,0,0,0,0,0,0)
        b[offset:offset+16]=bytes([i+1])*16
    commands=segment+struct.pack('<6I',2,24,768,1,784,16)+struct.pack('<4I',0x1d,16,896,128)
    struct.pack_into('<8I',b,0,0xfeedfacf,0x1000007,8,6,3,len(commands),0,0)
    b[32:32+len(commands)]=commands
    struct.pack_into('<IBBHQ',b,768,1,0x0f,section,0,0x100000200)
    return bytes(b)


class BuildOrder(unittest.TestCase):
    def test_compiler_keeps_instruction_and_constant_bytes(self):
        old=compiler_fixture();new,proof=compiler_fix.fix(old)
        self.assertEqual(new[512:],old[512:])
        self.assertEqual(struct.unpack_from('<I',new,8)[0],3)
        self.assertIn(compiler_fix.LLVM.encode()+b'\0',new[:512])
        self.assertTrue(proof['all_section_payloads_unchanged'])

    def test_compiler_refuses_orphaned_symbol(self):
        with self.assertRaisesRegex(ValueError,'symbol needs'):
            compiler_fix.fix(compiler_fixture(section=2))

    def test_only_unreferenced_adhoc_padding_is_normalized(self):
        b=bytearray(compiler_fixture())
        struct.pack_into('>III',b,896,0xfade0cc0,36,1)
        struct.pack_into('>II',b,908,0,20)
        struct.pack_into('>IIII',b,916,0xfade0c02,16,0,2)
        b[932:]=bytes([23])*92
        fixed=gpu.require_ad_hoc(bytes(b))
        self.assertEqual(fixed[:932],bytes(b[:932]))
        self.assertEqual(fixed[932:],bytes(92))
        struct.pack_into('>I',b,928,0)
        with self.assertRaisesRegex(ValueError,'already ad-hoc'):gpu.require_ad_hoc(bytes(b))

    def test_source_hook_and_non_kaby_passthrough(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);stage=root/'pipeline/stages';stage.mkdir(parents=True)
            path=stage/'golden-pristine.sh'
            original='#!/bin/sh\n'+order.ANCHOR+"    echo 'STEP darwin27-kernel-file'\n"
            path.write_text(original)
            with patch.object(order.subprocess,'check_output',return_value=order.PIN+'\n'):
                self.assertTrue(order.patch(root,True));self.assertFalse(order.patch(root,True))
                self.assertFalse(order.patch(root,False))
            self.assertEqual(path.with_name(path.name+'.before-kaby-post-kdk').read_text(),original)
            subprocess.run(['/bin/sh','-n',str(path)],check=True)
            text=path.read_text()
            self.assertLess(text.index(order.ANCHOR),text.index(order.MARKER))
            self.assertLess(text.index(order.END),text.index("echo 'STEP darwin27-kernel-file'"))
            artifact=root/'amd';artifact.mkdir();(artifact/'manifest.json').write_text('{}')
            body=order.hook().split("<<'HAO_KABY_FINALIZE'\n",1)[1].split('\nHAO_KABY_FINALIZE',1)[0]
            subprocess.run([sys.executable,'-I','-B','-c',body,str(artifact),str(root),'not-called'],check=True,capture_output=True)

    def test_missing_or_changed_hook_is_refused_without_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);stage=root/'pipeline/stages';stage.mkdir(parents=True)
            path=stage/'golden-pristine.sh';path.write_text(order.ANCHOR)
            with patch.object(order.subprocess,'check_output',return_value=order.PIN+'\n'):
                with self.assertRaisesRegex(ValueError,'Missing post-KDK'):order.patch(root)
                self.assertEqual(path.read_text(),order.ANCHOR)
                path.write_text(order.ANCHOR+order.MARKER+' altered\n')
                with self.assertRaisesRegex(ValueError,'different finalization'):order.patch(root,True)

    def test_gpt_apfs_and_slice_only_image_discovery(self):
        self.assertEqual(image.attached_whole([
            {'dev-entry':'/dev/disk20','content-hint':'GUID_partition_scheme'},
            {'dev-entry':'/dev/disk20s1'},{'dev-entry':'/dev/disk21','content-hint':'Apple_APFS'}]),'/dev/disk20')
        self.assertEqual(image.attached_whole([{'dev-entry':'/dev/disk20s1'},
                                              {'dev-entry':'/dev/disk20s2'}]),'/dev/disk20')
        with self.assertRaises(ValueError):
            image.attached_whole([{'dev-entry':'/dev/disk20s1'},{'dev-entry':'/dev/disk21s2'}])


if __name__=='__main__':unittest.main()
