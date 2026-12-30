# EMV diagnostics by EDC vendor

## Choose the applicable path

Start with the model, interface (insert, tap or external reader), SDK family and version. Use the project's dependency manifest and the active transaction call site. An installed printer or scanner library does not identify the payment kernel. Match symbols below as search hints, then verify their signatures and event order against that release's vendor documentation. They are not portable API calls.

If the app delegates to a separate payment application over an intent, ECR protocol or cloud API, use its documented transaction status and recovery interface. The app may never see a kernel callback. For an unknown SDK, trace detection, kernel start, any required continuation, online request and terminal outcome without inventing method names. Ask for one missing discriminator only if it changes the next step.

## Integrated terminals

| Vendor and SDK clue | First check for this integration |
| --- | --- |
| **PAX** NeptuneLite / DAL, `EMVApi`, `ClssEntryApi` | If insert works and tap fails, separate PICC detection from contactless entry point selection. Check which scheme kernel entry selected and whether the app reads that kernel's TLVs. A successful DAL read alone does not confirm kernel startup. |
| **SUNMI** PayLib V2, `SunmiPayKernel`, `EMVListenerV2` | Confirm the payment service was connected for the current session. If stuck at `onOnlineProc`, check whether the same EMV session received `importOnlineProcStatus`, its return status and subsequent `onTransResult`. Check for a disconnect or cancellation in between. |
| **Newland** NSDK and EMV L3, `EmvL3` | Separate reader initialization from the L3 transaction. If detection succeeds but selection never begins, check the L3 initialization result, enabled media and whether an independent search still owns the reader. |
| **NEXGO** SmartPOS, `EmvHandler2`, `OnEmvProcessListener2` | Check the configured processing flow and entry mode. At a pause, identify which listener request is outstanding. Determine whether the chosen flow expects online continuation or already returned a final result. |
| **TOPWISE** (also spelled Topwize), `AidlCheckCard`, `AidlEmvL2`, `AidlEntry` | Distinguish direct AIDL control from a transaction manager wrapper. For insert, follow the contact L2 path. For tap, capture the selected entry kernel and any restart or second-presentation outcome. Check whether both layers tried to resume one transaction. |
| **Ingenico** USDK, `UEMV`, `EMVEventHandler` | Confirm the device service and EMV interface are available. If selection or CVM stalls, identify the last event that required an answer and check that it reached the active handler before its deadline. |
| **Verifone** Android device service, `IEMV`, or managed payment app | Establish whether the app controls the reader or initiates a sale through a payment app. With direct access, separate insert/RF search from EMV processing. With a managed sale, inspect the app result and transaction reference. |
| **Urovo** `EmvNfcKernelApi`, `EmvListener` | Compare the contact request with `onNFCrequestOnline` and `onNFCTransResult` on tap. Distinguish a phone confirmation or second tap prompt from a final decline before closing the reader. |
| **WizarPOS** CloudPOS, `EMVJNIInterface` | Track the native transaction state across application selection and online processing. When the wrapper reports an online request, verify the result reaches the same active native session before processing resumes. |
| **Centerm** Cpay, `EmvKernelDevice`, `IEmvKernelListener` | If the wait persists after `onRequestOnline`, verify the response was submitted while the listener was active and inspect the end event at `onTransResult`. |
| **FEITIAN** FT SDK, `IEMVEventHandler` | Identify whether contact or contactless application parameters were loaded for this interface. If the candidate list is empty, compare enabled AIDs and the application selection result before diagnosing online handling. |
| **Telpo** `EmvService`, `EmvServiceListener` | Separate smart-card or NFC device access from EMV service readiness. For a tap-only failure, identify the selected scheme listener and its outcome before looking for a contact callback. |
| **Wiseasy** WiseSDK, `EmvCardListener`, `InteractionPoint` | Check the card slot and outstanding interaction. A request to see the phone or change interface needs the documented user action. Record whether the prior search stopped before the next one began. |
| **Kozen** `POIEmvCoreManager`, `IPosEmvCoreListener` | Distinguish the card manager's detection result from the EMV core listener. On a stalled PIN or online step, verify the continuation targets the active core transaction. |
| **SmartPeak** `PosCardReaderManager`, `PosPiccCardReader` | If only a PICC reader is present, identify the separate component performing EMV selection and transaction processing. Confirm the reader has been released or handed over per the SDK contract. |
| **NEWPOS** `EMV_L2_FUNC` or contactless wrapper | If insert succeeds but tap fails, compare the actual L2 and contactless result paths. Check the scheme outcome before reusing the contact completion sequence. |
| **ANFU** / SZANFU, `IEmvBinderService` | Check binder availability, kernel registration and callback lifetime. If the service reconnects, reconcile the interrupted session before permitting another payment. |
| **Tianyu** `EMVDevice`, `EMVTransListener` | Confirm that the reader event started the EMV transaction with the intended terminal configuration. Match each online request to the final callback of that attempt. |
| **Sunyard** `IEmv`, `OnOnlineResultHandler` | Trace the handoff from the wait-card listener to the EMV handler. Verify the online response reached the correct pending handler after any screen lifecycle change. |
| **VENDOTEK** IntelliReader | Identify which side owns polling and which owns the transaction. For unattended taps, distinguish card removal, transport disconnect and transaction completion before rearming polling. |

## External readers and mPOS

| Vendor and SDK clue | First check for this integration |
| --- | --- |
| **PAX** EasyLink, `EasyLinkSdkManager` | Separate link readiness, command acceptance and the reader's transaction report. If a report requests input, check the response went to that reader session. |
| **Newland** ME SDK, `EmvTransController` | Check the controller's online event. Where a `SecondIssuanceRequest` is required, check its result on the same connection before finishing the controller. |
| **TOPWISE** mPOS, `MposEmvOnlineResp`, `MposEmvOutCome` | Verify the BLE command was acknowledged and a transaction outcome followed. Check the reader's reported outcome if disconnection occurs between those events. |
| **BBPOS** `BBDeviceController` | Match the connected reader and transaction to `onRequestOnlineProcess`. Check whether `sendOnlineProcessResult` was accepted and whether the final reader event arrived before disconnect. |
| **ANFU** `CAFSwipeController`, `AFSwipeControllerListener` | Identify the active command and reader session. Separate a transport acknowledgement from completion of the card operation when callbacks arrive after reconnect. |

## Worked case

A SUNMI PayLib V2 test reports `onOnlineProc`, a host approval, then a service disconnect with no final callback. The last confirmed device step is the online request. Check the return status of the response import and whether the service generation changed. If completion remains unknown, use the approved status or reconciliation flow. A fake-service test should deliver a late callback from the old session and verify it cannot finalize a new sale.
