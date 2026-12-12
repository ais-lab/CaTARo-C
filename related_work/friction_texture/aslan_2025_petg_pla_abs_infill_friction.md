# Effects of FDM Infill Density and Print Patterns on Friction Performance of PLA, ABS, and PETG

- **Authors:** E. Aslan, G. Akıncıoğlu, Ş. Şirin
- **Year:** 2023–2025
- **Journals:** *Rapid Prototyping Journal* (2023, PLA); *Proc. IMechE Part J: J. Eng. Tribology* (2023, ABS); *Journal of Applied Polymer Science* (2025, PETG)
- **Category:** FDM Material & Pattern Tribology (PLA, ABS, PETG)

## Study Overview
Series of pin-on-disc tribological studies systematically characterizing how **FDM internal infill patterns and densities** affect surface compliance, real contact area, wear groove depth, and friction coefficient stability across the three most common desktop FDM filaments: **PLA**, **ABS**, and **PETG**.

## Geometry & Parameters
- **Materials:** PLA, ABS, and PETG printed via desktop FFF/FDM.
- **Parameters:** Varying infill density (low to 100%) and internal geometric raster/infill patterns supporting the sliding top skin.

## Tribological Effect
- **Subsurface Compliance & Contact Area:** Low infill density allows the top skin to deflect elastically under normal load, expanding the real contact area unevenly and destabilizing COF. High/solid infill under the friction zone maintains flat, predictable contact pressure.
- **Polymer Sliding Behavior:** PLA offers crisp print flatness but softens under frictional heat; PETG offers higher toughness and interlayer strength (good for thin patterned discs) but requires dissimilar mating or surface control to avoid adhesive stick-slip; ABS resists thermal softening best when printed flat.

## Relevance to `Joint Module v2` (FDM Rotary Clutch)
- Recommends printing the thin `F` (`3.0 mm`) and `S` (`2.0 mm`) clutch discs at **100% infill** (or full solid top/bottom shells) so the `18.5 N` clamp load does not cause subsurface pillowing, and supports pairing **dissimilar polymers** (e.g., PETG `F` discs vs. ABS/PLA `S` discs).
