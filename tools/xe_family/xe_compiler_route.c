/* HAO Xe/GG1: explicit native AIR serializer selection, no OS spoofing.
 * Own implementation of the released adapter's numeric route contract.
 * Existing Darwin 21/22 use route 1; 23/24/25 use route 2.
 * The initial Golden Gate candidate adds exactly Darwin 27.2.0 to route 2.
 * Backend integrity, native API/image checks and compilation remain unchanged.
 */
int hao_xe_compiler_route(const char *text) {
    if (!text) return 0;
    unsigned values[3];
    for (unsigned field=0;field<3;++field) {
        unsigned value=0,count=0;
        while (*text>='0' && *text<='9') {
            if (++count>3) return 0;
            value=value*10+(unsigned)(*text++-'0');
        }
        if (!count) return 0;
        values[field]=value;
        if (*text++ != (field==2 ? '\0' : '.')) return 0;
    }
    if (values[0]==27 && values[1]==2 && values[2]==0) return 2;
    if (values[0]==21 || values[0]==22) return 1;
    return values[0]>=23 && values[0]<=25 ? 2 : 0;
}
