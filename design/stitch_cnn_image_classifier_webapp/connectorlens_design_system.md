---
name: "ConnectorLens"
description: "Dark Tech Glassmorphism design system (Black & Emerald) for a charging cable connector image classification web app."
---

## Overview

ConnectorLens is a clean, tactile hardware-inspection web interface designed for everyday users and lab demos to identify charging cable connectors (`USB-C`, `Lightning`, `Micro-USB`, `USB-A`) using CNN models (`Simple CNN` and `MobileNetV3Small`).

The visual direction is **Obsidian & Emerald Tech Glass** in **dark mode**: deep obsidian-black tech-grid surfaces layered with translucent frosted-glass cards (`backdrop-blur`), emerald-green primary actions, and neon-mint accents for active CNN model selection, passed-threshold labels, and confidence indicators.

## Colors

The palette uses a deep tech-black ground (`#070B09`) paired with vibrant emerald green primary (`#34D399` / `#059669`) for primary analysis actions and emerald-mint secondary (`#34D399` / `#064E3B`) for active model selection and passed-threshold label readouts.

```yaml
colors:
  light:
    primary: "#0037B0"
    on-primary: "#FFFFFF"
    primary-container: "#1D4ED8"
    on-primary-container: "#CAD3FF"
    secondary: "#006C4A"
    on-secondary: "#FFFFFF"
    secondary-container: "#82F5C1"
    on-secondary-container: "#00714E"
    tertiary: "#7F2500"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#A73400"
    on-tertiary-container: "#FFC9B7"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000A"
    background: "#F7F9FB"
    on-background: "#191C1E"
    surface: "#F7F9FB"
    surface-dim: "#D8DADC"
    surface-bright: "#F7F9FB"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F2F4F6"
    surface-container: "#ECEEF0"
    surface-container-high: "#E6E8EA"
    surface-container-highest: "#E0E3E5"
    on-surface: "#191C1E"
    surface-variant: "#E0E1F4"
    on-surface-variant: "#434655"
    outline: "#747686"
    outline-variant: "#C4C5D7"
    inverse-surface: "#2D3133"
    inverse-on-surface: "#EFF1F3"
    inverse-primary: "#B7C4FF"
    shadow: "#000000"
    scrim: "#000000"
  dark:
    primary: "#34D399"
    on-primary: "#022C22"
    primary-container: "#059669"
    on-primary-container: "#1B1C1C"
    secondary: "#34D399"
    on-secondary: "#022C22"
    secondary-container: "#064E3B"
    on-secondary-container: "#A7F3D0"
    tertiary: "#6EE7B7"
    on-tertiary: "#022C22"
    tertiary-container: "#047857"
    on-tertiary-container: "#D1FAE5"
    error: "#FFB4AB"
    on-error: "#690005"
    error-container: "#93000A"
    on-error-container: "#FFDAD6"
    background: "#070B09"
    on-background: "#E2ECE7"
    surface: "#070B09"
    surface-dim: "#050807"
    surface-bright: "#1E2E27"
    surface-container-lowest: "#050807"
    surface-container-low: "#0C1310"
    surface-container: "#111B17"
    surface-container-high: "#17241E"
    surface-container-highest: "#1E2E27"
    on-surface: "#E2ECE7"
    surface-variant: "#1E2E27"
    on-surface-variant: "#A3B8AE"
    outline: "#526B5E"
    outline-variant: "#23382E"
    inverse-surface: "#E2ECE7"
    inverse-on-surface: "#0C1310"
    inverse-primary: "#059669"
    shadow: "#000000"
    scrim: "#000000"
```

## Typography

**IBM Plex Sans Thai** handles all Thai and English UI headings, labels, and body copy with crisp geometric legibility. **Source Code Pro** is reserved for monospace technical values such as model names (`Simple CNN`, `MobileNetV3Small`), confidence percentages, and inference latency.

```yaml
typography:
  display-md:
    fontFamily: "IBM Plex Sans Thai"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.5px
  display-md-mobile:
    fontFamily: "IBM Plex Sans Thai"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "IBM Plex Sans Thai"
    fontSize: 28px
    fontWeight: 600
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "IBM Plex Sans Thai"
    fontSize: 22px
    fontWeight: 600
    lineHeight: 30px
    letterSpacing: 0px
  title-lg:
    fontFamily: "IBM Plex Sans Thai"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 26px
    letterSpacing: 0px
  title-md:
    fontFamily: "IBM Plex Sans Thai"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  body-lg:
    fontFamily: "IBM Plex Sans Thai"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "IBM Plex Sans Thai"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  label-lg:
    fontFamily: "IBM Plex Sans Thai"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "IBM Plex Sans Thai"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.2px
  label-sm:
    fontFamily: "IBM Plex Sans Thai"
    fontSize: 11px
    fontWeight: 500
    lineHeight: 14px
    letterSpacing: 0.3px
  mono-md:
    fontFamily: "Source Code Pro"
    fontSize: 14px
    fontWeight: 500
    lineHeight: 20px
    letterSpacing: 0px
  mono-sm:
    fontFamily: "Source Code Pro"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

A **Focused Center Stage** layout bounded to `1080px` max-width on desktop (`1280px` viewport) with generous `24px`–`32px` studio padding. Built on a strict `4px` base spacing scale.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 40px
  page-margin: 32px
```

## Elevation & Depth

Hierarchy relies on **tonal surface layers** (`surface` -> `surface-container-low` -> `surface-container-lowest`) paired with **1px hairline borders** (`outline-variant`). Avoid heavy drop shadows or frosted glass blurs; keep surfaces flat, crisp, and instrument-like.

## Shapes

**Precision Chamfer**: cards and image dropzones use `8px` corners, interactive buttons and segmented controls use `6px` corners, and status chips/badges use `full` pill corners.

```yaml
rounded:
  sm: 4px
  DEFAULT: 6px
  md: 8px
  lg: 12px
  xl: 16px
  full: 9999px
```

## Motion & Micro-interaction

Motion is crisp and functional. Button presses, model toggles, and confidence bar transitions respond within `150ms`–`250ms` using `ease-out` deceleration. Nothing loops decoratively.

```yaml
motion:
  state-change:
    duration: 150ms
    delay: 0ms
    timingFunction: ease-out
  bar-fill:
    duration: 250ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
```

## Voice & Content Strategy

- **Tone**: Clear, helpful, and technical-friendly in Thai (`ภาษาไทย`), keeping model names (`Simple CNN`, `MobileNetV3Small`) and connector standards (`USB-C`, `Lightning`, `Micro-USB`, `USB-A`) in English.
- **Action Labels**: Use direct Thai verb phrases (`อัปโหลดรูปภาพ`, `วิเคราะห์ภาพ`, `เลือกโมเดล CNN`).
- **Metrics**: Always format percentages and latency with `tabular-nums` (e.g., `94.8%`, `18 ms`).

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Typography** → `@components/typography.html` — `typography-display`, `typography-body`, `typography-label`
