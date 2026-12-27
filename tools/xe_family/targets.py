"""Explicit unpublished GG2 XeD candidates; no implicit family/PCI expansion."""

TARGETS = {
    'tigerlake-9a40': {'device': '9a40', 'cpu': 'Tiger Lake', 'backend': 'TGLGT2',
                      'display': 'TGL', 'label': 'Tiger Lake Iris Xe'},
    'tigerlake-9a59': {'device': '9a59', 'cpu': 'Tiger Lake', 'backend': 'TGLGT2',
                      'display': 'TGL', 'label': 'Tiger Lake UHD Graphics'},
    'alderlake-4680': {'device': '4680', 'cpu': 'Alder Lake', 'backend': 'ADLSSmall',
                      'display': 'ADLS', 'label': 'Alder Lake-S UHD 770'},
    'raptorlake-a780': {'device': 'a780', 'cpu': 'Raptor Lake', 'backend': 'ADLSSmall',
                       'display': 'ADLS', 'label': 'Raptor Lake-S UHD 770'},
}


def target(name):
    if name not in TARGETS:
        raise ValueError('unsupported explicit GG2 target: ' + str(name))
    return dict(TARGETS[name], family=name, pci_id='8086:' + TARGETS[name]['device'],
                candidate='XeLP-' + TARGETS[name]['device'] + '-26B131-GG2')
