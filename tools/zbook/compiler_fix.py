"""Normalize the one Kaby compiler plugin and give it an explicit LLVM dependency.

Only Mach-O headers/symbol section indexes change. Original instruction and
constant bytes stay at their original offsets. The caller re-signs the result.
"""
import struct

LLVM = '/System/Library/PrivateFrameworks/GPUCompiler.framework/Versions/32023/Libraries/libLLVM.dylib'


def fix(original):
    b = bytearray(original)
    if b[:4] != bytes.fromhex('cffaedfe') or struct.unpack_from('<II', b, 4) != (0x1000007, 8):
        raise ValueError('Expected the original thin x86_64h Intel compiler plugin')
    n, length = struct.unpack_from('<II', b, 16)
    at = 32; commands = []; sections = []; ordinal = 0; symtab = None
    for _ in range(n):
        cmd, size = struct.unpack_from('<II', b, at)
        if size < 8 or at + size > 32 + length: raise ValueError('Malformed load commands')
        raw = bytearray(b[at:at + size])
        if cmd == 0x19:
            count = struct.unpack_from('<I', raw, 64)[0]
            for i in range(count):
                z = 72 + 80 * i; ordinal += 1
                name = bytes(raw[z:z+16]).rstrip(b'\0')
                seg = bytes(raw[z+16:z+32]).rstrip(b'\0')
                addr, sz, offset = struct.unpack_from('<QQI', raw, z+32)
                sections.append((ordinal, seg, name, addr, sz, offset))
        if cmd == 2: symtab = struct.unpack_from('<IIII', raw, 8)
        if cmd in (0xc, 0x80000018):
            no = struct.unpack_from('<I', raw, 8)[0]
            if bytes(raw[no:]).split(b'\0')[0].decode() == LLVM:
                raise ValueError('LLVM dependency is already present; use the recorded output')
        commands.append((cmd, raw)); at += size
    if at != 32 + length or symtab is None: raise ValueError('Invalid compiler header')
    first = min(x[5] for x in sections if x[5])
    removed = [x for x in sections if x[1:3] == (b'__TEXT', b'__const')]
    if len(removed) != 1 or removed[0][5] == first: raise ValueError('Expected informational const section header')
    removed_index = removed[0][0]
    # This header is informational. Refuse rather than orphan a defined symbol.
    so, count, _, _ = symtab
    for i in range(count):
        z = so + i*16; typ, sect = b[z+4], b[z+5]
        if typ & 0x0e == 0x0e:
            if sect == removed_index: raise ValueError('A symbol needs the removed section header')
            if sect > removed_index: b[z+5] -= 1
    result = []
    for cmd, raw in commands:
        if cmd == 0x19 and bytes(raw[8:24]).rstrip(b'\0') == b'__TEXT':
            count = struct.unpack_from('<I', raw, 64)[0]
            kept = [raw[72+i*80:152+i*80] for i in range(count)
                    if bytes(raw[72+i*80:88+i*80]).rstrip(b'\0') != b'__const']
            raw = raw[:72] + b''.join(kept)
            struct.pack_into('<I', raw, 4, len(raw)); struct.pack_into('<I', raw, 64, len(kept))
        result.append(bytes(raw))
    name = LLVM.encode() + b'\0'; size = (24 + len(name) + 7) // 8 * 8
    result.append(struct.pack('<6I', 0xc, size, 24, 2, 0x10000, 0x10000) + name.ljust(size-24, b'\0'))
    blob = b''.join(result)
    if len(blob) + 32 > first: raise ValueError('Insufficient command space')
    b[32:first] = blob + bytes(first-32-len(blob))
    struct.pack_into('<I', b, 8, 3)
    struct.pack_into('<II', b, 16, len(result), len(blob))
    # Every original section payload, including __const, must be untouched.
    for _, _, _, _, sz, offset in sections:
        if offset and bytes(b[offset:offset+sz]) != original[offset:offset+sz]:
            raise ValueError('A section payload changed')
    return bytes(b), {'removed_informational_header':'__TEXT,__const',
                     'all_section_payloads_unchanged':True, 'llvm_dependency':LLVM,
                     'subtype_before':8, 'subtype_after':3}
