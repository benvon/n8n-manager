# Operator Fork Workspace

This directory tracks the Phase 2 implementation work for a maintained fork of `jakub-k-slys/n8n-operator`.

## Contents

- `patches/`: Proposed patch sequence for CRD and controller behavior changes.
- `tracking.md`: Ongoing status and upstream sync checkpoints.

## Workflow

1. Fork upstream operator repository.
2. Apply patch set in order.
3. Build and publish internal operator image.
4. Update overlays to consume fork image and CRD.
