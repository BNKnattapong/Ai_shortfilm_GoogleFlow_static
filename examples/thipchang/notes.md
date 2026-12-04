# บันทึกการผลิต — หนานทิพย์ช้าง (แบบภาพนิ่ง Google Flow)

- ที่มา: ตอนเดียวกับรีโป [Ai-animation-ink-style](https://github.com/BNKnattapong/ai-animation-ink-style) (ภาพลายหมึกด้วยโค้ด) — นำสตอรีบอร์ด 32 ช็อตมาสร้างภาพใหม่ใน Flow
- บท/แหล่งข้อมูล: `script.md` + [ai-legend-short-film/examples/thipchang](https://github.com/BNKnattapong/ai-legend-short-film/tree/main/examples/thipchang)
- ภาพ: Google Flow · Nano Banana 2.1 · 9:16 · x1 · คิดต่ำ · **0 เครดิต** · 32/32 ภาพผ่านรอบแรก (768×1376)
- style.txt ไม่มีตัวละคร — บรรยายหนานทิพย์ช้าง/ท้าวมหายศซ้ำเฉพาะช็อตที่มี → หน้าตาคงที่พอใช้ (#11 #13 #17 #20 #25)
- ดึงภาพ: ปุ่ม `flow_save_to_folder.js` เปิดหน้าต่างเลือกโฟลเดอร์ไม่ได้เมื่อ Chrome ไม่ได้อยู่หน้าสุด → ใช้ดาวน์โหลดปกติแทน (fetch blob → `<a download>`) ลง Downloads แล้ว `device_request_folder_access ~/Downloads` + `device_stage_files` (รอบแรกได้ 31/32 ดาวน์โหลดซ้ำเฉพาะไฟล์ที่ขาด)
- เสียง: ใช้ vo.mp3 + music.mp3 ชุดเดิมของตอน (ElevenLabs, ใช้ไปแล้ว ~2,912 เครดิต) — รอบนี้ไม่เสียเครดิตเพิ่ม · `durs_vo.json` เดิม
- render: `make_shots.py --nosub --dissolve 3,10,19,25,30` → 4 ช่วงขนาน → `mix.py` → `ThipChang_Flow_nosub.mp4` (1:59.9)
- จุดสังเกต: #01/#31 เสารั้วออกมาเป็นไม้มากกว่าสำริด · #19 กระดานหมากรุกแบบสากล · #28 มีเครื่องหมาย "?" ในภาพ
- มิกซ์ซ้ำ: เพลงเบาลง 20% ด้วย `MUSIC_GAIN=0.8 python3 scripts/mix.py vo.mp3 music.mp3 out.mp4` → `ThipChang_Flow_nosub_music80.mp4` (ฉบับใช้งาน)
- สถานะ: เสร็จ (ไม่มีซับ, เพลง 80%)
