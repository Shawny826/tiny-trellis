# Antigravity `SessionStart` `systemMessage.metadata` panic (2026-12-03)

## Root cause

In Antigravity Language Server `1.5.20` (tested on Windows via `agy -p --log-file`), returning any non-empty `metadata` map on an injected `systemMessage` step — including the documented `metadata.user_markdown` key — causes Antigravity's hook runner to panic after `protojson` unmarshaling:

```text
hook "jsonhook__tiny-trellis_SessionStart_0_0" panicked: type mismatch: cannot convert string to message
  protoreflect.Value.Message(...)
  utils.scrubMessage.1.1 (proto_utils.go:34)
  (*mapReflect).Range (convert_map.go:108)
  utils.ScrubInternalFields (proto_utils.go:17)
  hookcaller.CallSessionStartHook (hookcaller.go:186)
```

`systemMessage.metadata` is a `map<string, string>`, but `utils.scrubMessage` iterates map fields via `mapReflect.Range` and calls `Value.Message()` on each map value without checking whether the value kind is a message. Antigravity catches the panic as a failed hook and continues the session, discarding the entire `injectSteps` payload (both `systemMessage` and `user_markdown`).

## Verification

- Removing `metadata` so `SessionStart` outputs `{"injectSteps": [{"systemMessage": {"systemMessage": "..."}}]}` eliminates the panic and injects the `<SYSTEM_MESSAGE>` step before the first model turn.
- `Stop` hook output (`{"decision": "allow"|"continue", "reason": "..."}`) contains no map fields and is unaffected.
- Regression coverage: `AntigravityHookProtocolTest.test_session_start_returns_english_system_message_without_metadata` in `tests/test_ux_and_platforms.py` asserts `"metadata" not in step`.
