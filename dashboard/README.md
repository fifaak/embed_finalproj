# SleepGuardian G31 — Next.js 16 + Three.js 3D Dashboard

แดชบอร์ดแสดงผลเรียลไทม์สำหรับระบบ **SleepGuardian (Dual ESP32-S3)** ดึงข้อมูลสดโดยตรงจาก Standalone Gateway (`ESP32-S3 #2`) ผ่านจุดรวม `/api/dashboard` (พร้อม 1-second coalescing cache เพื่อลดภาระ WebServer บนไมโครคอนโทรลเลอร์) และแสดง **3D Dorm Bedroom Digital Twin**

---

## หน้าหลักของแดชบอร์ด
| เส้นทาง | สิ่งที่แสดง |
| :--- | :--- |
| **`/` (Control Room & 3D Twin)** | แผนภาพห้องนอน 3 มิติ (Three.js), ค่าสภาพอากาศสดจาก `AHT21/ENS160` (°C, %RH, eCO₂, TVOC, AQI), การ์ดสถานะโหนด (`node-01`, `node-sim-01`, `node-sim-02`), คลาสเสียง AI (`ambient`/`snore`/`talking_alarm`), กราฟระดับเสียง dBFS, ปุ่มสั่งยก/ลดธง **SG90 (`GPIO 2`)** + ปุ่ม **Test Discord Alert** และไทม์ไลน์เหตุการณ์ |
| **`/devices` (Hardware Healthcheck)** | ตารางตรวจสอบสถานะฮาร์ดแวร์ครบทั้ง **Box 1 (Sensor Node)** และ **Box 2 (Gateway)** พร้อมที่อยู่ I²C/GPIO จริง (`SDA=2/SCL=1`, `SDA=8/SCL=9`, `SG90 GPIO 2`), คิว E4 Store-and-Forward และสถานะ ThingSpeak TLS / Discord HTTPS |

---

## วิธีรันเชื่อมต่อกับ ESP32-S3 Gateway จริง

```bash
cd dashboard
npm install
```

- **macOS / Linux:**
  ```bash
  DATA_SOURCE=gateway GATEWAY_URL=http://<GATEWAY_IP> npm run dev
  ```
- **Windows (PowerShell):**
  ```powershell
  $env:DATA_SOURCE="gateway"; $env:GATEWAY_URL="http://<GATEWAY_IP>"; npm run dev
  ```
- **โหมด Mock (ไม่ต้องต่อบอร์ด):**
  ```bash
  npm run dev
  ```

เปิดเบราว์เซอร์ที่ `http://localhost:3000` (หรือ `http://localhost:3000/devices`)

> **ทางเลือกไม่ต้องรัน Node.js:** ตัว ESP32-S3 Gateway มีแดชบอร์ดฝังตัวและหน้า 3D เสิร์ฟในตัวอยู่แล้วที่ `http://<GATEWAY_IP>/` และ `http://<GATEWAY_IP>/3d` (หรือผ่าน SoftAP `SleepGuardian-GW` ที่ `http://192.168.4.1/`)

---

## ความปลอดภัย (E5)
ไม่มี API Key หรือ Token ใดๆ เก็บในแอปแดชบอร์ดนี้ คีย์ของ ThingSpeak และ Discord ทั้งหมดอยู่เฉพาะใน `firmware/include/secrets.h` (gitignored) บนตัว Gateway เท่านั้น
