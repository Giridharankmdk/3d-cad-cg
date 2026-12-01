---
name: sw-restart-allowed
description: User allows Claude to close and restart SolidWorks itself when it hangs or runs out of memory
metadata:
  node_type: memory
  type: feedback
  originSessionId: 7e35d01b-53a9-4433-84ed-63e5e469204c
  modified: 2026-11-12T21:40:37.649Z
---

If SolidWorks gets stuck (hung call, memory swapping, e.g. 24 GB on the 16 GB machine), close it and restart it
yourself; don't wait for the user. (User, 2026-11-12, Hellcat build: "if u got stuck again u itself close the
solidworks and restart hereafter".)

**Why:** a frozen SolidWorks blocked the car build for a long time while waiting on the user.
**How to apply:** make sure the working part was saved (check file time vs last DONE log line), close only
SolidWorks (Stop-Process SLDWORKS), relaunch with sw_connect(launch=True), reopen the part, resume from the
failed stage. Mention the restart in the status update.
Graceful route first: `sw.CloseAllDocuments(True); sw.ExitApp()`, then wait for the process to go. ExitApp can
hang half-closed (2026-11-13 02:31: the process stayed for 30 min). If it's still there after ~60 s, Stop-Process it
*before* calling sw_connect, or the connect attaches to the dying process and blocks the MCP. Related: [[car-build-autonomous]].
