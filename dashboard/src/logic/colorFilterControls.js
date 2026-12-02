// Keep table filters and the map legend synchronized without tying status
// violet (needs-data) to the legacy HZ filter value "violet".
export function setupColorFilterControls({ root = document, state, onChange }) {
  const buttons = [...root.querySelectorAll('[data-color-filter], [data-map-legend-filter]')];
  const valueOf = (button) => button.dataset.colorFilter ?? button.dataset.mapLegendFilter;
  const menus = [...root.querySelectorAll('details.filter-more')].filter((menu) => typeof menu?.querySelector === 'function');
  const sync = () => {
    buttons.forEach((button) => {
      const active = valueOf(button) === state.colorFilter;
      button.classList.toggle('active', active);
      button.setAttribute('aria-pressed', String(active));
    });
    // a secondary filter is active: highlight the menu and name the filter next to it
    menus.forEach((menu) => {
      const active = menu.querySelector('[data-color-filter].active');
      menu.classList.toggle('has-active', Boolean(active));
      const label = menu.querySelector('.filter-more-active');
      if (label) label.textContent = active ? `: ${active.textContent.trim()}` : '';
    });
  };
  const setFilter = (value, { toggle = false } = {}) => {
    state.colorFilter = toggle && state.colorFilter === value ? 'all' : value;
    state.tablePage = 0;
    sync();
    onChange();
  };
  buttons.forEach((button) => button.addEventListener('click', () => {
    setFilter(valueOf(button), { toggle: button.dataset.mapLegendFilter !== undefined });
    const menu = typeof button.closest === 'function' ? button.closest('details.filter-more') : null;
    if (menu) menu.open = false;
  }));
  sync();
  return { setFilter };
}
