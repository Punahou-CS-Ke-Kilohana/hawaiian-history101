# Hawaiian101 NPCs: importing into Godot 4

Six rigged NPCs (`alii`, `koa`, `makaainana_man`, `makaainana_woman`, `kahuna`, `british_sailor`). T-pose, 1 unit = 1 m, facing +Z, Mixamo-named skeleton.

## Import

1. Copy into your project:
   - `npcs/<name>/<name>.glb` (only the `.glb` files are needed)
   - `npcs/godot_support/mixamo_bonemap.tres` and `npc_post_import.gd`
2. For each `.glb`, open **Advanced Import Settings** (double-click the file):
   - Select **Skeleton3D** → **Retarget → Bone Map** → load `mixamo_bonemap.tres`.
   - In the **Import** dock, set **Import Script** to `npc_post_import.gd` (makes the materials matte).
   - Click **Reimport**.

## Animations (Mixamo)

- Download from Mixamo as **FBX, Without Skin**.
- Import each clip with the **same bone map** (step 2).
- Any clip then plays on all six NPCs: tracks target `%GeneralSkeleton`.

## Notes

- Godot renames `mixamorig:Bone` to `mixamorig_Bone`; the bone map already expects this.
- The koa's spear is a `BoneAttachment3D` on `RightHand`. Hide that node to unequip him.
- Working example: `G:\Hawaiian101\godot` (`test/npc_lineup.tscn`).
