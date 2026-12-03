# Sajja สัจจะ นิทานธรรมะ

แอป Android สำหรับอ่านและฟังเรื่องจากพระไตรปิฎกเป็นภาษาไทยหรืออังกฤษ รุ่น 0.1.0 มีสามเรื่อง กระจกของพระราหุล (MN 61) ลูกศรสองดอก (SN 36.6) และสายพิณของพระโสณะ (AN 6.55) แต่ละเรื่องมีฉบับเต็มและฉบับย่อ

ตัวค้นหาในเครื่องใช้ TF-IDF จากกลุ่มตัวอักษรและคำในคลังสองภาษา เพื่อจับคู่ข้อความเช่น “รู้สึกเหนื่อยหมดไฟ” กับพระสูตร บทเล่าเป็นสำนวนเรียบเรียง มีชื่อและเลขพระสูตรกำกับ เสียงประจำเรื่องสังเคราะห์ไว้ด้วยโมเดลภาษาไทยและอังกฤษ บรรจุมากับแอปครบทั้ง 24 ช่วง ผู้ใช้เลือกให้ Android สังเคราะห์เสียงสดได้ด้วย แอปจะเลือกเสียงออฟไลน์ที่ติดตั้งแล้วและกลับมาใช้เสียงประจำเรื่องเมื่อเสียงระบบไม่พร้อม การเปิดพระสูตรฉบับอ้างอิงใช้เบราว์เซอร์ภายนอก

## Build the Android test APK

Requires Android SDK Platform 35, Build Tools 35.0.0, JDK 17+, Node, bash, and zip. From the project directory:

```sh
node tests/catalog.cjs
bash tools/build.sh
```

The installable test build is `build/Sajja-0.1.0.apk` (Android 8+). The default debug signing key stays under `build/`. Reuse the same local debug keystore for in-place test updates. The package is `th.sajja.stories`. The app requests no Internet permission. The large neural voice models are development tools and are not packaged in the APK.

## Narration and sources

The Thai clips use FastThaiG2P and the Thai Kokoro voice thai_som (v0.3.0). English uses Piper's en_US-ljspeech-medium voice trained on the public-domain LJ Speech dataset. The artwork was generated for Sajja. The Thai and English texts are original retellings. Their references are embedded in the app and listed below.

- [MN 61](https://www.dhammatalks.org/suttas/MN/MN61.html)
- [SN 36.6](https://www.dhammatalks.org/suttas/SN/SN36_6.html)
- [AN 6.55](https://www.dhammatalks.org/suttas/AN/AN6_55.html)
- [Thai voice models](https://github.com/awslabs/FastThaiG2P/releases/tag/v0.3.0)
- [English voice model](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/ljspeech/medium)

To regenerate audio, install FastThaiG2P with its ONNX backend, piper-tts, NumPy, FFmpeg and Node. Place the Thai ONNX model, config and voicepack or the English ONNX model and its JSON in a local directory. Run `python tools/render_voice.py th MODEL_DIRECTORY` or `python tools/render_voice.py en MODEL_DIRECTORY`; the scripts use local model files. Rebuild the APK after updating the clips.
