# Development and Validation of a Sliding Type Continuous Passive Motion Automation Device for Evaluation and Rehabilitation of Frozen Shoulder: A Pilot Study

- **Authors:** Lee et al.
- **Year:** 2025
- **Journal:** *Frontiers in Rehabilitation Sciences* (2025)
- **Category:** Pathological Stiffness, Contractures & Spasticity (Elderly & Care Settings)

## Study Overview
Evaluated patients with **adhesive capsulitis (frozen shoulder)** using a robotic continuous passive motion (CPM) device and inertial measurement units (IMUs) to objectively measure passive torque–angle curves during shoulder mobilization.

## Key Quantitative Findings
- **Standardized Stiffness Metric ($\text{Nm/}^\circ$):** Computed passive joint stiffness via **first-order linear regression** of the passive torque (Nm) vs. ROM (°) curve strictly across the **terminal 50% to 100%** of passive range in each direction (isolating capsular end-range resistance from early-range slack).
- **Capsular Pattern of Restriction:** Confirms severe global loss of both active and passive ROM: **External Rotation** most restricted (often **<30°** vs. ~90° normal), followed by **Abduction** and **Flexion**.

## Pattern Candidate for `joint_v1` / CaTARo-C
- **Piecewise "50%–100% Terminal Ramp" Curve:** Provides a clean mathematical recipe for `CaTARo-C`'s **Frozen Shoulder / Contracture** mode: keep resistance minimal in the first 0%–50% of the allowed arc, then apply a linear stiffness slope ($\text{Nm/}^\circ$) from 50% to 100% of the target ROM.

