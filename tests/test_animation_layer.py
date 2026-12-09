"""Animasyon katmanının temel sözleşmesini Streamlit kurulumu olmadan doğrular."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "animation_layer.py").read_text(encoding="utf-8")
styles = (ROOT / "styles.py").read_text(encoding="utf-8")
app = (ROOT / "app.py").read_text(encoding="utf-8")

css = re.search(r'ANIMATION_CSS = r"""(.*?)"""\n\nBRIDGE_HTML', source, re.S)
bridge = re.search(r'BRIDGE_HTML = r"""(.*?)"""\n\n\ndef install', source, re.S)
assert css and bridge, "Animasyon CSS/JS kaynağı eksik"
css_text = css.group(1)
js_text = bridge.group(1)

assert "650ms" in css_text
assert "cubic-bezier(0.22, 1, 0.36, 1)" in css_text
assert "prefers-reduced-motion: reduce" in css_text
assert "blur(6px)" in css_text and "blur(0)" in css_text
assert "overflow-x: hidden" in css_text and "var(--mouse-x" in css_text
assert "scale(.985)" in css_text and "rotateX" in css_text and "rotateY" in css_text
assert "MutationObserver" in js_text and "IntersectionObserver" in js_text
assert "requestAnimationFrame" in js_text and "pointermove" in js_text
assert "strokeDashoffset" in js_text and "stMetricValue" in js_text
assert "__SN_ANIMATION_LAYER_V1__" in js_text, "Köprü tekrar kurulumlarında tekil olmalı"
assert "ANIMATION_CSS" in styles and "animation_layer.install()" in app
assert "layout.render_sidebar(user, cfg)" in app, "Sol panel çağrısı korunmalı"
assert '"Analiz": lambda: analysis.render(cfg, user)' in app, "Sayfa yönlendirmesi korunmalı"

print("animasyon katmanı sözleşmesi: OK")
