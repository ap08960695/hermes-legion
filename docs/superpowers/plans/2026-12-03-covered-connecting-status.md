# Covered Connecting Status Implementation Plan

> **For agentic workers:** Execute the steps in order with regression evidence; preserve the lane's isolation and resource rules.

**Goal:** Avoid painting the connecting status only while the setup card demonstrably hides it, without changing visible or accessibility behavior.

**Architecture:** A conservative DOM guard observes the setup card, status geometry, relevant style and phase changes. It applies a paint-only clip only while the card is opaque, fully covers the text, and is above it. Any uncertainty releases the clip. The setup component owns the guard lifecycle and removes it before the card is dismissed.

**Tech Stack:** React, TypeScript, CSS, Electron, Vitest, isolated Xvfb.

**Spec:** The lane brief requires behavior-preserving Desktop performance fixes with five-run before/after measurements.

## Global Constraints

No gateway code, real user home, GPU, paid APIs, other lanes or non-owned processes. Retain visible status and accessibility; preserve setup, recovery and focus behavior. Use the specified memory and CPU scope.

### Task 1: Guard and regression

- [x] Add failing tests for opaque cover, transparent/animated/uncertain styles, geometry changes, phase exit, card removal and cleanup.
- [x] Implement a conservative guard and a clip that does not change layout or accessibility; skip the optimization if browser observation APIs or proof are unavailable.
- [x] Verify actual Electron pixels, accessibility text and immediate release at normal/minimum/zoomed layouts; run focused component tests.

### Task 2: Measure and package

- [x] Measure at least five fresh runs against the prior fix using the same harness; record CPU samples and PSS limitations.
- [x] Verify bundle budget, patch reverse/apply, source preparation, cleanup and staged release inventory.
Update the lane report and performance evidence; scan if available, commit one performance change and push the lane branch.
