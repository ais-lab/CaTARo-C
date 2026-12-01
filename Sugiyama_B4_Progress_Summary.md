# B4 Research Progress Summary — Nanami Sugiyama (杉山七海)

**Last Updated:** 2026-11-26  
**Topic:** Modular Joint Design and Symptom-Dependent Resistance Control for the Care-Training Robot (**CaTARo-C**)

---

## 1. Decided Research Scope

### Background & Objective
Conventional caregiving training uses static mannequins or healthy-person roleplay, which cannot reproduce realistic human joint resistance, range-of-motion (ROM) limits, or patient-specific symptoms. Building on the lab's **CaTARo** / **CaTARo-C** (*Care Training Assistant Robot-Copy*) platform, this B4 research aims to:

1. **Redesign CaTARo-C into an easy-to-assemble, reproducible modular robot** (reducing screws, avoiding complex soldering/calibration, and improving structural rigidity and maintainability).
2. **Implement a "symptom-switching" joint resistance mechanism** that can reproduce multiple patient conditions on a single unit via software/actuator control rather than physically rebuilding hardware.

| Target System | Details |
| :--- | :--- |
| **Platform** | CaTARo-C (starting with **arm / elbow & shoulder** prototypes, then expanding to legs and whole-body) |
| **Target Symptom Modes** | 1. **Healthy:** Smooth motion across normal ROM with minimal resistance<br>2. **Elderly:** Narrowed ROM + speed-limited / slower motion<br>3. **Muscle Contracture:** Severely limited ROM + strong passive resistance + hard angle lock<br>4. **Hemiplegia (Flaccid):** Zero active torque (limb drops under gravity unless supported) |
| **Actuation / Resistance Approaches Explored** | - **Midterm (Sep):** Smart actuator (`DYNAMIXEL XM430-W350`) with current-based torque control<br>- **Current Prototype (Oct–Nov):** Compact friction mechanism (`SG90` servo + rack-and-pinion pressing rubber/urethane friction sheets) + `B10K` potentiometer + `XIAO RP2040` / `PCA9685` |

![CaTARo-C Whole-Body Reference](images/0512_p2_3.png)
*Prior lab whole-body CaTARo-C platform used as the baseline for modular redesign ([Sugiyama_260512.pdf](2026/0512/Sugiyama_260512.pdf)).*

---

## 2. Progress to Date

### Phase 1: Baseline Analysis & Field Interviews (Apr – May 2026)
- **Existing Module Analysis:** Inspected Fujii's prior joint module and identified 5 structural issues: unstable initial connections, friction-material slipping, tight slide-fit assembly, inaccessible MCU placement, and weak linear-servo mounting ([sugiyama_20260526.pdf](2026/0526/Sugiyama_20260526/sugiyama_20260526.pdf)).
- **Caregiver Interviews & Pivot:** Interviewed caregiving practitioners and reviewed transfer-training robots; decided to avoid overly complex ball-joint mechanisms in favor of a **symptom-switching modular joint** based on CaTARo-C ([Sugiyama_260609.pdf](2026/0609/Sugiyama_260609.pdf)).

---

### Phase 2: InMoov Elbow Assembly & Design Lessons (Jun – Jul 2026)
- 3D-printed and assembled the open-source **InMoov** elbow joint, disassembled its large servo motor, removed the mechanical stopper for 360° rotation, and relocated the potentiometer to the joint shaft ([sugiyama_20260623.pdf](2026/0623/sugiyama_20260623.pdf), [Sugiyama_260721.pdf](2026/0721/Sugiyama_260721.pdf)).
- **Key Takeaways:** Excessive screws and manual potentiometer soldering hurt reproducibility; modular snap-fit connections and integrated sensing/actuation (or cleaner packaging) are essential.

| 3D-Printed InMoov Parts | Assembled InMoov Elbow Unit |
| :---: | :---: |
| ![3D-Printed InMoov Parts](images/0609_p2_2.png) | ![Assembled InMoov Elbow Unit](images/0721_p2_6.png) |

---

### Phase 3: Midterm Presentation — DYNAMIXEL Elbow Prototype (Sep 23, 2026)
- Built a 1-DOF elbow prototype driven by a **DYNAMIXEL XM430-W350** ([Sugiyama_260923.pptx](2026/0923%EF%BC%88%E4%B8%AD%E9%96%93%E7%99%BA%E8%A1%A8%EF%BC%89/Sugiyama_260923.pptx)).
- **Static Torque Calibration:** Measured external torque via spring scale at 6 cm from the joint axis and linearly calibrated motor current ($R^2 = 0.9671$).
- **Resistance Control Implemented:** Verified **angle-dependent** ($I_{\text{goal}} = -K_\theta(\theta - \theta_0)$), **velocity-dependent** ($I_{\text{goal}} = -K_\omega\omega$), and **combined angle + velocity** current-based resistance control (clamped to $\pm 50\text{ mA}$).

| DYNAMIXEL Elbow Prototype | Torque Calibration Setup |
| :---: | :---: |
| ![DYNAMIXEL Elbow Prototype](images/0923_image6.png) | ![Torque Calibration Setup](images/0923_image9.png) |

---

### Phase 4: Friction-Based Elbow Prototype & Static Evaluation (Oct 6, 2026)
- Built a compact, low-cost 3D-printed elbow resistance mechanism (`180 mm` upper arm + `180 mm` forearm, `85 mm` joint width, `67 mm` outer diameter) using a **B10K rotary potentiometer**, **Seeed Studio XIAO RP2040**, **PCA9685**, **Tower Pro SG90** servo, and **urethane friction sheets** ([Sugiyama_20261006.pdf](2026/1006/Sugiyama_20261006.pdf)).
- **Angle-Dependent Static Test:** Measured breakaway torque with a spring scale at $r = 0.185\text{ m}$ across three flexion angles, reproducing the decreasing resistance trend reported by Wu et al. (2018):
  - **45°** (600 µs): **0.73 N·m**
  - **60°** (900 µs): **0.54 N·m**
  - **75°** (1100 µs): **0.42 N·m**

| Static Breakaway Torque Setup | Internal Servo & Rack-and-Pinion |
| :---: | :---: |
| ![Static Breakaway Torque Setup](images/1006_p1_1.png) | ![Internal Servo & Rack-and-Pinion](images/1006_p1_2.png) |

---

### Phase 5: Dynamic Measurement Plan & Mechanical Improvements (Oct 20 – Nov 3, 2026)
- **Dynamic Measurement Design ([Sugiyama_261020.pdf](2026/1020/Sugiyama_261020.pdf)):** Designed a continuous torque measurement rig pairing a **DYNAMIXEL XM430** drive motor with an **S-type load cell + HX711** ($\tau = F r \sin\phi$) to evaluate resistance during motion rather than only static breakaway.
- **Elbow Mechanism Improvements ([sugiyama_261103.pdf](2026/1103/sugiyama_261103.pdf)):**
  - Redesigned lid support geometry to reduce misalignment.
  - Repositioned the SG90 servo and rack-and-pinion so it no longer interferes with the friction material.
  - *Remaining issues:* Lid still deforms slightly under pressing force and shifts gradually during repeated motion.
- **Shoulder Rotation Mechanism & Friction Material ([sugiyama_261103.pdf](2026/1103/sugiyama_261103.pdf)):**
  - Redesigned 1 of the 3 shoulder axes (rotation) to reduce screw count and simplify assembly.
  - Replaced the urethane sheet with a **new patterned rubber sheet** to achieve higher friction torque.

| Improved Lid Fixation | Improved Rack-and-Pinion | Shoulder Rotation Prototype | New Rubber Friction Sheet |
| :---: | :---: | :---: | :---: |
| ![Improved Lid Fixation](images/1103_p1_2.jpeg) | ![Improved Rack-and-Pinion](images/1103_p2_4.jpeg) | ![Shoulder Rotation Prototype](images/1103_p3_5.jpeg) | ![New Rubber Friction Sheet](images/1103_p3_7.jpeg) |

---

## 3. What to Do Next

1. **Resolve Remaining Elbow Hardware Issues**
   - Increase **lid rigidity** so pressing force from the rack-and-pinion is transmitted without lid deformation.
   - Strengthen **lid fixation** to prevent gradual shifting under repeated cyclic motion.
   - Evaluate easier-to-mount **potentiometers** for simpler, more reliable assembly.
2. **Benchmark & Select Friction Material**
   - Compare generated resistance torque and repeatability across the old urethane sheet, the new rubber sheet, and any additional candidate materials under repeated cycles.
3. **Complete Shoulder & Full-Arm Assembly**
   - Finalize the shoulder rotation mechanism and fabricate the remaining shoulder axes to complete the **initial single-arm prototype** (scheduled target: ~11/16), then verify full-arm operation and build the **opposite arm** (scheduled target: ~11/30).
4. **Build Dynamic Torque Rig & Velocity Control**
   - Assemble the **DYNAMIXEL + S-type load cell (HX711)** test bench to measure continuous torque during motion.
   - Compute angular velocity from the potentiometer signal and implement **combined angle- and velocity-dependent resistance control**, verifying repeatability across trials.
5. **Symptom Parameterization & Whole-Body Expansion**
   - Tune control parameters for the 4 target **symptom modes** (Healthy, Elderly, Muscle Contracture, Hemiplegia).
   - Extend the validated modular joint design to the **legs and whole-body CaTARo-C** platform.
