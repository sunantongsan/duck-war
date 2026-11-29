# บริการบุกฐาน Duck War บน VPS

บริการนี้ใช้ Node.js 24 LTS และ SQLite ของ Node โดยไม่มี npm dependencies ข้อมูลอยู่ในฐานเดียวเฉพาะเกมเป็ด ผู้เล่นได้รหัสสุ่ม 256 บิตบนเครื่องเมื่อเชื่อมต่อครั้งแรก การล้างข้อมูลแอปทำให้ใช้รหัสเดิมไม่ได้

มือถือโหลดผังและรับสิทธิ์บุก 4 นาทีก่อนเปิดสนาม ระหว่างสู้ใช้เวลาเกมและคำสั่งทหารบนเครื่อง เมื่อจบเกมแสดงผลเบื้องต้นทันที เก็บคำสั่งไว้ในเซฟจนรับผลยืนยัน และอนุญาตให้กลับฐานได้ ถ้าเครื่องส่งผลทันล็อก VPS เก็บงานใน SQLite ก่อนตอบรับและตรวจย้อนหลังใน worker หนึ่งตัว ผลที่รับแล้วตรวจต่อได้หลังรีสตาร์ต รางวัล รายงาน ยอดปล้น และโล่บันทึกในธุรกรรมเดียว การสอบถามซ้ำได้ผลเดิม หากส่งผลครั้งแรกหลังหมดล็อก จะบันทึกเป็นแพ้

## ติดตั้งบนเครื่องจริง

1. ใช้คอนโซลผู้ดูแลของ VPS ตรวจ RAM, CPU, พื้นที่ว่าง และพอร์ต 17843 ก่อนติดตั้ง ตรวจให้ `/usr/bin/env node --version` ได้ v24 ในสภาพแวดล้อม systemd
2. วาง checkout ของ duck-war ไว้ที่ `/opt/duck-war` ด้วยสิทธิ์ผู้ดูแล ให้บัญชีบริการอ่านโค้ดได้ จากในไดเรกทอรีนี้รัน

   ```sh
   node scripts/prepare-raid-engine.cjs
   node tests/run.cjs
   node tests/vps-raids.cjs
   sudo install -m 0644 vps/duck-war.service /etc/systemd/system/duck-war.service
   sudo systemctl daemon-reload
   sudo systemctl enable --now duck-war
   curl --fail http://127.0.0.1:17843/duck-war/v1/health
   ```

   ระบบใช้บัญชีบริการแยก ฐานอยู่ที่ `/var/lib/duck-war/raids.sqlite` และใช้ WAL สร้างบอทครบ 300 ฐานเฉพาะรายการที่ขาด จำกัด CPU รวมครึ่งคอร์และหน่วยความจำ 320 MB เป็นค่าเริ่มต้น สำรองฐานขณะรันผ่าน SQLite backup API หรือคำสั่ง .backup ของ sqlite3

3. เพิ่มเส้นทางนี้ในไซต์ HTTPS ของ Duck War หรือในบล็อกไซต์ของโฮสต์ที่ระบุใน `raid-server.json` จัดวางก่อนกฎที่รับทุกเส้นทาง เก็บกฎของเกมอื่นไว้ตามเดิม

   ```caddy
   handle /duck-war/v1/* {
       reverse_proxy 127.0.0.1:17843
   }
   ```

   ตรวจ Caddy configuration ก่อน reload และทดสอบ `/duck-war/v1/health` ผ่าน HTTPS จากภายนอก ต้องตอบชื่อบริการ duck-war ตรวจใบรับรองและชื่อโดเมนให้ตรงก่อนเผยแพร่

4. ทดสอบ Android รุ่น 4 บนสองเครื่องโดยใช้ build ทดสอบที่เปิด `raid-server.json → enabled` ตรวจการซิงก์ฐาน การบุกเมื่อฝ่ายรับออฟไลน์เกิน 95 วินาที การกลับฐานขณะตรวจผล และรายงานเมื่อฝ่ายรับกลับเข้าเกม จากนั้นเปิดสวิตช์ในแพตช์สาธารณะ เพิ่ม contentVersion และเผยแพร่ Android App Bundle ที่ลงนามด้วย upload key เดิมให้ผู้ทดสอบอัปเดตจาก Play รุ่น 1–3 ปิดกั้นโดเมน VPS ใน WebView หากเปลี่ยนชื่อโฮสต์หรือเส้นทาง ต้องสร้างแอป Android ใหม่ให้ตรง

การเฝ้าดูบริการใช้ `journalctl -u duck-war` และ `systemctl status duck-war` เพดานจำนวนผู้เล่นต้องวัดบน VPS จริง โดยดูเวลาค้นหาฐาน ระยะรอคิวตรวจผล และเวลาส่งเฟรมบนมือถือแยกกัน

## รีโมทจาก GitHub หลังติดตั้งครั้งแรก

workflow ชื่อ **Duck War VPS** อยู่ในรีโป duck-war เลือก Actions → Duck War VPS → Run workflow → main → status หรือ deploy ผู้กดต้องเป็นเจ้าของรีโป งานนี้ทำงานแบบสั่งด้วยมือ ใช้ runner เฉพาะรีโปเป็ด และ deploy เฉพาะชุดโค้ดเซิร์ฟเวอร์ เก็บฐานข้อมูลผู้เล่นข้ามการอัปเดต หากตรวจสุขภาพภายในหลังรีสตาร์ตไม่ผ่านจะย้อนลิงก์ไปชุดก่อนหน้าเมื่อมีอยู่

ครั้งแรกผู้ดูแล VPS ต้องลงทะเบียน self-hosted runner ของรีโป duck-war ด้วยบัญชีระบบแยกชื่อ duck-war-deploy และ label `duck-war-vps` ติดตั้ง Node 24 ให้ทั้งบริการและ runner ใช้ได้ สร้าง `/srv/duck-war-deploy/releases` ให้บัญชี deploy เป็นเจ้าของ จัดให้ `/opt/duck-war` ชี้ไป `/srv/duck-war-deploy/current` และติดตั้ง unit จาก vps/duck-war.service ใน /etc/systemd/system จากนั้นเปิดใช้ unit ให้เริ่มตอนบูต กำหนด sudoers ด้วย visudo ให้บัญชี deploy รันได้เฉพาะ `/usr/bin/systemctl restart duck-war.service` และเปิดเส้นทาง Caddy ตามขั้นตอนด้านบน จึงสั่ง deploy ครั้งแรกได้ หากใช้การติดตั้งด้วย checkout โดยตรง ให้ย้าย checkout เดิมเข้า releases และตรวจลิงก์ current ก่อนเปลี่ยน /opt/duck-war เป็นลิงก์

ชื่อโฮสต์ game.guardscan.xyz เป็นจุด HTTPS ที่ระบบเดิมใช้ บริการเป็ดใช้เส้นทาง /duck-war/v1/ และพอร์ตภายในของตนเอง runner และคำสั่งติดตั้งเดิมของ Cockro มีสิทธิ์เฉพาะเกมนั้น
