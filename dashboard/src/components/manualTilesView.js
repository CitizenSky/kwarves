// The four manual tiles of the owner are tabs of the tier list (components/tierList.js).
import { renderTierList, selectTierTab } from './tierList.js';

export function renderManualTiles() {
  renderTierList();
}

export function toggleManualTile(id) {
  selectTierTab(id);
}
