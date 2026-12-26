/* Diablo III touch bridge support: attach diagnostics. D3's UI-message dispatch
   is not the D2R address upstream inherited; scene detection lands in Phase 3. */
#include "dm.h"
#include "../ios/Sources/dm_touch_game_state.h"

void dm_binding_obs_attach_report(void) {
    if (!gate_obs_present(OBS_BINDING_GETTER)) {
        LOG("【红】触控技能绑定：main 产物缺少 OBS_BINDING_GETTER(6)，Phase 1 快照不可用");
        return;
    }
    dm_touch_game_set_scene(1, 1, 1);
    LOG("[binding] observation gate ready: binding=6; Phase 3 will replace fixed scene detection");
}

/* Phase 1 keeps live_check off until the D3 action layer is ported; this weak
   definition lets the upstream bridge link without dragging D2R dm_actions in. */
__attribute__((weak)) int dm_swapskill_equipped(int32_t item_id) {
    (void)item_id;
    return 0;
}
