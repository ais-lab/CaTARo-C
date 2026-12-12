# How Do We Derive Theoretical ROM and Resistance Ranges for Elderly Joints?
*(Reproducing & Evaluating Elderly Joint Stiffness on Joint Module v2)*

## 1. The Problem
Caregiving trainees usually practice on stiff mannequins or healthy classmates, which do not feel like an elderly patient whose arm has a limited bend, tight end-range, or reflexive tensing ([Sugiyama_B4_Progress_Summary.md](../Sugiyama_B4_Progress_Summary.md)).

**Joint Module v2** ([3dprint/v2/README.md](../3dprint/v2/README.md)) solves this with a compact **friction clutch**: a small motor (`SG90`) squeezes stacked discs together to change how hard the joint is to turn, while an angle sensor (`AS5600`) tracks where and how fast the arm moves.

To prove v2 actually feels like an elderly joint, we have to answer two questions:
1. **How can simple friction imitate a human joint?** Fixed friction feels flat and uniform, whereas a real elderly joint gets tighter near its limit and tenses up when moved too fast.
2. **Where do the target numbers come from?** No single medical study lists full resistance curves for *healthy* elderly shoulders and elbows, so we combine findings from several clinical and robotics studies ([related_work/README.md](../related_work/README.md)).

---

## 2. Key Terms in Plain Language

![Overview: Elderly Shoulder ROM Shrinkage and Resistance Types](images/fig0_elder_rom_and_friction_types.png)

* **ROM (Range of Motion):** How many degrees a joint can comfortably bend before stopping.
* **Torque ($\tau$, in $\text{Nm}$):** Twisting resistance at the joint—equal to the pushing force ($\text{N}$) multiplied by how far from the joint you push ($\text{m}$).
* **Friction (Drag):** Resistance that opposes whichever way you move the arm. Unlike a spring, friction **stays put when you let go** instead of bouncing back.
* **Hysteresis:** The gap between the force needed to push forward and pull back. In older joints, tissue wear increases this back-and-forth energy loss.
* **Rotational Stiffness ($K$, in $\text{Nm/}^\circ$ or $\text{Nm/rad}$):** How quickly resistance rises as you bend the joint further—on a torque-vs.-angle graph, it is simply the **slope**. *(Note: $1\text{ rad} \approx 57.3^\circ$, so $\text{Nm/rad} = \text{Nm/}^\circ \times 57.3$.)*
* **Contracture:** A stiff, shortened joint (common in nursing-home care) that stops much earlier than normal.
* **Guarding:** When an elderly person reflexively stiffens their arm if a caregiver moves it too fast or jerkily.

---

## 3. How v2 Imitates Elderly Joint Feel
By adjusting the motor squeeze ($N$) in real time using the angle sensor ($\theta_1$) and movement speed ($\omega$), v2 creates three human-like behaviors:

![Figure 1: Rotational Friction Modes and Torque-Angle Measurement Principle](images/fig1_friction_modes_and_measurement.png)

1. **Steady Drag (Fixed Squeeze — Fig. 1A):** Holding the motor still creates a flat rectangular loop ($+\tau_f$ forward, $-\tau_f$ backward). This reproduces the extra back-and-forth energy loss (**hysteresis**) seen in aging joints ([Such et al., 1975](../related_work/such_1975_knee_stiffness_hysteresis.md)).
2. **End-Range Tightening (Angle-Based Squeeze — Fig. 1B):** Keeping the squeeze light in mid-range and ramping it up near the ROM limit turns flat friction into a rising slope ($K_{\text{eff}} = \Delta\tau / \Delta\theta$). This mimics how elderly joints feel loose in the middle but tighten early near the end ([Gajdosik et al., 1999](../related_work/gajdosik_1999_elderly_passive_torque.md); [Lee et al., 2025](../related_work/lee_2025_frozen_shoulder_stiffness.md)).
3. **Fast-Motion Guarding (Speed-Based Squeeze — Fig. 1B):** Increasing the squeeze when the arm is moved quickly keeps resistance gentle during slow care, while stiffening sharply during jerky motion ([Ochala et al., 2004](../related_work/ochala_2004_aging_musculotendinous_stiffness.md); [Alibiglou et al., 2008](../related_work/alibiglou_2008_intrinsic_reflex_stiffness.md)).

---

## 4. How We Measure Friction on the Load Cell
In our test rig ([animate_loadcell_ja.py](../3dprint/v2/animate_loadcell_ja.py)), a handheld force sensor (load cell) pushes the arm at **$r = 90\text{ mm}$ ($0.090\text{ m}$)** while the `AS5600` records angle $\theta_1$:

1. **Turn Force into Torque:** $\tau = F \times 0.090\text{ m}$ *(testing flat/horizontally avoids arm-weight errors)*.
2. **Find Clean Friction ($\tau_f$):** Sweep forward and backward at steady speed, then take half the gap between the two lines (Fig. 1A):
   $$\tau_f = \frac{\tau_{\text{forward}} - \tau_{\text{reverse}}}{2}$$
   *(This automatically cancels sensor zero-offset. The brief peak right before motion starts is static "breakaway" friction.)*
3. **Measure Stiffness & Guarding:**
   - **Angle mode:** Measure the slope $\Delta\tau_f / \Delta\theta$ over the end-range ramp.
   - **Speed mode:** Compare resistance during a slow sweep ($5^\circ/\text{s}$) vs. a fast sweep ($60^\circ/\text{s}$).

---

## 5. How We Derive Elderly Targets & Compare with Literature

Because no single paper has all elderly upper-limb numbers, we build our target settings in **four simple steps**:

1. **Pick the ROM limit ($\theta_{\max}$):** Use clinical age surveys—around **$140^\circ\text{–}145^\circ$** shoulder lift for healthy 75–84-year-olds ([Gill 2020](../related_work/gill_2020_shoulder_rom_normative.md)), or **below $70^\circ\text{–}100^\circ$** for contractures ([Offenbächer 2014](../related_work/offenbacher_2014_elderly_contractures.md); [Lee 2025](../related_work/lee_2025_frozen_shoulder_stiffness.md)).
2. **Pick the torque range ($\tau_{\text{base}} \to \tau_{\max}$):** Keep mid-range light (**~0.10 Nm**; [Chesworth 1989](../related_work/chesworth_1989_passive_ankle_stiffness.md)) and match peak care resistance to the Japanese **CaTARo** care-robot benchmark (**0.42–0.73 Nm**; [Wu 2018](../related_work/lee_wu_2018_cataro_joint_torque.md)), up to v2's **0.81–0.98 Nm** limit.
3. **Calculate the ramp width ($\Delta\theta$):** Choose a human upper-limb stiffness slope $K_{\text{target}}$ ([Alibiglou 2008](../related_work/alibiglou_2008_intrinsic_reflex_stiffness.md)) and divide v2's torque span ($\Delta\tau = 0.71\text{ Nm}$) by it:
   $$\Delta\theta = \frac{\Delta\tau}{K_{\text{target}}}, \qquad \text{Ramp starts at } \theta_0 = \theta_{\max} - \Delta\theta$$
4. **Set the speed jump:** Add a **~55%** resistance jump ([Ochala 2004](../related_work/ochala_2004_aging_musculotendinous_stiffness.md)) or high-drag step when the caregiver moves too fast.

#### Example v2 Settings (`0.10 → 0.81 Nm`, $\Delta\tau = 0.71\text{ Nm}$)

| Patient Mode | Target ROM ($\theta_{\max}$) | Target Stiffness ($K$) | Ramp Window ($\theta_0 \to \theta_{\max}$) | Speed Rule |
| :--- | :---: | :---: | :---: | :--- |
| **Healthy Elderly** | $145^\circ$ | $2.0\text{–}8.1\text{ Nm/rad}$ (`0.036–0.14 Nm/°`) | Last $5^\circ\text{–}20^\circ$ ($125^\circ\text{–}140^\circ \to 145^\circ$) | +55% jump if moved fast |
| **Contracture / Frozen** | $80^\circ\text{–}90^\circ$ | $\ge 20\text{ Nm/rad}$ (hard stop) | Last $\le 2^\circ$ before limit | High breakaway lock |
| **Flaccid (Hemiplegia)** | Full ($180^\circ$) | $0\text{ Nm/rad}$ | None (motor at $0^\circ$) | None |

![Figure 2: Quantitative Benchmarks of v2 Load-Cell Envelope vs. Related Work](images/fig2_v2_vs_human_benchmarks.png)

### How Well Does v2 Match Real Human Numbers?
* **Torque Magnitude (Fig. 2A — 1:1 Match):** v2's **0.10–0.81 Nm** ($1.1\text{–}9.0\text{ N}$ on the load cell; **0.98 Nm** theoretical max) directly covers the **0.42–0.73 Nm** CaTARo elderly care-training range. *(Ankle torques in [Gajdosik 1999](../related_work/gajdosik_1999_elderly_passive_torque.md) reach ~12.6 Nm because legs support body weight, so those studies are used only for the curve shape.)*
* **Stiffness Slope (Fig. 2B — Good Upper-Limb Overlap):** Over a $2^\circ\text{–}20^\circ$ end-range ramp, v2 produces **2.0–20.3 Nm/rad** (`0.036–0.36 Nm/°`), overlapping **healthy elbows (2–25 Nm/rad)** and **normal shoulders (10–35 Nm/rad)** ([Alibiglou 2008](../related_work/alibiglou_2008_intrinsic_reflex_stiffness.md)). Severe contracture slopes (**40–80+ Nm/rad**) exceed v2's 0.98 Nm ceiling and are instead represented as a sharp **hard stop** ($\Delta\theta \le 1^\circ$).
* **Japanese Elderly Studies:** Domestic clinical standards (JOA/JARM) and studies (Hirata et al., 2020; Kubo et al.; Nakamura et al.) confirm that shoulder rotation and ankle bending decline most with age—driven increasingly by non-muscle tissues—while **CaTARo** ([lee_wu_2018_cataro_joint_torque.md](../related_work/lee_wu_2018_cataro_joint_torque.md)) provides the directly comparable Japanese upper-limb torque benchmark.

---

## 6. Related Files in This Repo
* **Project Progress & Prior Prototypes:** [Sugiyama_B4_Progress_Summary.md](../Sugiyama_B4_Progress_Summary.md)
* **Joint Module v2 Hardware Specs:** [3dprint/v2/README.md](../3dprint/v2/README.md)
* **Load-Cell Test Rig Animation:** [3dprint/v2/animate_loadcell_ja.py](../3dprint/v2/animate_loadcell_ja.py)
* **Full Literature Survey (14 Papers):** [related_work/README.md](../related_work/README.md)
