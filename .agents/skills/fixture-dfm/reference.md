# Fixture DFM reference

## 1. Natural-frequency hand estimate

Single-DOF: `f1 = (1/2π) · √(k / m_eff)`.

| Mode | Stiffness k | Use for |
|---|---|---|
| Lateral (webs as cantilevers) | per web, bending `3·E·I / L³` (`I = b·h³/12`; h = web dimension **along** the motion, b = across it) in series with shear `κ·G·A / L` (κ = 5/6, G ≈ E/2.6); then × n. Shear dominates when L/h < ~3 | Shaking parallel to the base (X/Y) |
| Axial (webs in compression) | `n · E·A / L`, with `A = b·h` (web cross-section) | Shaking normal to the base (Z) |
| Gusseted web | The gusset adds stiffness. Treat the web plus gusset as one wider section (the result is optimistic) | |

`m_eff = m_DUT + m_top_plate + 0.24 · m_webs`. L = standoff height (base top face → DUT plate underside).

Run `python .claude/skills/fixture-dfm/scripts/fn_estimate.py --help`. It prints both modes, a 0.7 practical
knock-down (welds, bolted interface and base flexibility make the real fixture softer than the ideal
estimate), and a pass/fail check against the target.

Materials: steel E = 200 GPa, ρ = 7850 kg/m³. Al 6061 E = 69 GPa, ρ = 2700 kg/m³. E/ρ is nearly the same for both,
so at equal geometry aluminium gives about the same f1 with about ⅓ of the mass, which leaves more shaker force budget.

**Sensitivity:** f1 ∝ L^-1.5 in bending. Halving the standoff raises f1 by about 2.8×, so lower the height first.

Shaker force budget: `F_req = (m_DUT + m_fixture + m_armature) · a_peak` (a in m/s², 1 g = 9.81). It must be ≤ the rated
force, with margin.

## 2. Frequency study (SolidWorks Simulation)

The add-in is installed at `D:\Apps\SOLIDWORKS\Simulation\cosworks.dll`. Its API (`SldWorks.Simulation` →
`CosmosWorks`) is **not** in the `sw_api_help` index, and frequency studies need a Simulation licence tier that
includes them. Approach:

1. Check the add-in loads: `sw_run_python`, `result = sw.GetAddInObject("SldWorks.Simulation") is not None`.
   If it's None, try `sw.LoadAddIn(r"D:\Apps\SOLIDWORKS\Simulation\cosworks.dll")`.
2. Explore the object with `dir()` before calling anything. Study type Frequency, fixture on the base-plate
   bottom face (or the shaker bolt-hole faces), the DUT as its own body or a remote mass at its CG, a solid
   mesh, run, and read the first 3–5 mode frequencies.
3. If any step fails, stop and tell the user. Give the GUI steps (Simulation › New Study › Frequency) and
   report the hand estimate only.

## 3. Standard stock and process limits

- Plate thickness (mm): 5, 6, 8, 10, 12, 16, 20, 25. Keep to ≤ 3 distinct thicknesses per fixture.
- Laser or waterjet hole Ø ≥ plate thickness. Smaller holes are drilled after cutting.
- Land around holes and lightening pockets: ≥ 2·t from edges, other holes and weld lines.
- Pocket corner radius ≥ 0.5·t (and ≥ 5 mm) to avoid stress risers.
- 5 mm fillet weld: thinnest joined plate ≥ 6 mm. Leave ≥ 10 mm of access for the welding torch at each joint.
- Slot-and-tab joints: tab = plate thickness, slot = t + 0.2–0.5 mm (ask the vendor).
- Machine only the DUT mounting face and the shaker face after welding. Allow 1–2 mm of skim stock on them.

## 4. Tool-access envelopes (typical, so confirm against the lab's tools)

| Bolt | SHCS head Ø / hex key | Hex head AF | Typical socket OD (3/8" drive) | Clear radius around the axis |
|---|---|---|---|---|
| M5 | 8.5 / 4 | 8 | ~12 | ≥ 8 |
| M6 | 10 / 5 | 10 | ~15 | ≥ 10 |
| M8 | 13 / 6 | 13 | ~18 | ≥ 12 |
| M10 | 16 / 8 | 16 | ~22 | ≥ 14 |
| M12 | 18 / 10 | 18 | ~25 | ≥ 16 |

There must also be straight access along the bolt axis for socket plus extension (≥ 80 mm), or a 90° swing
for an L-key.

Check: model one cylinder per DUT bolt (radius from the table, length along the access path) as a separate
part, insert it into the fixture assembly, and run `sw_check_interference`. Any interference with fixture
bodies is a fail. Remove the envelope part afterwards.

## 5. Weldment API snippets (`sw_run_python`, not yet live-tested in this project)

Confirm each signature with `sw_api_help` before use.

```python
# Bodies, weldment status, cut list
part = typed(doc, "IPartDoc")
bodies = typed_list(part.GetBodies2(C.swSolidBody, True), "IBody2")
result = {"is_weldment": part.IsWeldment(), "bodies": [b.Name for b in bodies]}
```

```python
# Make it a weldment, so the cut list tracks each plate body
fm = typed(doc.FeatureManager, "IFeatureManager")
f = fm.InsertWeldmentFeature()
result = f is not None and typed(f, "IFeature").Name
```

```python
# 5 mm weld bead between plate A and plate B (Insert > Weldments > Weld Bead)
# from/to sets = faces (or edges) of each plate at the joint; pick them via face points.
fm = typed(doc.FeatureManager, "IFeatureManager")
res = fm.InsertCosmeticWeldBead2(C.swCosmeticWeldBeadMode_WeldGeometry,
                                 [face_a], [face_b], mm(5))
result = res is not None
```

If the face arrays are rejected, wrap them as
`win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [face_a, face_b])`.

To get the face objects: walk `body.GetFaces()` (each one typed as `IFace2`) and match by a point. You can
also use `select(doc, "", "FACE", x=mm(..), y=mm(..), z=mm(..))` and read the face back from the
selection manager.

Update the cut list after adding bodies: rebuild with `doc.ForceRebuild3(False)`. The cut-list folder is the
`CutListFolder` / `SolidBodyFolder` feature types in the tree.
