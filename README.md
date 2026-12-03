# Sajja สัจจะ นิทานธรรมะ

แอป Android สำหรับอ่านและฟังนิทานธรรมะภาษาไทยและอังกฤษ รุ่น 0.4.2 เก็บบทอ่านและภาพทั้งหมดในเครื่อง เสียงมาจากระบบอ่านออกเสียงออฟไลน์ของ Android เลือกภาษาและเสียงได้ตั้งแต่เปิดครั้งแรก หากยังไม่มีเสียงที่ต้องการ สามารถเปิดการตั้งค่า Android เพื่อติดตั้งเพิ่ม

หน้าคลังแยกตาม 26 บทของธรรมบทและตามนิบาตชาดก มี 302 เรื่องธรรมบท (305 ตอนอังกฤษ) และ 547 ชาดก พร้อมพระสูตรแนะนำอีกสามเรื่อง เนื้อหาภาษาอังกฤษประกอบด้วยต้นเรื่องและคาถา ส่วนไทยมีข้อคิดธรรมบทและคาถาฉบับหลวงของชาดก ภาษาไทยฉบับเล่าเต็มและความยาว 10–15 นาทีอยู่ระหว่างเรียบเรียง ความยาวจริงขึ้นอยู่กับเนื้อหาและเสียงที่เลือก

สามเรื่องแรกฟังฟรี ได้แก่ กระต่ายตื่นตูม น้ำกลางทะเลทราย และกระจกของพระราหุล เรื่องอื่นปลดล็อกทั้งสองภาษาด้วยการดูโฆษณาให้รางวัลหนึ่งครั้งต่อเรื่อง สิทธิ์เก็บในเครื่อง การเล่นเรื่องฟรีหรือเรื่องที่ปลดล็อกแล้วไม่ต้องใช้เครือข่าย

## Content patches

The Android 0.4.2 reader checks patches/v1/index.json on startup and on request in Language / voice. It installs verified JSON and WebP objects in private storage and keeps the last complete revision when offline. An open story finishes with the slides it started with. Reopen the story to read updated slides.

Edit content/episodes/<story-id>.<th or en>.json. An overrides object maps zero-based bundled slide indices to changed fields. A slides array can supply an entire narration, optionally inheriting individual bundled slides with a base index. Keep quoted verses linked to their bundled slides when editing surrounding narration. For new artwork put a WebP in content/images, set pic to image:filename.webp, and include its attribution in caption.

Run `python3 tools/content_patch.py` and commit the content sources, new objects, and index in one commit to main. The command leaves the revision unchanged when the content is identical. Content patches use no Android build job. Changes to the native reader or its data format require a compatible APK.

## Android test build

Use JDK 17, Gradle 8.9, Python 3, Android SDK Platform 35 and Build Tools 35.0.0. Run `bash tools/build.sh`. The APK is written to `build/Sajja-0.4.2.apk`. Retain the debug keystore for updates on a test device. The packaging script accepts the pinned Pāli source archive via `SAJJA_CANON` and downloads it on first build when omitted.

Debug builds use Google's sample AdMob app and rewarded unit. Release builds require the app-specific Gradle properties `sajjaAdsApp` and `sajjaRewardUnit`, consult Google's consent flow, and require the publisher's release signing configuration for distribution. Reward persistence uses the SDK reward event. Playback waits for image preparation and ad closure.

## Sources

The 213 resized Wikimedia Commons photographs include reliefs from Borobudur and Buddhavanam and Thai murals. Per-image attribution, licenses, original links and modification notes are available in the app's artwork view and in app/src/main/assets/gallery/credits.json. Scene illustrations are original Sajja artwork.

Text credits and canonical locators are in research/story-library/README.md. The Thai Jātaka passages and MN 61 reading use the Royal Thai edition, volumes 27–28 and 13, as digitized in https://github.com/kit119/D-tipitaka/tree/master/1.2 . The full English MN 61 translation is by Bhikkhu Sujato, CC0, https://suttacentral.net/mn61/en/sujato . Each historical introduction has its own source button.
