"""Streamlit arayüzü için görünümü değiştirmeyen, istemci taraflı animasyon katmanı.

Sayfa/sekme geçişleri, kart mikro-etkileşimleri, metrik sayacı, Plotly çizgi
animasyonları ve yükleme durumları bu modülde tutulur. Mevcut sayfa/sol panel
bileşenlerine veya Zeta bileşenlerine müdahale etmez.
"""
from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components

ANIMATION_CSS = r"""
<style id="sn-animation-layer-css">
:root {
  --sn-motion-duration: 650ms;
  --sn-motion-ease: cubic-bezier(0.22, 1, 0.36, 1);
}
html, body { overflow-x: hidden; }

/* Sayfa ve sekme geçişleri: 650 ms, ortak CapCut/Apple eğrisi. */
@keyframes sn-page-enter {
  0%   { opacity: 0; transform: translate3d(var(--sn-enter-x, 0px), 12px, 0) scale(.98); filter: blur(6px); }
  23%  { filter: blur(0); }
  100% { opacity: 1; transform: translate3d(0, 0, 0) scale(1); filter: blur(0); }
}
@keyframes sn-page-exit {
  0%   { opacity: 1; transform: translate3d(0, 0, 0) scale(1); filter: blur(0); }
  100% { opacity: 0; transform: translate3d(0, 10px, 0) scale(.97); filter: blur(2px); }
}
@keyframes sn-content-reveal {
  0%   { opacity: 0; transform: translate3d(0, 10px, 0) scale(.985); filter: blur(5px); }
  23%  { filter: blur(0); }
  100% { opacity: 1; transform: translate3d(0, 0, 0) scale(1); filter: blur(0); }
}
@keyframes sn-skeleton-breathe {
  0%   { opacity: .48; filter: brightness(.94); }
  100% { opacity: 1; filter: brightness(1.08); }
}
@keyframes sn-tab-underline-in {
  0%   { opacity: .45; transform: scaleX(.72); }
  100% { opacity: 1; transform: scaleX(1); }
}
.sn-page-enter {
  animation: sn-page-enter 650ms cubic-bezier(0.22, 1, 0.36, 1) both !important;
  transform-origin: 50% 35%;
}
.sn-stagger-in {
  animation: sn-content-reveal 650ms cubic-bezier(0.22, 1, 0.36, 1) both !important;
}
.sn-content-reveal {
  animation: sn-content-reveal 650ms cubic-bezier(0.22, 1, 0.36, 1) both !important;
}
.sn-page-exit-snapshot {
  position: fixed !important;
  z-index: 9990 !important;
  overflow: hidden !important;
  pointer-events: none !important;
  opacity: 0;
  margin: 0 !important;
  transform-origin: 50% 35%;
  contain: paint;
}
.sn-page-exit-snapshot.sn-exit-active {
  opacity: 1;
  animation: sn-page-exit 650ms cubic-bezier(0.22, 1, 0.36, 1) both !important;
}

/* Kart mikro-etkileşimleri: kart ölçüsü/yerleşimi değişmez. */
[data-sn-motion-card="1"] {
  position: relative;
  transform-style: preserve-3d;
  transition:
    transform 650ms cubic-bezier(0.22, 1, 0.36, 1),
    box-shadow 650ms cubic-bezier(0.22, 1, 0.36, 1),
    border-color 650ms cubic-bezier(0.22, 1, 0.36, 1);
}
[data-sn-motion-card="1"]::after {
  content: "";
  position: absolute;
  inset: 0;
  z-index: 2;
  border-radius: inherit;
  pointer-events: none;
  opacity: .32;
  background:
    radial-gradient(250px circle at var(--mouse-x, 50%) var(--mouse-y, 0%), rgba(255,255,255,.15), transparent 72%),
    linear-gradient(90deg, transparent 5%, rgba(255,255,255,.34) 50%, transparent 95%);
  background-repeat: no-repeat;
  background-size: auto, 100% 1px;
  background-position: center, 50% var(--sn-sheen-y, 0px);
  transition: opacity 650ms cubic-bezier(0.22, 1, 0.36, 1);
}
[data-sn-motion-card="1"][data-sn-hovered="1"] {
  transform: perspective(1100px)
    rotateX(var(--sn-tilt-y, 0deg))
    rotateY(var(--sn-tilt-x, 0deg)) translateZ(0);
  box-shadow: 0 16px 38px rgba(0,0,0,.34), inset 0 1px 0 rgba(255,255,255,.12);
}
[data-sn-motion-card="1"][data-sn-hovered="1"]::after { opacity: .92; }
[data-sn-motion-card="1"][data-sn-active-anchor="1"] {
  box-shadow: 0 0 0 1px rgba(238,243,249,.32), 0 0 20px rgba(225,232,241,.12), inset 0 1px 0 rgba(255,255,255,.17);
}

/* İnce ve sabit yükseklikte üst kenar yansıması; yeni kalın çerçeve eklemez. */
.sn-card[data-sn-motion-card="1"]::after,
div[data-testid="stMetric"][data-sn-motion-card="1"]::after,
div[data-testid="stExpander"][data-sn-motion-card="1"]::after,
div[data-testid="stPopover"][data-sn-motion-card="1"]::after,
div[data-testid="stVerticalBlockBorderWrapper"][data-sn-motion-card="1"]::after {
  border-top: 1px solid rgba(255,255,255,.16);
}

/* Tıklama: kısa içeri göçüş ve aynı eğriyle geri dönüş. */
[data-sn-pressable="1"] {
  transition: transform 650ms cubic-bezier(0.22, 1, 0.36, 1), filter 650ms cubic-bezier(0.22, 1, 0.36, 1) !important;
  transform-origin: center;
}
[data-sn-pressable="1"][data-sn-pressed="1"] {
  transform: scale(.985) !important;
  filter: brightness(.96);
}
[data-testid="stSidebar"] button[data-testid*="BaseButton-primary"],
button[role="tab"][aria-selected="true"] {
  transition: box-shadow 650ms cubic-bezier(0.22, 1, 0.36, 1), filter 650ms cubic-bezier(0.22, 1, 0.36, 1) !important;
  box-shadow: 0 0 0 1px rgba(245,248,252,.24), 0 0 18px rgba(235,241,249,.12);
}
button[role="tab"][aria-selected="true"]::after {
  content: "";
  display: block;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,.7), transparent);
  transform-origin: center;
  animation: sn-tab-underline-in 650ms cubic-bezier(0.22, 1, 0.36, 1) both;
}

/* Grafik çizgileri ve sayı değerleri JS tarafından 650 ms içinde güncellenir. */
[data-testid="stPlotlyChart"] svg path[data-sn-draw="1"],
.sn-sparkline path[data-sn-draw="1"] {
  transition: stroke-dashoffset 650ms cubic-bezier(0.22, 1, 0.36, 1) !important;
}

/* Yükleme devam ederken nefes alan durum; içerik gelince çapraz geçiş. */
[data-sn-loading="1"] {
  animation: sn-skeleton-breathe 650ms cubic-bezier(0.22, 1, 0.36, 1) infinite alternate;
}
[data-testid="stSpinner"] > div,
[data-testid="stStatusWidget"][aria-busy="true"] {
  transition: opacity 650ms cubic-bezier(0.22, 1, 0.36, 1), filter 650ms cubic-bezier(0.22, 1, 0.36, 1);
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    scroll-behavior: auto !important;
    animation-duration: .01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: .01ms !important;
  }
  [data-sn-motion-card="1"] { transform: none !important; }
  .sn-page-exit-snapshot { display: none !important; }
}
</style>
"""

BRIDGE_HTML = r"""<!doctype html>
<html lang="tr">
<head><meta charset="utf-8"></head>
<body>
<script>
(() => {
  let host;
  try {
    host = window.parent;
    const doc = host.document;
    if (!doc || !doc.body) return;
    if (host.__SN_ANIMATION_LAYER_V1__) return;

    const w = host;
    const d = doc;
    const DURATION = 650;
    const EASE = 'cubic-bezier(0.22, 1, 0.36, 1)';
    const CARD_SELECTOR = '.sn-card, [data-testid="stMetric"], [data-testid="stExpander"], [data-testid="stPopover"], [data-testid="stVerticalBlockBorderWrapper"]';
    const BUTTON_SELECTOR = 'button, [role="tab"], [data-testid="stDownloadButton"] a, [data-testid="stLinkButton"] a';
    const motionQuery = w.matchMedia ? w.matchMedia('(prefers-reduced-motion: reduce)') : null;
    let reducedMotion = !!(motionQuery && motionQuery.matches);

    let mutationObserver = null;
    let intersectionObserver = null;
    let pendingSnapshot = null;
    let previousPage = null;
    let previousPageIndex = -1;
    let loadingWasVisible = false;
    let scanFrame = 0;
    let scrollFrame = 0;
    let pointerFrame = 0;
    let lastScrollPosition = 0;
    let hoveredCard = null;
    let pointerSample = null;
    const observedCards = new Set();
    const visibleCards = new Set();
    const counterHistory = new Map();
    const counterTokens = new WeakMap();
    const listeners = [];
    const timers = new Set();

    function listen(target, type, handler, options) {
      target.addEventListener(type, handler, options);
      listeners.push(() => target.removeEventListener(type, handler, options));
    }
    function scheduleTimeout(callback, delay) {
      const id = w.setTimeout(() => { timers.delete(id); callback(); }, delay);
      timers.add(id);
      return id;
    }
    function cancelTimeout(id) {
      if (id == null) return;
      w.clearTimeout(id);
      timers.delete(id);
    }
    function mainRoot() {
      return d.querySelector('[data-testid="stMainBlockContainer"]') ||
        d.querySelector('[data-testid="stMain"]') || d.querySelector('section.main');
    }
    function sidebar() { return d.querySelector('[data-testid="stSidebar"]'); }
    function pageButtons() {
      const side = sidebar();
      if (!side) return [];
      return Array.from(side.querySelectorAll('button')).filter((button) => {
        const testId = button.getAttribute('data-testid') || '';
        const label = (button.innerText || button.textContent || '').trim();
        return testId.includes('BaseButton') && label && label !== 'Oturumu kapat';
      });
    }
    function activePageInfo() {
      const buttons = pageButtons();
      const selected = buttons.find((button) => {
        const testId = button.getAttribute('data-testid') || '';
        return testId.includes('primary') || button.getAttribute('aria-pressed') === 'true';
      });
      return selected ? {
        name: (selected.innerText || selected.textContent || '').trim(),
        index: buttons.indexOf(selected)
      } : {name: null, index: -1};
    }
    function removeSnapshot() {
      if (!pendingSnapshot) return;
      if (pendingSnapshot.timer) cancelTimeout(pendingSnapshot.timer);
      if (pendingSnapshot.node && pendingSnapshot.node.isConnected) pendingSnapshot.node.remove();
      pendingSnapshot = null;
    }
    function captureSnapshot(source) {
      const root = source || mainRoot();
      if (!root || !root.isConnected) return;
      removeSnapshot();
      const rect = root.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const clone = root.cloneNode(true);
      clone.removeAttribute('id');
      clone.classList.remove('sn-page-enter');
      clone.querySelectorAll('iframe, script, audio, video').forEach((node) => node.remove());
      clone.setAttribute('aria-hidden', 'true');
      clone.style.width = rect.width + 'px';
      clone.style.height = rect.height + 'px';
      clone.style.maxHeight = rect.height + 'px';
      clone.style.overflow = 'hidden';
      clone.style.margin = '0';
      clone.style.pointerEvents = 'none';
      const overlay = d.createElement('div');
      overlay.className = 'sn-page-exit-snapshot';
      overlay.style.left = rect.left + 'px';
      overlay.style.top = rect.top + 'px';
      overlay.style.width = rect.width + 'px';
      overlay.style.height = rect.height + 'px';
      overlay.appendChild(clone);
      d.body.appendChild(overlay);
      pendingSnapshot = {node: overlay, timer: null};
      pendingSnapshot.timer = scheduleTimeout(() => {
        if (pendingSnapshot && pendingSnapshot.node === overlay) removeSnapshot();
      }, 1800);
    }
    function playSnapshotExit() {
      if (!pendingSnapshot || !pendingSnapshot.node || !pendingSnapshot.node.isConnected) return;
      const node = pendingSnapshot.node;
      if (pendingSnapshot.timer) cancelTimeout(pendingSnapshot.timer);
      node.classList.add('sn-exit-active');
      node.addEventListener('animationend', () => {
        if (pendingSnapshot && pendingSnapshot.node === node) cancelTimeout(pendingSnapshot.timer);
        if (node.isConnected) node.remove();
        if (pendingSnapshot && pendingSnapshot.node === node) pendingSnapshot = null;
      }, {once: true});
      pendingSnapshot.timer = scheduleTimeout(() => {
        if (node.isConnected) node.remove();
        if (pendingSnapshot && pendingSnapshot.node === node) pendingSnapshot = null;
      }, DURATION + 100);
    }
    function animateEntry(node, direction) {
      if (!node || !node.isConnected || reducedMotion) return;
      node.style.setProperty('--sn-enter-x', (direction || 0) + 'px');
      node.classList.remove('sn-page-enter');
      void node.offsetWidth;
      node.classList.add('sn-page-enter');
      node.addEventListener('animationend', () => {
        node.classList.remove('sn-page-enter');
        node.style.removeProperty('--sn-enter-x');
      }, {once: true});
    }
    function animateStaggeredContent(root) {
      if (!root || reducedMotion) return;
      const blocks = Array.from(root.querySelectorAll(
        '.sn-card, [data-testid="stMetric"], [data-testid="stPlotlyChart"], [data-testid="stDataFrame"], [data-testid="stExpander"], [data-testid="stVerticalBlockBorderWrapper"]'
      ));
      blocks.slice(0, 14).forEach((node, index) => {
        node.classList.remove('sn-stagger-in');
        node.style.animationDelay = Math.min(index * 38, 300) + 'ms';
        void node.offsetWidth;
        node.classList.add('sn-stagger-in');
        node.addEventListener('animationend', () => {
          node.classList.remove('sn-stagger-in');
          node.style.removeProperty('animation-delay');
        }, {once: true});
      });
    }
    function pageChanged(info) {
      const direction = (previousPageIndex >= 0 && info.index >= 0 && info.index !== previousPageIndex)
        ? (info.index > previousPageIndex ? 14 : -14) : 0;
      playSnapshotExit();
      const root = mainRoot();
      animateEntry(root, direction);
      animateStaggeredContent(root);
      previousPage = info.name;
      previousPageIndex = info.index;
    }
    function tabPanels() {
      return Array.from(d.querySelectorAll('[role="tabpanel"], [data-baseweb="tab-panel"]'));
    }
    function activeTabPanel() {
      const panels = tabPanels();
      return panels.find((panel) => panel.getClientRects().length > 0 && w.getComputedStyle(panel).visibility !== 'hidden') || panels[0] || mainRoot();
    }
    function handleTabClick(tab) {
      const panel = activeTabPanel();
      const group = tab.closest('[data-testid="stTabs"]') || tab.parentElement?.parentElement || d;
      const tabs = Array.from(group.querySelectorAll('[role="tab"]'));
      const oldIndex = tabs.findIndex((item) => item.getAttribute('aria-selected') === 'true');
      const nextIndex = tabs.indexOf(tab);
      const direction = oldIndex >= 0 && nextIndex >= 0 && oldIndex !== nextIndex
        ? (nextIndex > oldIndex ? 14 : -14) : 0;
      captureSnapshot(panel);
      playSnapshotExit();
      scheduleTimeout(() => {
        const nextPanel = activeTabPanel();
        animateEntry(nextPanel, direction);
        animateStaggeredContent(nextPanel);
      }, 40);
    }

    function markCards() {
      const cards = d.querySelectorAll(CARD_SELECTOR);
      cards.forEach((card) => {
        if (card.dataset.snMotionCard !== '1') {
          card.dataset.snMotionCard = '1';
          if (intersectionObserver) intersectionObserver.observe(card);
        }
      });
      for (const card of observedCards) {
        if (!card.isConnected) {
          observedCards.delete(card);
          visibleCards.delete(card);
        }
      }
    }
    function updateActiveAnchors() {
      d.querySelectorAll('[data-sn-active-anchor="1"]').forEach((node) => node.removeAttribute('data-sn-active-anchor'));
      const side = sidebar();
      if (side) {
        const active = side.querySelector('button[data-testid*="BaseButton-primary"]');
        if (active) active.dataset.snActiveAnchor = '1';
      }
      d.querySelectorAll('[role="tab"][aria-selected="true"]').forEach((node) => {
        node.dataset.snActiveAnchor = '1';
      });
      d.querySelectorAll('[data-testid="stExpander"]').forEach((node) => {
        const open = node.querySelector('details[open], [aria-expanded="true"]');
        if (open) node.dataset.snActiveAnchor = '1';
      });
    }

    function parseNumericText(raw) {
      const match = raw.match(/[-+]?\d+(?:[.,]\d+)?/);
      if (!match) return null;
      let token = match[0];
      if (token.includes(',') && token.includes('.')) {
        const decimal = token.lastIndexOf(',') > token.lastIndexOf('.') ? ',' : '.';
        token = token.replace(decimal === ',' ? /\./g : /,/g, '').replace(decimal, '.');
      } else {
        token = token.replace(',', '.');
      }
      const value = Number(token);
      if (!Number.isFinite(value)) return null;
      return {value, start: match.index, end: match.index + match[0].length, decimals: (match[0].split(/[.,]/)[1] || '').length, separator: match[0].includes(',') && !match[0].includes('.') ? ',' : '.'};
    }
    function bezierProgress(progress) {
      const x1 = .22, y1 = 1, x2 = .36, y2 = 1;
      let low = 0, high = 1, t = progress;
      for (let i = 0; i < 14; i += 1) {
        t = (low + high) / 2;
        const inv = 1 - t;
        const x = 3 * inv * inv * t * x1 + 3 * inv * t * t * x2 + t * t * t;
        if (x < progress) low = t; else high = t;
      }
      const inv = 1 - t;
      return 3 * inv * inv * t * y1 + 3 * inv * t * t * y2 + t * t * t;
    }
    function counterKey(element) {
      const metric = element.closest('[data-testid="stMetric"]');
      const label = metric && metric.querySelector('[data-testid="stMetricLabel"]');
      return label ? 'metric:' + label.textContent.trim() : 'number:' + (element.className || element.tagName);
    }
    function animateCounter(element) {
      const raw = (element.textContent || '').trim();
      if (!raw || raw === element.dataset.snCounterTarget) return;
      const parsed = parseNumericText(raw);
      if (!parsed) return;
      const key = counterKey(element);
      const prior = counterHistory.get(key);
      const target = parsed.value;
      if (prior && prior.target === target) {
        element.dataset.snCounterTarget = raw;
        return;
      }
      const start = prior ? prior.target : 0;
      const decimals = parsed.decimals;
      const separator = parsed.separator;
      const prefix = raw.slice(0, parsed.start);
      const suffix = raw.slice(parsed.end);
      const token = (counterTokens.get(element) || 0) + 1;
      counterTokens.set(element, token);
      element.dataset.snCounterTarget = raw;
      element.dataset.snCounterRunning = '1';
      const startTime = w.performance.now();
      function frame(now) {
        if (counterTokens.get(element) !== token || !element.isConnected) return;
        const t = Math.min(1, (now - startTime) / DURATION);
        const eased = bezierProgress(t);
        const value = start + (target - start) * eased;
        let formatted = decimals ? value.toFixed(decimals) : String(Math.round(value));
        if (separator === ',') formatted = formatted.replace('.', ',');
        element.textContent = prefix + formatted + suffix;
        if (t < 1) {
          w.requestAnimationFrame(frame);
        } else {
          element.textContent = raw;
          element.dataset.snCounterRunning = '0';
          counterHistory.set(key, {target, text: raw});
        }
      }
      if (reducedMotion) {
        element.dataset.snCounterRunning = '0';
        counterHistory.set(key, {target, text: raw});
        return;
      }
      w.requestAnimationFrame(frame);
    }
    function animateCounters(root) {
      const scope = root || d;
      scope.querySelectorAll('[data-testid="stMetricValue"]').forEach((element) => {
        if (element.dataset.snCounterRunning !== '1') animateCounter(element);
      });
    }
    function animateChartPaths(root) {
      if (reducedMotion) return;
      const scope = root || d;
      scope.querySelectorAll('[data-testid="stPlotlyChart"] svg path.js-line, .sn-sparkline path').forEach((path) => {
        const pathData = path.getAttribute('d') || '';
        if (!pathData || path.dataset.snPathData === pathData) return;
        let length;
        try { length = path.getTotalLength(); } catch (_) { return; }
        if (!Number.isFinite(length) || length <= 0) return;
        path.dataset.snPathData = pathData;
        path.dataset.snDraw = '1';
        path.style.strokeDasharray = length;
        path.style.strokeDashoffset = length;
        path.style.transition = 'stroke-dashoffset 650ms ' + EASE;
        void path.getBoundingClientRect();
        w.requestAnimationFrame(() => { path.style.strokeDashoffset = '0'; });
      });
    }
    function updateLoadingState() {
      const loading = d.querySelector('[data-testid="stSpinner"], [data-testid="stStatusWidget"][aria-busy="true"]');
      if (loading) loading.dataset.snLoading = '1';
      if (loadingWasVisible && !loading) {
        const root = mainRoot();
        if (root) root.querySelectorAll('[data-testid="stPlotlyChart"], [data-testid="stDataFrame"], [data-testid="stMetric"], .sn-card').forEach((node) => {
          node.classList.remove('sn-content-reveal');
          void node.offsetWidth;
          node.classList.add('sn-content-reveal');
          node.addEventListener('animationend', () => node.classList.remove('sn-content-reveal'), {once: true});
        });
      }
      loadingWasVisible = !!loading;
    }
    function scan() {
      scanFrame = 0;
      markCards();
      updateActiveAnchors();
      animateCounters(d);
      animateChartPaths(d);
      updateLoadingState();
      const info = activePageInfo();
      if (info.name && previousPage === null) {
        previousPage = info.name;
        previousPageIndex = info.index;
      } else if (info.name && info.name !== previousPage) {
        pageChanged(info);
      }
    }
    function scheduleScan() {
      if (scanFrame || reducedMotion) return;
      scanFrame = w.requestAnimationFrame(scan);
    }

    function updateScrollSheen() {
      scrollFrame = 0;
      for (const card of visibleCards) {
        if (!card.isConnected) continue;
        const rect = card.getBoundingClientRect();
        const height = Math.max(1, rect.height);
        const offset = ((lastScrollPosition * .18 + rect.top * .12) % height + height) % height;
        card.style.setProperty('--sn-sheen-y', offset.toFixed(1) + 'px');
      }
    }
    function handleScroll(event) {
      const target = event && event.target;
      lastScrollPosition = target && typeof target.scrollTop === 'number' && target !== d
        ? target.scrollTop : (w.scrollY || d.documentElement.scrollTop || 0);
      if (!scrollFrame && !reducedMotion) scrollFrame = w.requestAnimationFrame(updateScrollSheen);
    }
    function clearHoveredCard() {
      if (!hoveredCard) return;
      hoveredCard.dataset.snHovered = '0';
      hoveredCard.style.setProperty('--sn-tilt-x', '0deg');
      hoveredCard.style.setProperty('--sn-tilt-y', '0deg');
      hoveredCard = null;
    }
    function handlePointerMove(event) {
      if (reducedMotion || (event.pointerType !== 'mouse' && event.pointerType !== 'pen')) return;
      const card = event.target && event.target.closest ? event.target.closest(CARD_SELECTOR) : null;
      if (!card) { clearHoveredCard(); return; }
      if (hoveredCard && hoveredCard !== card) clearHoveredCard();
      hoveredCard = card;
      const rect = card.getBoundingClientRect();
      const x = Math.max(0, Math.min(rect.width, event.clientX - rect.left));
      const y = Math.max(0, Math.min(rect.height, event.clientY - rect.top));
      pointerSample = {card, x, y, width: rect.width, height: rect.height};
      if (pointerFrame) return;
      pointerFrame = w.requestAnimationFrame(() => {
        pointerFrame = 0;
        if (!pointerSample || !pointerSample.card.isConnected) return;
        const p = pointerSample;
        p.card.dataset.snHovered = '1';
        p.card.style.setProperty('--mouse-x', p.x.toFixed(1) + 'px');
        p.card.style.setProperty('--mouse-y', p.y.toFixed(1) + 'px');
        const nx = p.width ? p.x / p.width : .5;
        const ny = p.height ? p.y / p.height : .5;
        p.card.style.setProperty('--sn-tilt-x', ((nx - .5) * 2.8).toFixed(2) + 'deg');
        p.card.style.setProperty('--sn-tilt-y', ((.5 - ny) * 2.8).toFixed(2) + 'deg');
      });
    }
    function handlePointerOut(event) {
      if (!hoveredCard) return;
      const card = event.target && event.target.closest ? event.target.closest(CARD_SELECTOR) : null;
      if (card && !card.contains(event.relatedTarget)) clearHoveredCard();
    }
    function handlePressStart(event) {
      const target = event.target && event.target.closest ? event.target.closest(BUTTON_SELECTOR) : null;
      if (!target) return;
      target.dataset.snPressable = '1';
      target.dataset.snPressed = '1';
    }
    function clearPressed() {
      d.querySelectorAll('[data-sn-pressed="1"]').forEach((node) => node.dataset.snPressed = '0');
    }
    function handleNavigationPointer(event) {
      const side = sidebar();
      const button = event.target && event.target.closest ? event.target.closest('button') : null;
      if (!side || !button || !side.contains(button)) return;
      const id = button.getAttribute('data-testid') || '';
      if (!id.includes('BaseButton')) return;
      captureSnapshot(mainRoot());
    }
    function handleKeyNavigation(event) {
      if (event.key !== 'Enter' || event.isComposing) return;
      const target = event.target;
      if (!target || !target.matches || !target.matches('input, textarea')) return;
      if (sidebar() && sidebar().contains(target)) return;
      captureSnapshot(mainRoot());
    }
    function handleClick(event) {
      const clickedButton = event.target && event.target.closest ? event.target.closest('button') : null;
      const side = sidebar();
      if (clickedButton && side && side.contains(clickedButton) && !pendingSnapshot) {
        const testId = clickedButton.getAttribute('data-testid') || '';
        if (testId.includes('BaseButton')) captureSnapshot(mainRoot());
      }
      const tab = event.target && event.target.closest ? event.target.closest('[role="tab"]') : null;
      if (tab) handleTabClick(tab);
      const expander = event.target && event.target.closest ? event.target.closest('[data-testid="stExpander"]') : null;
      if (expander) {
        scheduleTimeout(() => {
          const details = expander.querySelector('[data-testid="stExpanderDetails"], details > div, [aria-expanded="true"]');
          if (details) animateEntry(details, 0);
          updateActiveAnchors();
        }, 40);
      }
    }

    if (motionQuery) {
      listen(motionQuery, 'change', (event) => {
        reducedMotion = !!event.matches;
        if (reducedMotion) {
          clearHoveredCard();
          clearPressed();
          if (scanFrame) { w.cancelAnimationFrame(scanFrame); scanFrame = 0; }
          if (scrollFrame) { w.cancelAnimationFrame(scrollFrame); scrollFrame = 0; }
          if (pointerFrame) { w.cancelAnimationFrame(pointerFrame); pointerFrame = 0; }
          removeSnapshot();
        }
      });
    }

    if ('IntersectionObserver' in w) {
      intersectionObserver = new w.IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            visibleCards.add(entry.target);
            observedCards.add(entry.target);
          } else {
            visibleCards.delete(entry.target);
            observedCards.add(entry.target);
          }
        });
      }, {root: null, rootMargin: '80px 0px', threshold: 0});
    }
    mutationObserver = new w.MutationObserver((records) => {
      const relevant = records.some((record) => {
        const target = record.target && (record.target.nodeType === 1 ? record.target : record.target.parentElement);
        return !(target && target.closest && target.closest('[data-sn-counter-running="1"]'));
      });
      if (relevant) scheduleScan();
    });
    mutationObserver.observe(d.body, {
      childList: true, subtree: true, characterData: true, attributes: true,
      attributeFilter: ['data-testid', 'aria-selected', 'aria-pressed', 'aria-busy', 'class']
    });

    listen(d, 'pointerdown', handleNavigationPointer, true);
    listen(d, 'pointerdown', handlePressStart, true);
    listen(d, 'pointermove', handlePointerMove, {capture: true, passive: true});
    listen(d, 'pointerout', handlePointerOut, true);
    listen(d, 'pointerup', clearPressed, true);
    listen(d, 'pointercancel', clearPressed, true);
    listen(d, 'click', handleClick, true);
    listen(d, 'keydown', handleKeyNavigation, true);
    listen(d, 'scroll', handleScroll, {capture: true, passive: true});
    listen(w, 'blur', clearPressed, true);
    listen(w, 'pagehide', () => {
      if (mutationObserver) mutationObserver.disconnect();
      if (intersectionObserver) intersectionObserver.disconnect();
      listeners.splice(0).forEach((remove) => remove());
      if (scanFrame) w.cancelAnimationFrame(scanFrame);
      if (scrollFrame) w.cancelAnimationFrame(scrollFrame);
      if (pointerFrame) w.cancelAnimationFrame(pointerFrame);
      Array.from(timers).forEach(cancelTimeout);
      removeSnapshot();
      delete w.__SN_ANIMATION_LAYER_V1__;
    }, {once: true});

    const api = {scan: scheduleScan};
    w.__SN_ANIMATION_LAYER_V1__ = api;
    scan();
  } catch (error) {
    try { if (host && host.console) host.console.warn('Spektral Nabız animasyon katmanı başlatılamadı:', error); } catch (_) {}
  }
})();
</script>
</body>
</html>"""


def install() -> None:
    """Ebeveyn Streamlit sayfasına tekil animasyon köprüsünü ekler."""
    components.html(BRIDGE_HTML, height=0, scrolling=False)
