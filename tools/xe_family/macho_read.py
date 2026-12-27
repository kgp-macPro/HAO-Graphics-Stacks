"""Bounded little-endian x86_64 Mach-O inspection; no loading or mutation."""
import struct

class Image:
    def __init__(self, data):
        self.data = bytes(data)
        if self.data[:4] != bytes.fromhex('cffaedfe'):
            raise ValueError('expected thin x86_64 Mach-O')
        self.segments, self.sections, self.symbols, self.commands = [], [], {}, {}
        self.names = []
        count, length = struct.unpack_from('<II', self.data, 16)
        cursor = 32
        for _ in range(count):
            command, size = struct.unpack_from('<II', self.data, cursor)
            if size < 8 or cursor + size > 32 + length:
                raise ValueError('invalid command bounds')
            self.commands[command] = (cursor, size)
            if command == 0x19:
                base, vm_size, offset, file_size = struct.unpack_from('<4Q', self.data, cursor+24)
                self.segments.append((base,vm_size,offset,file_size))
                for i in range(struct.unpack_from('<I',self.data,cursor+64)[0]):
                    pos = cursor+72+i*80
                    name,seg,addr,n,off,align,rel,nrel,flags,r1,r2 = struct.unpack_from('<16s16sQQ8I',self.data,pos)[:11]
                    self.sections.append({'name':name.split(b'\0')[0].decode(), 'seg':seg.split(b'\0')[0].decode(),
                        'addr':addr,'size':n,'offset':off,'relocations':nrel,'flags':flags,'r1':r1,'r2':r2})
            cursor += size
        if cursor != 32 + length:
            raise ValueError('command length mismatch')
        if 2 in self.commands:
            pos,_ = self.commands[2]
            symoff,nsyms,stroff,strsize = struct.unpack_from('<4I',self.data,pos+8)
            strings = self.data[stroff:stroff+strsize]
            for i in range(nsyms):
                strx,kind,section,desc,value = struct.unpack_from('<IBBHQ',self.data,symoff+16*i)
                name = strings[strx:].split(b'\0',1)[0].decode()
                self.names.append(name)
                if kind & 0x0e == 0x0e:
                    self.symbols[name] = value

    def section(self, name):
        return next(s for s in self.sections if s['name']==name)

    def offset(self, address, length):
        for base,_,off,n in self.segments:
            if base <= address and address+length <= base+n:
                return off+address-base
        # Object files have no meaningful segment VM extent in some toolchains.
        for s in self.sections:
            if s['addr'] <= address and address+length <= s['addr']+s['size']:
                return s['offset']+address-s['addr']
        raise ValueError('unmapped address '+hex(address))

    def read(self, address, length):
        off=self.offset(address,length)
        return self.data[off:off+length]

    def function(self, name):
        start=self.symbols[name];text=self.section('__text')
        if not text['addr'] <= start < text['addr']+text['size']:
            raise ValueError('symbol is not code')
        end=min([v for v in self.symbols.values() if start<v<=text['addr']+text['size']]+[text['addr']+text['size']])
        return start,self.read(start,end-start)

    def stub(self, name):
        pos,_=self.commands[0xb]
        indirect,count=struct.unpack_from('<II',self.data,pos+56)
        for s in self.sections:
            if s['flags'] & 0xff != 8:
                continue
            for i in range(s['size']//s['r2']):
                index=struct.unpack_from('<I',self.data,indirect+4*(s['r1']+i))[0]
                if index<len(self.names) and self.names[index]==name:
                    return s['addr']+i*s['r2']
        raise ValueError('stub missing '+name)
