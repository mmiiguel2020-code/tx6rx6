---
name: esp32-midi-git-workflow
description: 'Use when modifying the ESP32-S3 USB MIDI or ESP-NOW firmware, FL Studio controller scripts, CC mappings, PlatformIO build or upload flows, or session checkpoint workflow in this repository. Guides git-first execution, target selection, validation, documentation sync, and checkpoint completion.'
argument-hint: 'Describe the change you want to make, target board or folder, and whether build or upload should be validated.'
---

# ESP32 MIDI Git Workflow

## What This Skill Produces

This workspace skill standardizes changes in this repository so firmware, FL Studio mappings, and project documentation stay aligned while preserving the repo's git-first workflow.

## When to Use

- Change USB MIDI firmware in `src/main.cpp`
- Change ESP-NOW TX or RX firmware under `midi 2 placas 6mas6 inalambrico espnow/`
- Adjust CC mappings, button behavior, or track routing
- Update FL Studio integration under `fl_studio/`
- Validate with PlatformIO build or upload
- Finish a session with a git checkpoint

## Procedure

1. Identify the target scope before editing.
   - USB controller only: work in `src/main.cpp` and matching `fl_studio/` files.
   - Wireless TX or RX: work in `midi 2 placas 6mas6 inalambrico espnow/` and mirrored export copies only if the task requires both.
   - Mapping change: assume firmware, FL Studio script, setup docs, and repo instructions may all need updates.

2. Confirm git context and preserve user changes.
   - Inspect current branch and dirty state.
   - Do not revert unrelated work.
   - Keep the repo's branch-per-task and checkpoint discipline.

3. Make the smallest coherent code change.
   - Preserve the existing MIDI semantics unless the task explicitly changes them.
   - Current project rules to protect:
     - CC `30..35`: exclusive group
     - CC `20..25`: independent on/off group
     - USB serial port should use autodetection, not a fixed COM port

4. Synchronize dependent artifacts when behavior changes.
   - If CC mappings or button logic change, update:
     - `fl_studio/device_ESP32S3_MuteLED.py`
     - `fl_studio/FL_STUDIO_SETUP.md`
     - `.github/copilot-instructions.md`
   - If the same logic exists in mirrored folders, update only the copies required by the task and note any intentional divergence.

5. Validate at the correct level.
   - Minimum: run PlatformIO build.
   - If the user asks for hardware validation, use the repo upload task or TX upload checkpoint script.
   - Prefer task-based commands already defined in the workspace when available.

6. Close with an auditable result.
   - Summarize what changed, what was validated, and what remains unverified.
   - If ending a work session, run the checkpoint workflow so the state is saved in git.

## Decision Points

- If the request affects only local logic and not mappings, skip FL Studio doc updates.
- If upload is blocked by serial detection or hardware access, still preserve the code changes and record the failure state clearly.
- If multiple folder copies differ, inspect before editing instead of assuming all copies must match.
- Treat this as a strict workflow for this repository, not as a generic ESP32 template.

## Completion Checks

- Target file set was chosen intentionally
- No unrelated changes were reverted
- Mapping-sensitive docs were updated when needed
- Build or upload status is explicitly recorded
- Session-ending work is checkpointed in git when requested

## Repo Facts To Preserve

- Main USB firmware entry point: `src/main.cpp`
- FL Studio script baseline: `fl_studio/device_ESP32S3_MuteLED.py`
- Board target: `esp32-s3-devkitc-1`
- Framework: Arduino with TinyUSB on PlatformIO
