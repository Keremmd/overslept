# Overslept

A small piece of the night slept in. Turn the sun so that shadows become its path home.
One finger, twelve hours, three stars in each.

## Telefonda açmak (Xcode)
1. `ios/Overslept.xcodeproj` dosyasını aç.
2. Overslept hedefi > Signing & Capabilities: kendi Team'ini seç, Bundle Identifier'ı (`com.overslept.game`) kendine göre değiştir.
3. iPhone'u bağla, hedef olarak seç, Run.

## Klasörler
- `blender/levels.py` bölümlerin tek kaynağı. `build.py` modelleri üretir (Blender + mcp-for-blender eklentisi, `python3 mcp_run.py build.py`).
- `web/` oyun: React Three Fiber, Rapier (X. saatteki sarkaç), three-mesh-bvh (gölge hesabı), postprocessing. Modeller glTF-Transform ile küçültülür.
- `ios/` yerel kabuk: gömülü sayfa, titreşim, ses ayarı. Ağ bağlantısı kullanmaz.

## Komutlar (`web/` içinde)
- `npm run dev` geliştirme, `npm run assets` modelleri küçült, `npm run ios` derle ve iOS projesine kopyala.
- `node scripts/lab.mjs "__g.drive(0)"` bot I. saati oyunun kendi koduyla oynar (dev sunucusu 5210 portunda açık olmalı: `npx vite --port 5210`).
- `node scripts/swings.mjs` rastgele savurmalarda yanma oranı.
