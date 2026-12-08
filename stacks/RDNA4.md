# RDNA 4: RX 9060/9070 families

**Status:** RX4Darwin has its own hardware results on other macOS versions;
no physical HAO Golden Gate `26B131` test is documented here.

Get the actual driver and instructions from
[RX4Darwin's releases](https://github.com/RX4Darwin/AMDRadeonRDNA4.kext/releases)
or [source](https://github.com/RX4Darwin/AMDRadeonRDNA4.kext). The source
revision reviewed for this HAO research is tag `v0.5.0`, commit
`46310422da175493ecb1198cc0410781b78334eb`; a source tag is not a claim
that the same version has a downloadable release binary. The upstream
[installation guide](https://github.com/RX4Darwin/AMDRadeonRDNA4.kext#installing)
describes Lilu order, the kext and separate userspace Metal components.

The driver repository uses [BSD-3-Clause](https://github.com/RX4Darwin/AMDRadeonRDNA4.kext/blob/v0.5.0/LICENSE),
with separate terms for some dependencies and firmware. RX 9060 without XT
was not reported as physically tested at this reviewed pin. Users who port
and test it under HAO Golden Gate can submit source changes, exact input
versions and physical results by [PR](../CONTRIBUTING.md).
