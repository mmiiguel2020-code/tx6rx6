---
name: esp32-midi-change
description: "Implement a repo-specific ESP32 MIDI, FL Studio, or PlatformIO workflow change with git-first validation"
argument-hint: "Describe the change, target folder or board, and whether build or upload should be validated"
agent: agent
---

Follow the git workflow rules documented in this repository (branches per task, checkpoint commits, and TX upload helpers).

Apply this prompt to a single change request in this repository.

Task input:
- The user argument describes the requested change, target area, and desired validation level.

Execution requirements:
- Determine the correct scope before editing: `src/`, `fl_studio/`, `espnow_workspace/` (root folder containing TX/RX PlatformIO environments), docs, or checkpoint scripts.
- Preserve existing user changes and do not revert unrelated work.
- Keep the repo's git-first workflow visible in the work: branch awareness, minimal coherent edits, and explicit validation status.
- If behavior or CC mappings change, also update the matching FL Studio script, setup docs, and repo instructions when required.
- Prefer workspace tasks for build, upload, and monitor when applicable.
- State clearly what was validated and what could not be validated.

Output format:
- Start with a short plan.
- Perform the implementation.
- End with a concise summary of changed files, validation status, and any follow-up needed.

User request:

`$ARGUMENTS`