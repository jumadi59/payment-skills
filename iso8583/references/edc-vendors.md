# From EDC callbacks to ISO 8583

## Establish message ownership

Identify the vendor, model, SDK family, interface, transaction type and host profile. Confirm the active path from the integration code or authorized manual. SDK names are search hints. A brand can support several architectures.

- **App packs ISO.** Compare the kernel output, normalized fields, packed body and response delivered back to the active transaction. Use synthetic bytes or metadata such as tag IDs, lengths, event order and locally assigned attempt labels.
- **Payment app or gateway packs ISO.** Trace the documented sale reference, status inquiry and completion response. Do not infer raw fields from a receipt, send a second authorization or request hidden card data.
- **External reader.** Identify the owner of the host connection. Reader command framing, host framing and the ISO body have separate lengths, acknowledgements and deadlines.

Use the acquirer's profile for MTI, DE3, DE22, mandatory tags, DE39 mapping, recovery rules and encoding. A terminal brand cannot supply those values. If the SDK is unknown, identify the packer and compare the first two observable boundaries before asking for more information.

## Integrated terminals

| Vendor and integration | Where to compare the device and host |
| --- | --- |
| **PAX** DAL / contact EMV / contactless entry | If only tap lacks DE55 tags, compare the selected scheme kernel's tag inventory with the contact inventory. Check each TLV read status and returned length. Never fill absent tap tags from the last inserted card. |
| **SUNMI** PayLib V2 | At `onOnlineProc`, compare the requested tag set, `getTlvList` result length and bytes placed in DE55. Exclude unused buffer space. On return, check the documented status and issuer data passed to `importOnlineProcStatus` separately from the final device result. |
| **Newland** NSDK / EMV L3 | Determine whether L3 provides a complete TLV sequence or individual values. Compare the delivered representation with the packager input. Check for duplicate tag headers or an extra hex conversion at the L3 adapter. |
| **NEXGO** SmartPOS / `EmvHandler2` | Check the processing flow and data source used at `onOnlineProc`. Trace the host decision and issuer data into the SDK's online result object. Verify its completion status independently of DE39. |
| **TOPWISE** AIDL / transaction manager | Identify who builds DE55. If the manager supplies a TLV block, check whether the app also appends tags from direct kernel reads. Preserve legitimate repeated objects and compare against the host's exact tag list. |
| **Ingenico** USDK / managed sale | For direct USDK, check the EMV event payload and the response passed to its pending handler. For a managed sale, correlate the payment app's request reference and result with the gateway report before assigning an ISO-level cause. |
| **Verifone** device service / ECR | Determine whether the ECR receives a payment result or raw ICC data. After an ECR timeout, compare the terminal's documented status with the local attempt before deciding whether host recovery is needed. |
| **Urovo** EMV / NFC callbacks | Verify the entry mode comes from the successful interface. A phone confirmation or second tap prompt must not generate another financial request for the same attempt. Check the number of host sends. |
| **WizarPOS** CloudPOS / JNI | At the online event, compare native buffer lengths with the application copy. On response, check the documented representation of the online result, ARC and issuer data before resuming the native transaction. |
| **Centerm** Cpay | Compare the request at `onRequestOnline` with the response import and `onTransResult`. If DE39 indicates approval but the end event disagrees, retain both states for host-specific reconciliation. |
| **FEITIAN** FT SDK | Inspect whether a TLV accessor returns value bytes, full TLVs or a separate length. Check the first mismatched inner length before changing the outer DE55 prefix. |
| **Telpo** EMV service / scheme listener | Compare the scheme-specific tag output with what the common packer consumes. If DE4 and 9F02 disagree, check the amount unit, exponent and conversions at transaction start and packing. |
| **Wiseasy** WiseSDK | Map the actual completed card slot and CVM outcome through the acquirer's rules. If a user switches from tap to insert, check for stale DE22 or DE55 from the previous search. |
| **Kozen** POI EMV core | Compare the online callback's data snapshot with the packer's input. Verify that a pending PIN or CVM interaction has not been recorded as completed by the mapper. |
| **SmartPeak** reader manager | Locate the component producing EMV data. A PICC presence event cannot establish an EMV entry mode or provide the required ICC block. Trace the payment component's output before packing. |
| **NEWPOS** L2 / contactless wrapper | Compare which path provides the online block and which consumes the reply. Check for application code treating a local L2 return code as DE39. |
| **ANFU** / SZANFU binder | Correlate the binder session, online event and send count. After reconnection, distinguish a repeated callback from a new request using the original transaction identity. |
| **Tianyu** EMV transaction listener | Compare the amount and transaction type supplied to the EMV device with DE4 and the host's processing-code mapping. Check for a second conversion in the listener adapter. |
| **Sunyard** online result handler | Check whether response data was delivered to the pending handler before timeout. If late, preserve the original request identifiers and inspect the host recovery state. |
| **VENDOTEK** IntelliReader | Distinguish a reader transaction record from a host response. For an unattended device, correlate the reader operation, host request and vend decision separately, including delayed completion. |

## External readers and mPOS

| Vendor and integration | Where to compare the device and host |
| --- | --- |
| **PAX** EasyLink | Separate the command envelope from its ICC payload. Compare the report's documented payload length to the byte count entering the ISO packager. Exclude reader command headers. |
| **Newland** ME SDK | Match the controller's online request to the original host response. If second issuance is required, verify the controller received issuer data and completed. A second issuance step does not imply another host authorization. |
| **TOPWISE** mPOS | Compare the reader's online response object and final outcome. A BLE acknowledgement alone cannot settle the financial state. Test a lost connection after host approval. |
| **BBPOS** BBDevice | Confirm whether the reader's online payload is an opaque gateway envelope or exposed TLV. Follow the processor contract for an opaque payload. Do not parse it as DE55 or log it. |
| **ANFU** reader controller | Compare command completion, delivery of the online result and the final reader event. If the link drops, determine whether the host already received a request before any retry. |

## Worked case

A synthetic PAX tap test returns `9F02060000000012505F2A020360`. The host profile specifies binary DE55 and an ASCII three-digit length in transmitted bytes. The kernel supplied 14 bytes. If the adapter sends 28 ASCII characters prefixed with `014`, the receiver consumes only half the text. Fix the extra hex encoding at the adapter and assert 14 binary bytes after `014`. A different host accepting ASCII hex may require `028`. See [wire checks](wire-checks.md) for the full frame offsets.
