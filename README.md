# Ai_shortfilm_GoogleFlow_static

ไลน์ผลิตหนังสั้นตำนานแนวตั้ง 9:16 (≈2 นาที) แบบ **ภาพนิ่งจาก Google Flow** + เสียงพากย์ ElevenLabs + Ken Burns
ทำได้จากแชท Claude ทั้งหมด: ค้นข้อมูล → บท → เสียงพากย์ → ตั้งจังหวะช็อต → สร้างภาพใน Flow → ดึงภาพลงเครื่อง → render → มิกซ์

| ตอน | สถานะ | ไฟล์ |
|---|---|---|
| 3. กู่กุด · "เจดีย์ที่ยอดทองหายไป" (ลำพูน, 33 ช็อต, 2:10) | เสร็จ (ไม่มีซับ, เพลง 80%) · ภาพ Flow 0 เครดิต · เสียง Duang + ElevenLabs Music | [`examples/ku-kut/`](examples/ku-kut/) · [บันทึกการผลิต](examples/ku-kut/notes.md) |
| 2. หนานทิพย์ช้าง · "กระสุนนัดเดียวในวัด" (ลำปาง, 32 ช็อต, 2:00) | เสร็จ (ไม่มีซับ) · ภาพ Flow 0 เครดิต · ใช้เสียง/เพลงชุดเดิม | [`examples/thipchang/`](examples/thipchang/) · [บันทึกการผลิต](examples/thipchang/notes.md) |
| 1. เจดีย์เชียงยัน · "เจดีย์ที่แม่ครัวสร้าง" (ลำพูน, 31 ช็อต, 2:05) | **เสร็จ** · `ChiangYan_final.mp4` (ไม่มีซับ, ดนตรีสังเคราะห์) · มีดราฟต์แบบมีซับด้วย | [`examples/chiang-yan/`](examples/chiang-yan/) · [บันทึกการผลิต](examples/chiang-yan/notes.md) |

ซีรีส์ "ทำหนังสั้นตำนาน AI" — รีโปที่เกี่ยวข้อง:
[ai-legend-short-film](https://github.com/BNKnattapong/ai-legend-short-film) (คู่มือหลัก/บท/เสียง) ·
[lanna-ai-film-pipeline](https://github.com/BNKnattapong/lanna-ai-film-pipeline) (ต้นแบบ `render.py`, `make_overlays.py`) ·
[Ai-animation-with-GoogleFlow](https://github.com/BNKnattapong/Ai-animation-with-GoogleFlow) (ทำให้ภาพขยับด้วย Veo — ใช้ภาพชุดนี้ต่อได้)

---

## เวิร์กโฟลว์สองส่วน (มาตรฐานตั้งแต่ตอนกู่กุด)

**ส่วนที่ 1 — ถามทุกครั้ง** (หน้าต่างคำถามเดียว 4 ข้อ ห้ามเลือกเอง)
1. เนื้อเรื่อง — 2–4 ตัวเลือกจากคลังตำนาน (ตัดเรื่องที่ทำแล้วออก) แต่ละข้อบอกปมเปิด 1 บรรทัด
2. สไตล์การเล่า — A สารคดีเปิดปม / B ตัวละครเล่าเอง / C ตำนาน vs ข้อเท็จจริง / G ข่าวด่วนย้อนยุค ฯลฯ
3. โมเดลภาพบน Google Flow — Nano Banana 2.1 (0 เครดิต, แนะนำ) หรือรุ่นอื่นในเมนู (เช็กราคาในหน้า Flow ก่อนส่ง)
4. ความยาว — ≈60 วิ / ≈2 นาที / ≈3 นาที

**ส่วนที่ 2 — ทำอัตโนมัติจนจบ ไม่ถาม ไม่รออนุมัติบท**

| ขั้น | ทำอะไร | เครื่องมือ / คำสั่ง |
|---|---|---|
| 1 | ค้นข้อมูล แยก ตำนาน / ข้อเท็จจริง / ข้อสันนิษฐาน แล้วเขียน `script.md` (ตาราง `\| # \| หน้าที่ \| ภาพ \| บทพากย์ \| ป้าย \|`) | คลังตำนาน (Claude Doc) + ค้นเว็บ |
| 2 | เสียงพากย์ 1 เทค | ElevenLabs `eleven_v4` เสียง Duang · `generations_count=1` |
| 3 | จังหวะช็อต | `scripts/align_vo.py vo.mp3 examples/<ตอน>/vo_prompt.txt` → ย้าย `vo_segs.json` `durs_vo.json` เข้า `examples/<ตอน>/` |
| 4 | เพลง 1 เวอร์ชัน (ไม่มีร้อง, ลำดับพลังงานตามเวลา) | ElevenLabs `eleven_music_v2_5` (≈900 เครดิต) |
| 5 | ภาพ — วาง `flow_scenes.js` + `__put(k)` แล้วกด Return จริง ห่าง 3–4 วิ | built-in browser · Flow รูปภาพ · 9:16 · x1 · คิดต่ำ |
| 6 | ดึงภาพ — fetch `=s0` → JPEG q0.8 → base64 ก้อนเดียว → อ่านทีละ 250k ตัวอักษร (ยิงขนาน 4–6 ชิ้น) → ประกอบด้วย python | `javascript_tool` + `json.JSONDecoder().raw_decode` |
| 7 | ตรวจภาพ | `scripts/contact_sheet.py` |
| 8 | อัปขึ้น Google Drive — โฟลเดอร์ใหม่ `<ตอน>_<ชื่อไทย>_Flow_images_<วันที่>` (sNN.jpg + สตอรีบอร์ด PDF) · เสียง/เพลงเข้าโฟลเดอร์ Sound | Drive `create_file` (file reference, ≤3 MB/ไฟล์ — เพลงลดเป็น 160k) |
| 9 | สตอรีบอร์ด — `make_shots.py` แบบมีซับ → เพิ่มคีย์ `"title"` ใน shots.json → `storyboard.py` | PDF A4 12 ช็อต/หน้า |
| 10 | render ไม่มีซับ — `make_shots.py --nosub` → `make_overlays.py` → `render.py` 4 ช่วงขนาน → concat `video.mp4` | |
| 11 | มิกซ์ | `MUSIC_GAIN=0.8 python3 scripts/mix.py vo.mp3 music.mp3 <ตอน>_Flow_NoSub.mp4` (−14 LUFS) |
| 12 | ส่ง mp4 + สตอรีบอร์ดในแชท พร้อมเครดิตที่ใช้และจุดที่ควรเช็ก · เตรียม `examples/<ตอน>/` + `notes.md` แล้ว**รอผู้ใช้สั่ง push** | git |

บทเรียน:
- ไม่ต้องใช้ Scribe ตรวจว่าเพลงมีเสียงร้อง (เสีย 748 เครดิต) — ใส่ "No vocals" ในพรอมต์พอ
- `style.txt` บรรยายสภาพสถานที่ (เช่น "ยอดหัก") จะถูกใช้กับทุกช็อต → ช็อตที่ต่างไปให้เขียนกำกับในพรอมต์ช็อต ("NEW and COMPLETE, not broken")
- ฟอนต์: `pip install brotli --break-system-packages` ก่อน `tools/get_fonts.sh`
- เครดิตตอนกู่กุด (2:10): เสียงพากย์ 1,980 + เพลง 900 · ภาพ 0

## ภาพรวม

```
ข้อมูลดิบ (โพสต์/คลังตำนาน) ──ค้นเว็บยืนยัน──▶ script.md  (ตาราง ภาพ | ซับ | ป้าย, 1 ประโยค = 1 ช็อต)
        │
        ├─▶ vo_prompt.txt ──ElevenLabs eleven_v4 "Duang" 1 เทค──▶ vo.mp3
        │        └─ scripts/align_vo.py (silencedetect + DP, 0 เครดิต) ──▶ vo_segs.json, durs_vo.json
        │
        ├─▶ prompts.md + style.txt ──scripts/build_flow_prompts.py──▶ flow_prompts.json / flow_scenes.js
        │        └─ Google Flow · Nano Banana 2.1 · 9:16 · x1 (0 เครดิต) ── tools/flow_submit.js
        │        └─ Chrome + tools/flow_save_to_folder.js ──▶ Movies/ai/<ตอน>/s01–s31.jpg
        │
        └─▶ scripts/make_shots.py ──▶ shots.json (+ shots_nosub.json)
                 └─ make_overlays.py → render.py (4 ช่วงขนาน) → concat → scripts/mix.py ──▶ final.mp4
```

## ขั้นตอนละเอียด

### 1. ข้อมูลและบท
- แยก 3 กอง: **ตำนาน / ข้อเท็จจริงที่มีปี-ชื่อ / ข้อสันนิษฐาน** แล้วค้นเว็บยืนยันทุกข้อที่มาจากโพสต์
  ข้อที่ยืนยันไม่ได้ให้เล่าแบบเปิด ("นักวิชาการบางท่าน…") และติดป้าย "ข้อสันนิษฐาน"
- เขียนบทตาม `prompts/script-template.md`: เปิดด้วยปม, เทียบยุคปัจจุบัน, จบวนกลับ, ปิดด้วยคำถามชวนคอมเมนต์
- ท้าย `script.md` มีหัวข้อ "จุดที่เติม/ตีความเอง" — ส่งบทให้เจ้าของงานอนุมัติก่อนสร้างเสียง

### 2. เสียงพากย์ (ElevenLabs)
- โมเดล `eleven_v4`, เสียง **Duang – Deep, Engaging Storyteller** (`jucSqawHKM1rUNf78oZQ`), **`generations_count=1`**
- `vo_prompt.txt`: 1 บรรทัด = 1 ช็อต, `[pause]` ท้ายทุกบรรทัด, `…` ตรงจุดเว้นจังหวะ,
  แท็กอารมณ์ (`[softly] [mysterious] [warmly] [lightly] [serious]`) เฉพาะตรงที่อารมณ์เปลี่ยน,
  ตัวเลขเขียนเป็นคำอ่าน, "พ.ศ." เขียนเป็น "พุทธศักราช"
- ราคา ≈ 1 เครดิต/ตัวอักษร (ตอนนี้ 1,989 ตัวอักษร = 2,002 เครดิต, ยาว 1:59)
- ดาวน์โหลด mp3 ด้วย curl จาก `elevenlabsusercontent.com` (ต้องเปิดโดเมนนี้ใน Settings → Capabilities)
  แล้วเก็บสำเนาใน Google Drive โฟลเดอร์ Sound

### 3. ตั้งจังหวะช็อตจากเสียง (0 เครดิต)
```bash
python3 scripts/align_vo.py vo.mp3 examples/<ตอน>/vo_prompt.txt   # → vo_segs.json, durs_vo.json
```
หาช่วงเงียบด้วย ffmpeg แล้วจับคู่กับจำนวนตัวอักษรต่อบรรทัด (dynamic programming) — ไม่ต้องใช้ Scribe
ตรวจผลลัพธ์: ทุกบรรทัดควรยาวใกล้ค่า `exp` และไม่มีบรรทัดไหนติดกัน

### 4. สร้างภาพใน Google Flow (Nano Banana 2.1, 0 เครดิต)
1. เปิด `flow.google.com` → โปรเจกต์ใหม่ → เมนูตั้งค่าล่างขวา: **รูปภาพ · 9:16 · Nano Banana 2.1 · x1 · ระดับการคิด ต่ำ**
2. Flow ไม่มีช่อง system instruction → ใส่ `style.txt` นำหน้าทุกพรอมต์ และขึ้นต้นด้วย `SHOT NN:`
   ```bash
   python3 scripts/build_flow_prompts.py examples/<ตอน>    # → flow_prompts.json, flow_scenes.js
   ```
3. วาง `flow_scenes.js` และ `tools/flow_submit.js` ใน console ของหน้าโปรเจกต์ → `__put(k)` แล้วกด Enter จริง
   ทีละช็อต (Flow มี reCAPTCHA ตอนส่ง จึงต้องกดปุ่มจริง ไม่ใช่สั่งด้วยสคริปต์) — ส่งต่อกันได้เลย Flow จะต่อคิวเอง
4. ตรวจว่าครบ: `await __done()`

### 5. ดึงภาพลงเครื่อง
ลิงก์ไฟล์ของ Flow (`flow.google.com/asb/…=s0`) เปิดได้เฉพาะเมื่อล็อกอิน Google
→ เครื่องคลาวด์และ ElevenLabs ดึงตรงไม่ได้, เบราว์เซอร์ในแอป Claude ก็ไม่บันทึกไฟล์ดาวน์โหลด
**ทางที่ใช้ได้:** Chrome ของเราเอง + `tools/flow_save_to_folder.js`
1. วางสคริปต์ใน console → ปุ่มแดงขึ้นกลางจอ → คลิก → เลือกโฟลเดอร์แม่ (เช่น `Movies/ai`) → อนุญาตแก้ไขไฟล์
2. ได้ `Movies/ai/<ตอน>/s01.jpg … s31.jpg` (ขนาดจริง 768×1376)
3. ในแอป Claude กด **Add folder** เลือกโฟลเดอร์นั้น เพื่อให้ Claude ดึงไฟล์มา render
4. ตรวจทุกภาพก่อน render: `python3 scripts/contact_sheet.py examples/<ตอน>/images sheet.jpg`

### 6. Render
```bash
pip install pillow numpy fonttools brotli && tools/get_fonts.sh          # Pillow ต้องมี libraqm
python3 scripts/make_shots.py examples/<ตอน> "ชื่อเรื่อง" "บรรทัดรอง · ลำพูน"            # มีซับ
python3 scripts/make_shots.py examples/<ตอน> "ชื่อเรื่อง" "บรรทัดรอง · ลำพูน" --nosub    # ไม่มีซับ (ยังมีป้าย+ชื่อเรื่อง)
python3 scripts/make_overlays.py examples/<ตอน>/shots.json
cd scripts && E=../examples/<ตอน>/shots.json
python3 render.py $E 0 935 /tmp/c1.mp4 & python3 render.py $E 935 1870 /tmp/c2.mp4 &
python3 render.py $E 1870 2805 /tmp/c3.mp4 & python3 render.py $E 2805 3740 /tmp/c4.mp4 & wait
```
(ตัวเลขช่วงเฟรม = แบ่ง `end_frame` ใน shots.json เป็น 4 ส่วน) แล้ว concat เป็น `video.mp4` ในโฟลเดอร์ build

### 7. เพลงและมิกซ์
- เพลง: Google AI Studio → Lyria 3 Pro ด้วย `examples/<ตอน>/music-lyria.txt` (โครง `[mm:ss – mm:ss]` จาก `durs_vo.json`)
- มิกซ์ (ในโฟลเดอร์ build ที่มี `video.mp4`, `durs_vo.json`):
  ```bash
  python3 scripts/mix.py vo.mp3 music.mp3 Final.mp4   # เพลง duck ใต้เสียงพูด → −14 LUFS
  python3 scripts/mix.py vo.mp3 - Draft.mp4           # ดราฟต์เสียงพูดอย่างเดียว ระหว่างรอเพลง
  MUSIC_GAIN=0.8 python3 scripts/mix.py vo.mp3 music.mp3 Final.mp4   # เพลงเบาลง 20%
  ```

## บทเรียนจากตอนเจดีย์เชียงยัน
- **อย่าใส่ตัวละครไว้ใน style block** — ใส่คำบรรยายแม่ครัวไว้ใน style ที่นำหน้าทุกพรอมต์ ทำให้เธอโผล่แทบทุกภาพ
  (แผนที่, มุมบน) → ตอนหน้าเก็บ style ไว้แค่สไตล์ภาพ แล้วบรรยายตัวละครเฉพาะช็อตที่มีเธอ
- ภาพบางภาพมีกรอบกระดาษ — `trim()` ใน `scripts/common.py` ตัดให้อัตโนมัติ
- Flow รุ่นนี้ให้ภาพ 768×1376 (ฟรี) — พอสำหรับ 1080×1920 + Ken Burns แต่ถ้าต้องคมกว่านี้ให้ใช้ปุ่ม upscale ของ Flow
- `render.py` วาด `subNN.png` ทุกไฟล์ที่เจอในโฟลเดอร์ overlay → เวอร์ชันไม่มีซับต้องใช้โฟลเดอร์ overlay แยก (`--nosub` ทำให้)
- ข้อเท็จจริงที่โพสต์ต้นทางระบุแต่หาแหล่งยืนยันไม่ได้ (ชื่อภิกษุทิเบต) → คงไว้เป็นข้อสันนิษฐาน และพูดให้แคบลง
  (วัดเจดีย์เจ็ดแถว "รับอิทธิพลล้านนา" แทน "ลอกจากเชียงยัน")
- ElevenLabs สร้างภาพ Nano Banana ได้เหมือนกันแต่ ≈204 เครดิต/ภาพ (≈6,300 ต่อ 31 ภาพ) — Flow ฟรี

## เครดิต / ข้อควรระวัง
- ภาพ: Google Flow · Nano Banana 2.1 · เสียงบรรยาย: ElevenLabs (Duang) · เพลง: Google Lyria 3 Pro
- ฟอนต์ Kanit / Sarabun โดย Cadson Demak (SIL OFL) · `render.py` / `make_overlays.py` / `common.py` มาจาก lanna-ai-film-pipeline
- ติดป้าย AI-generated ตอนโพสต์ · ไม่วาดหน้าพระภิกษุและนักเรียนชัด
- รีโปนี้เป็น public: ห้าม commit API key, token, `.env` และไฟล์ภาพ/เสียง/วิดีโอ (ดู `.gitignore`)
