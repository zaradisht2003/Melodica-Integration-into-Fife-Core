# Variant A release audit — 2026-12-14

Release only the publication branch and its pinned dependencies, not a repository mirror or historical branch.

| Component | Audited revision |
| --- | --- |
| Integration code and harness | 62179c8c55abbf52b526fa3d16e296ced97825ec |
| Fife | 226536a57271a53f7d0368a49099f44e42f457c3 |
| Melodica | 3aaec1023fc26f038651abe7b6d0f2e340e4c732 |
| SoftPosit | 32283278a8fe9a6b0e900af9a09386cc62ebe155 |

**Notices and archive.** Compared with tested Melodica ff1cc7f, only the IIT Bombay copyright, permission and warranty headers changed: 20 lines restored in each of Extracter, Normalizer_2stage, Posit_Numeric_Types and Posit_User_Types. Fife is unchanged. Vendor sources remain in their pinned dependency with the [BERI license](Learn_Bluespec_and_RISCV_Design/TestRIG/vendor/BSV-RVFI-DII/LICENSE). The historical ordered-source tarball is absent from the release tree and its blob is unreachable from the publication branch.

**Historical evidence.** Private integration commit 45324e0996c17773bcc0357638817f5ade21cd87 retains the original inputs, archive, reports and logs. All 317 SHA-256 entries in its verification manifest matched their corresponding blobs. See the [verification report](verification/paul_bposit_contract_aligned/verification_report.md) for measured results and unexecuted suites.

**Clean checkout.** A fresh single-branch recursive clone used local repositories for the declared dependency URLs, without changing tracked URLs. All three gitlinks resolved and all 86 raw-input SHA-256 values matched. Both mkCodecTB and mkQuireTB compiled and linked with packaged BSC 2024.01 (ae2a2fc6), in an external build directory with one-entry testbench sizes. This was a build check, not a new numerical campaign.

**Publication status.** Local candidate only. Remote availability of these revisions has not been established. A public recursive-clone check must follow any separately authorized publication.
