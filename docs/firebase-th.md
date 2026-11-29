# เปิดระบบบุกผู้เล่นของ Duck War

โปรเจกต์ Firebase ชื่อ **Duck War** ใช้ Project ID `studio-8731384192-553ec` เดิมของ Ghost ชื่อเว็บแอปคือ **Duck War สงครามเป็ดเป็ด** เปิด Anonymous Auth แล้ว ส่วนฐาน Firestore เดิมเป็นของแอปอื่น รุ่น Cloud Functions ของ Duck War ใช้ฐานแยกชื่อ `duck-war` ในสิงคโปร์

**สถานะเริ่มต้น** เกมเล่นด่านแมวได้ทันที เซฟเดิมอยู่ที่ `duckwar.save.v1` ตัวเลือก `backendReady` เป็น `false` จนกว่าจะมีเซิร์ฟเวอร์ตรวจผล การทดสอบด้วย Emulator ใช้ทรัพยากรของเครื่องและทำได้ขณะคงแผน Spark

## ตั้งค่าใน Firebase Console

1. เปิด [Firebase Console](https://console.firebase.google.com/) และเลือก **Duck War** หากเป็นบัญชีใหม่ กด **Create a new Firebase project** ตั้งชื่อ แล้วจด Project ID สำหรับคำสั่งด้านล่าง
2. ใน **Project settings → General → Your apps** เลือกเว็บแอป Duck War หากเป็นโปรเจกต์ใหม่ กด **Add app → Web** ตั้งชื่อแล้วกด **Register app**
3. เปิด **SDK setup and configuration → Config** นำค่า `apiKey`, `authDomain`, `projectId`, `appId` ใส่ใน `firebase-web.json` ที่หน้าหลักของรีโป โปรเจกต์ Duck War ใส่ให้แล้ว ทั้งสี่ค่าเป็นค่าของเว็บแอปที่รวมอยู่ในเกมได้ กุญแจส่วนตัวของ Service Account ต้องเก็บไว้ต่างหาก
4. เปิด **Authentication → Sign-in method** เลือก **Anonymous → Enable → Save** ยืนยันสถานะ Enabled เกมจำบัญชีตามข้อมูลแอปในเครื่อง การล้างข้อมูลหรือถอนการติดตั้งอาจทำให้เข้าบัญชีเดิมไม่ได้
5. ทำขั้นต่อไปนี้เฉพาะเมื่อเจ้าของตัดสินใจเปิดบริการที่มีการเรียกเก็บเงินจริง รุ่น Cloud Functions ต้องใช้แผน **Blaze** ใน **Usage and billing → Upgrade** เลือกบัญชีเรียกเก็บเงิน ตรวจรายละเอียด แล้วค่อยยืนยัน ตั้งงบแจ้งเตือนได้ใน Google Cloud Billing การแจ้งเตือนงบประมาณไม่ได้หยุดค่าใช้จ่ายอัตโนมัติ
6. เข้า **Firestore Database → เลือกฐานข้อมูล → Create database** เลือก **Standard / Native**, ตั้ง **Database ID** เป็น `duck-war`, เลือก **asia-southeast1 (Singapore)** และ **Production mode** หากเห็นฐานชื่อนี้อยู่แล้วให้ใช้ฐานนั้น คำสั่งด้านล่างเจาะจงฐานใหม่และไม่เขียนทับ rules ของ `(default)`

## ติดตั้ง Functions และสร้างบอท

วิธีใช้ผ่านเบราว์เซอร์ เปิด **Activate Cloud Shell** ใน Firebase หรือ Google Cloud ของบัญชีเจ้าของโปรเจกต์ เมื่อเห็นช่องพิมพ์คำสั่ง ให้วางทีละชุดและรอให้จบ ถ้าใช้คอมพิวเตอร์ของตนเอง ให้ติดตั้ง Git, Node.js 22 และ Google Cloud CLI ก่อน

ดาวน์โหลดโค้ดที่มีระบบบุกและเข้าโฟลเดอร์เกม

```sh
git clone --branch main https://github.com/sunantongsan/duck-war.git
cd duck-war
npm install -g firebase-tools
firebase login --no-localhost
npm ci --prefix functions
node tests/run.cjs
```

บัญชีที่ deploy ต้องมีสิทธิ์ติดตั้ง Functions และจัดการ Firestore ในโปรเจกต์ ตรวจว่าบรรทัดสุดท้ายของเทสเป็น `all passed` แล้วติดตั้งเฉพาะกฎและดัชนีของฐาน Duck War กับฟังก์ชันที่เกมใช้

```sh
firebase deploy --only firestore:duck-war --project studio-8731384192-553ec
firebase deploy --only functions:findOpponent,functions:startAttack,functions:finishAttack,functions:uploadBase,functions:claimDefenseReports,functions:getLeaderboard --project studio-8731384192-553ec
```

เปิด **Functions** ให้เห็นหกชื่อตรงกับคำสั่ง และรอให้ **Firestore → duck-war → Indexes** แสดงว่าเปิดใช้แล้ว จากนั้นสร้างบอทด้วยบัญชีที่เข้าถึง Firestore ได้ หากเครื่องยังไม่มี Application Default Credentials ให้ลงชื่อเข้าใช้ก่อน คำสั่ง seed ใช้สิทธิ์ของผู้ดูแลเฉพาะตอนรัน

```sh
gcloud auth application-default login
node scripts/prepare-raid-engine.cjs
node functions/seed.js studio-8731384192-553ec
```

ฐานใหม่ที่ว่างจะรายงาน `Created 300 bases` รันซ้ำจะได้ `Created 0 bases` ในแท็บ **Data** ของฐาน `duck-war` จะเห็น `players/bot-001` ถึง `players/bot-300` ฐานที่เคยโดนปล้นจะเก็บยอดและโล่เดิม

## เปิดให้ผู้ทดสอบ

1. เมื่อ deploy และ seed สำเร็จ เปลี่ยน `backendReady` ใน `firebase-web.json` เป็น `true` รัน `node tests/run.cjs` และ `node scripts/patch.cjs` เพื่อสร้างชุดแพตช์ ถ้าเปลี่ยนเนื้อหาหลังเผยแพร่แล้ว ให้เพิ่ม `contentVersion` อีกรอบ
2. ส่ง Android App Bundle ที่ลงนามด้วยคีย์เดิมขึ้นแทร็ก closed testing ตัว Android ในรีโปเพิ่มเป็น versionCode 2 ตรวจว่า Play อนุญาตให้ใช้เลขนี้ก่อนอัปโหลด หากใช้ไปแล้ว เพิ่มทั้ง `app/build.gradle` และ `nativeVersion` ให้ตรงกัน
3. ให้ผู้ทดสอบกด **อัปเดต** ใน Play โดยใช้เครื่องและการติดตั้งเดิม ตัวแอปรุ่นแรกปิดกั้น HTTP ของ Firebase ที่ระดับ WebView จึงต้องอัปเดตจาก Play หนึ่งครั้ง รุ่นถัดไปใช้ content patch ได้ตามเดิม
4. ทดสอบสองเครื่อง เปิดเกมทั้งคู่ให้ส่งฐาน ปิดเกมเครื่องฝ่ายรับ รอ 95 วินาทีให้สถานะออนไลน์หมดอายุ บุกจากอีกเครื่อง แล้วเปิดเครื่องฝ่ายรับเพื่อตรวจรายงานและยอดคลัง ปิดอินเทอร์เน็ตแล้วลองด่านแมวอีกครั้ง

## กติกาและขอบเขต

การค้นหามองหาคนจริงในช่วง ±300 เหรียญกล้าหาญผ่านศึกก่อน แล้วเลือกบอทที่เหรียญกล้าหาญผ่านศึกใกล้ที่สุด การเปิดเกมต่ออายุสถานะทุก 60 วินาที การบุกล็อกฐาน 4 นาทีและใช้เวลาสู้ได้ 3 นาที มือถือรันการต่อสู้เฉพาะเครื่อง เซิร์ฟเวอร์เล่นซ้ำจากคำสั่งปล่อยทหารและใช้สกิลก่อนตัดสินดาว เหรียญกล้าหาญผ่านศึก ยอดปล้นและโล่ ผลจากคำขอเดิมส่งซ้ำได้โดยไม่จ่ายซ้ำ ถ้ากลับมาเมื่อหมดล็อกแล้วและผลยังไม่ได้รับการยืนยัน เซิร์ฟเวอร์บันทึกเป็นแพ้และไม่หักทรัพยากรฝ่ายรับ

ระบบจำกัดผัง เลเวล จำนวนทหาร และยอดคลังตามเพดานที่สร้างได้ในเกม การเติบโตของฐานในโหมดออฟไลน์ยังอ้างอิงเซฟในเครื่อง เซิร์ฟเวอร์ไม่ได้ตรวจย้อนหลังทุกการผลิตหรือการฝึกทหารในด่านแมว

เหรียญกล้าหาญผ่านศึกสะสมจากดาวที่เซิร์ฟเวอร์ยืนยันในการบุกผู้เล่น 0–3 ดาวรับ 0–3 เหรียญ แพ้ไม่หักเหรียญ แตะเหรียญบน HUD เพื่อดูผู้เล่นจริง 20 คนแรกพร้อมอันดับตนเอง ผู้มีคะแนนเท่ากันได้อันดับร่วม ผู้ที่ยังไม่มีเหรียญยังไม่มีอันดับ เหรียญเป็ดยังใช้จ่ายได้ตามเดิม

## ทดสอบโดยไม่ใช้โปรเจกต์จริง

ติดตั้ง Java ตามที่ Firebase CLI รุ่นที่ใช้กำหนด แล้วรันจากโฟลเดอร์เกม

```sh
npm ci --prefix functions
node tests/run.cjs
firebase emulators:exec --only firestore --project demo-duck-war "node tests/raid-transactions.cjs && node functions/seed.js demo-duck-war && node functions/seed.js demo-duck-war"
```

เอกสารจาก Google • [Anonymous Auth](https://firebase.google.com/docs/auth/web/anonymous-auth) • [ติดตั้ง Cloud Functions](https://firebase.google.com/docs/functions/get-started) • [จัดการหลายฐานข้อมูล](https://firebase.google.com/docs/firestore/manage-databases)
