# Animasyon katmanı — Spektral Nabız

Bu ekleme mevcut görünümü, renkleri, yerleşimi, başlıkları, kart içeriklerini,
sol `st.sidebar` gezinmesini, sayfa yönlendirmelerini, 3B kalp modelini ve Zeta
ses/NLP motorunu değiştirmeden istemci tarafında animasyon sağlar.

## Eklenen ve değiştirilen dosyalar

- `animation_layer.py` — 650 ms ortak hareket eğrisi, ebeveyn Streamlit sayfasına
  bağlanan tekil JavaScript köprüsü, geçiş/kart/sayı/grafik/kaydırma/yükleme hareketleri.
- `styles.py` — mevcut tema CSS'ine yalnızca animasyon CSS katmanı eklendi; renk ve
  görünüm tanımları korunmuştur.
- `app.py` — mevcut tema yüklemesinin hemen ardından animasyon köprüsü başlatılır.
  Sol panel, sayfa sözlüğü ve sayfa render sırası aynıdır.
- `tests/test_animation_layer.py` — animasyon sözleşmesini Streamlit olmadan
  denetleyen regresyon testi.
- `tests/run_all.sh` — yeni regresyon testi mevcut test komutuna dahil edildi.

## Etkin animasyonlar

- **Sayfa geçişi:** Sol panelde farklı bir sayfa seçildiğinde önceki ana içerik
  etkileşimsiz bir görsel kopya olarak 650 ms'de küçülüp silinir; yeni içerik
  sayfa listesindeki yöne göre en fazla ±14 px yatay, 12 px dikey hareketle
  ve ilk yaklaşık 150 ms içindeki bulanıklık çözülmesiyle görünür. Zeta gibi
  kod tarafından başlatılan gezinmelerde yeni sayfanın giriş animasyonu çalışır.
- **Sekmeler ve açılır paneller:** Mevcut sekme/panel tetikleyicileri aynı süre ve
  eğri ile içerik girişini, odak ışığını ve basma geri bildirimini alır.
- **Kartlar:** İmleç konumuna bağlı düşük opaklıklı ışık, en fazla yaklaşık ±1,4°
  eğim, ince üst kenar yansıması, seçili/açık öğe odağı ve 650 ms basma tepkisi.
- **Kaydırma:** Görünür kartlar `IntersectionObserver` ile takip edilir; parlaklık
  şeridi yalnızca görünür öğelerde `requestAnimationFrame` ile güncellenir.
- **Sayılar:** Streamlit metrik değerleri ilk görünüşte sıfırdan, sonraki değer
  değişimlerinde önceki değerden hedefe 650 ms içinde ilerler. Sayı metni ve birimi
  korunur.
- **Grafikler:** Plotly çizgi yolları ve `.sn-sparkline` SVG yolları 650 ms'de
  çizilerek görünür.
- **Yükleme:** Streamlit yükleme göstergesi nefes hareketi yapar; gösterge
  kalktığında metrik, grafik, tablo ve özel kart içeriği yumuşakça belirir.
- **Erişilebilirlik:** `prefers-reduced-motion: reduce` etkinse hareketler devre
  dışı bırakılır veya anlık hale getirilir.

Köprü `window.__SN_ANIMATION_LAYER_V1__` korumasıyla tek kez kurulur. Uygulama
rerun yaptığında ikinci bir olay dinleyicisi/MutationObserver kurulmaz. Sayfa
çıkış kopyasında iframe, script, ses ve video düğümleri kaldırıldığı için Zeta
oynatıcısı kopya üzerinden ikinci kez başlatılmaz. Dinleyiciler, gözlemciler ve
animasyon kareleri sayfa kapanırken temizlenir.

## Test

Depo kökünde:

```bash
bash tests/run_all.sh
```

Uygulamayı gerçek tarayıcıda kontrol etmek için:

1. `streamlit run app.py` ile başlatıp giriş yapın.
2. Sol panelde önce daha aşağıdaki, sonra daha yukarıdaki bir bölüme geçin.
   Eski içeriğin geri çekildiğini, yenisinin yönlü ve bulanıklıktan netleşerek
   geldiğini kontrol edin. Sol panelin yeri ve düğmeleri değişmemelidir.
3. Analiz sayfasında geçerli örnek veri oluştuğunda BPM/SDNN/RMSSD değerlerinin
   akıcı sayıldığını; Plotly EKG çizgisinin çizilerek geldiğini kontrol edin.
4. Frekans Rehberi kartlarının üzerinde imleci gezdirin; ışığın imleci takip
   ettiğini, eğimin küçük kaldığını ve karttan çıkınca düzeldiğini kontrol edin.
5. Raporlar sayfasındaki açılır alanı açıp kapatın; düğme/kart basma ve seçili
   öğe ışığını kontrol edin.
6. Sayfayı kaydırırken kart üstündeki ince parlaklık çizgisinin ağır hareketini
   gözlemleyin. Veri yükleme sırasında gösterge ve sonrasındaki içerik geçişini
   kontrol edin.
7. İşletim sistemi hareket azaltma tercihini açıp sayfayı yenileyin; geçiş ve
   hover hareketlerinin devre dışı kaldığını doğrulayın.

> Not: Bu çalışma ortamında Streamlit sunucusu ve gerçek tarayıcı DOM'u kurulu
> olmadığından canlı etkileşimli tarayıcı testi yapılamadı. Otomatik Python
> regresyon/smoke testleri ve eklenen JavaScript'in Node sözdizimi denetimi
> çalıştırıldı.
