# 黒箱 — KUROBAKO

**Exploring the black box.**

Kurobako is an independent, experimental research laboratory focused on
evaluating open-source tools for binary analysis, embedded systems,
system architecture and hardware emulation.

The project provides a reproducible, containerised environment for
exploring, comparing and understanding the capabilities and limitations
of existing research tools, as well as developing complementary utilities.

## ⚠️ DISCLAIMER

> [!WARNING]
> **THIS PROJECT IS EXPERIMENTAL AND INTENDED EXCLUSIVELY FOR
> EDUCATIONAL AND RESEARCH PURPOSES.**
>
> **ALL CODE, TOOLS, EXPERIMENTS AND DOCUMENTATION ARE PROVIDED
> "AS IS", WITHOUT WARRANTY OF ANY KIND.**
>
> **KUROBAKO IS NOT AFFILIATED WITH, ENDORSED BY OR SUPPORTED
> BY ANY HARDWARE MANUFACTURER OR REFERENCED THIRD-PARTY PROJECT.**
>
> **THE TOOLS AND EXPERIMENTS PROVIDED BY THIS PROJECT ARE NOT
> VALIDATED OR INTENDED FOR USE ON PHYSICAL DEVICES.**
>
> **IMPROPER USE MAY RESULT IN PERMANENT HARDWARE DAMAGE,
> DEVICE BRICKING, DATA LOSS, LOSS OF CALIBRATION DATA,
> WARRANTY INVALIDATION AND REPAIR COSTS.**
>
> **NO ORIGINAL OR MODIFIED PROPRIETARY BINARIES ARE HOSTED
> OR DISTRIBUTED THROUGH THIS REPOSITORY.**
>
> **USERS ARE RESPONSIBLE FOR ENSURING THAT THEIR ACTIVITIES
> COMPLY WITH APPLICABLE LAWS, COPYRIGHTS AND LICENSES.**
>
> **TO THE MAXIMUM EXTENT PERMITTED BY APPLICABLE LAW,
> THE AUTHORS AND CONTRIBUTORS SHALL NOT BE LIABLE FOR ANY
> DAMAGE, LOSS OR CLAIM ARISING FROM THE USE OF THIS PROJECT.**

## Research objectives

- Evaluate existing open-source research tools.
- Explore binary structures and embedded system architectures.
- Investigate hardware emulation capabilities.
- Develop complementary research utilities.
- Document technical findings and tool limitations.
- Establish reproducible and isolated experimentation workflows.

## Research projects

Kurobako explores the capabilities of the following independent projects:

| Project | Research area |
| --- | --- |
| [OpenFugaku Tools](https://github.com/openfugaku/openfugaku-tools) | System analysis and emulation |
| [Open Camera Firmware](https://github.com/iampaulc/open-camera-firmware) | Binary formats and processing |
| [FFFW](https://github.com/tiredboffin/fffw) | Binary structures and analysis |
| [Fujihack](https://github.com/fujihack/fujihack) | Embedded system architecture |

Additional technologies under consideration:

- [Ghidra](https://github.com/NationalSecurityAgency/ghidra)
- [Unicorn Engine](https://github.com/unicorn-engine/unicorn)
- [Dynarmic](https://github.com/lioncash/dynarmic)
- [Python](https://www.python.org/)

Each third-party project remains subject to its respective license.

## Research principles

- Open-source tooling.
- Reproducible experiments.
- Isolated execution environments.
- Local processing of proprietary data.
- No distribution of proprietary binaries.
- No physical device testing within the current research scope.
- Respect for intellectual property and third-party licenses.
- Safety by design.

## Development environment

Kurobako uses Docker to provide a consistent and isolated
research environment.

### Requirements

- Git
- Docker
- Docker Compose v2

### Getting started

```bash
git clone https://github.com/Legrandk/kurobako.git
cd kurobako
docker compose build
docker compose run --rm dev
```

### Local experiments

See [the simplified research workflow](research/workflow.md) for a single-command
local extraction and baseline emulation experiment. It does not create an update image
or require a physical device.

### Environment isolation

The research environment is designed around the following restrictions:

- Non-root execution.
- Read-only container filesystem.
- Disabled network access at runtime.
- Dropped Linux capabilities.
- No privilege escalation.
- No access to physical devices.
- Read-only research inputs.
- Isolated local workspace.

## Repository policy

This repository contains original source code, research utilities,
automation scripts, documentation and tests.

Proprietary inputs, generated binaries, extracted data and private
research artefacts must remain outside version control.

Third-party material must not be committed unless its distribution
is permitted by the applicable license.

## License

Kurobako's original contributions are released under the MIT License.

This license does not extend to third-party software, proprietary
binaries, trademarks or copyrighted material.

See [LICENSE](LICENSE) for details.

---

**Open-source tools. Private experiments. Safety first.**
