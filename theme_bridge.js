// Layout only. Streamlit owns appearance and the native menu.
export default function ({data}) {
  const root = document.documentElement;
  let header, brand, frame = 0, disposed = false;
  let observed = new Set();
  const setVar = (name, value) => {
    if (root.style.getPropertyValue(name) !== value) root.style.setProperty(name, value);
  };
  function scheduleLayout() {
    if (!disposed && !frame) frame = requestAnimationFrame(measureToolbar);
  }
  const resizeObserver = new ResizeObserver(scheduleLayout);
  function observeLayout(elements) {
    const next = new Set(elements.filter(Boolean));
    for (const el of observed) if (!next.has(el)) resizeObserver.unobserve(el);
    for (const el of next) if (!observed.has(el)) resizeObserver.observe(el);
    observed = next;
  }
  function measureToolbar() {
    frame = 0;
    if (disposed || !header?.isConnected || !brand?.isConnected) return;
    const headerRect = header.getBoundingClientRect();
    const toolbar = header.querySelector('[data-testid="stToolbar"]');
    // Measure the actual controls, not a potentially full-width toolbar wrapper.
    // Includes Cloud controls inserted after initial rendering.
    const controls = [...header.querySelectorAll('button, a, [role="button"], [data-testid="stToolbarActions"]')]
      .filter(el => !brand.contains(el));
    const rects = controls.map(el => el.getBoundingClientRect()).filter(rect =>
      rect.width > 0 && rect.height > 0 && rect.width < headerRect.width * 0.8 &&
      rect.right > headerRect.left && rect.left < headerRect.right);
    const toolbarRect = toolbar?.getBoundingClientRect();
    if (toolbarRect?.width > 0 && toolbarRect.width < headerRect.width * 0.8) rects.push(toolbarRect);
    // Include the contiguous right-hand group even on narrow screens, while
    // excluding unrelated left-side controls such as a sidebar toggle.
    const rightRects = [];
    let left = headerRect.right;
    for (const rect of rects.sort((a, b) => b.right - a.right)) {
      if (rect.right >= left - 32) {
        rightRects.push(rect);
        left = Math.min(left, rect.left);
      }
    }
    const reserve = rightRects.length
      ? Math.max(76, Math.ceil(headerRect.right - Math.min(...rightRects.map(r => r.left))) + 16)
      : 200;
    setVar('--dashboard-toolbar-reserve', `${reserve}px`);
    const stacked = headerRect.width - reserve - 24 < 150;
    if (header.dataset.dashboardStacked !== String(stacked)) header.dataset.dashboardStacked = String(stacked);
    const nativeRow = Math.max(48, ...rightRects.map(r => Math.ceil(r.height) + 12));
    setVar('--dashboard-native-row', `${nativeRow}px`);
    const height = Math.max(72, Math.ceil(brand.getBoundingClientRect().height) + 16 + (stacked ? nativeRow : 0));
    setVar('--dashboard-toolbar-height', `${height}px`);
    if (root.dataset.dashboardToolbar !== 'mounted') root.dataset.dashboardToolbar = 'mounted';
    const main = document.querySelector('[data-testid="stMain"]');
    const mainTop = main ? main.getBoundingClientRect().top : 0;
    const contentTop = `${Math.ceil(Math.max(0, header.getBoundingClientRect().bottom - mainTop) + 8)}px`;
    setVar('--dashboard-content-top', contentTop);
    observeLayout([brand, header, toolbar, ...controls]);
  }
  // Watch only header structure for late Cloud controls or header replacement.
  const headerObserver = new MutationObserver(() => {
    if (!header?.isConnected || brand?.parentElement !== header) mountToolbar();
    else scheduleLayout();
  });
  function mountToolbar() {
    if (disposed) return;
    const next = document.querySelector('[data-testid="stHeader"]');
    if (!next || !data?.toolbar_brand) return;
    if (next === header && brand?.parentElement === header) return;
    resizeObserver.disconnect(); observed.clear(); headerObserver.disconnect();
    brand?.remove();
    if (header) delete header.dataset.dashboardStacked;
    header = next;
    header.querySelector('#dashboard-toolbar-brand')?.remove();
    const template = document.createElement('template');
    template.innerHTML = data.toolbar_brand.trim();
    brand = template.content.firstElementChild;
    if (!brand) return;
    header.appendChild(brand);
    if (header.parentElement) headerObserver.observe(header.parentElement, {childList:true});
    headerObserver.observe(header, {childList:true, subtree:true});
    measureToolbar();
  }
  function onResize() { mountToolbar(); scheduleLayout(); }
  window.addEventListener('resize', onResize);
  mountToolbar();
  return () => {
    disposed = true;
    window.removeEventListener('resize', onResize);
    headerObserver.disconnect(); resizeObserver.disconnect();
    if (frame) cancelAnimationFrame(frame);
    brand?.remove();
    if (header) delete header.dataset.dashboardStacked;
    delete root.dataset.dashboardToolbar;
    for (const name of ['--dashboard-toolbar-reserve','--dashboard-native-row','--dashboard-toolbar-height','--dashboard-content-top']) root.style.removeProperty(name);
  };
}
