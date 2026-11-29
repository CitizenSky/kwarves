// Keep table filters and the map legend synchronized without tying status
// violet (needs-data) to the legacy HZ filter value "violet".
export function setupColorFilterControls({ root = document, state, onChange }) {
  const buttons = [...root.querySelectorAll('[data-color-filter], [data-map-legend-filter]')];
  const valueOf = (button) => button.dataset.colorFilter ?? button.dataset.mapLegendFilter;
  const sync = () => buttons.forEach((button) => {
    const active = valueOf(button) === state.colorFilter;
    button.classList.toggle('active', active);
    button.setAttribute('aria-pressed', String(active));
  });
  const setFilter = (value, { toggle = false } = {}) => {
    state.colorFilter = toggle && state.colorFilter === value ? 'all' : value;
    state.tablePage = 0;
    sync();
    onChange();
  };
  buttons.forEach((button) => button.addEventListener('click', () => {
    setFilter(valueOf(button), { toggle: button.dataset.mapLegendFilter !== undefined });
  }));
  sync();
  return { setFilter };
}
