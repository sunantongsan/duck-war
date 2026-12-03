# Sajja สัจจะ นิทานธรรมะ

แอป Android สำหรับอ่านและฟังนิทานธรรมะภาษาไทยและอังกฤษ รุ่น 0.4.0 เก็บบทอ่านและภาพทั้งหมดในเครื่อง เสียงมาจากระบบอ่านออกเสียงออฟไลน์ของ Android เลือกภาษาและเสียงได้ตั้งแต่เปิดครั้งแรก หากยังไม่มีเสียงที่ต้องการ สามารถเปิดการตั้งค่า Android เพื่อติดตั้งเพิ่ม

หน้าคลังแยกตาม 26 บทของธรรมบทและตามนิบาตชาดก มี 302 เรื่องธรรมบท (305 ตอนอังกฤษ) และ 547 ชาดก พร้อมพระสูตรแนะนำอีกสามเรื่อง เนื้อหาภาษาอังกฤษประกอบด้วยต้นเรื่องและคาถา ส่วนไทยมีข้อคิดธรรมบทและคาถาฉบับหลวงของชาดก ภาษาไทยฉบับเล่าเต็มและความยาว 10–15 นาทีอยู่ระหว่างเรียบเรียง ความยาวจริงขึ้นอยู่กับเนื้อหาและเสียงที่เลือก

สามเรื่องแรกฟังฟรี ได้แก่ กระต่ายตื่นตูม น้ำกลางทะเลทราย และกระจกของพระราหุล เรื่องอื่นปลดล็อกทั้งสองภาษาด้วยการดูโฆษณาให้รางวัลหนึ่งครั้งต่อเรื่อง สิทธิ์เก็บในเครื่อง การเล่นเรื่องฟรีหรือเรื่องที่ปลดล็อกแล้วไม่ต้องใช้เครือข่าย

## Android test build

Use JDK 17, Gradle 8.9, Python 3, Android SDK Platform 35 and Build Tools 35.0.0. Run `bash tools/build.sh`. The APK is written to `build/Sajja-0.4.0.apk`. Retain the debug keystore for updates on a test device. The packaging script accepts the pinned Pāli source archive via `SAJJA_CANON` and downloads it on first build when omitted.

Debug builds use Google's sample AdMob app and rewarded unit. Release builds require the app-specific Gradle properties `sajjaAdsApp` and `sajjaRewardUnit`, consult Google's consent flow, and require the publisher's release signing configuration for distribution. Reward persistence uses the SDK reward event. Playback waits for image preparation and ad closure.

## Sources

The 213 resized Wikimedia Commons photographs include reliefs from Borobudur and Buddhavanam and Thai murals. Per-image attribution, licenses, original links and modification notes are available in the app's artwork view and in app/src/main/assets/gallery/credits.json. Scene illustrations are original Sajja artwork.

Text credits and canonical locators are in research/story-library/README.md. The Thai Jātaka passages and MN 61 reading use the Royal Thai edition, volumes 27–28 and 13, as digitized in https://github.com/kit119/D-tipitaka/tree/master/1.2 . The full English MN 61 translation is by Bhikkhu Sujato, CC0, https://suttacentral.net/mn61/en/sujato . Each historical introduction has its own source button.
