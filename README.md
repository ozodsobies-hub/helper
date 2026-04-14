# 🤖 AutoBot Pro — OzodDev v2.0

Telegram shaxsiy akkauntga kelgan xabarlarga avtomatik javob beruvchi kuchli tizim.

---

## 📁 FAYL TUZILMASI

```
autobot2/
├── app.py           ← Asosiy server (Flask + Telethon userbot)
├── setup.py         ← Birinchi marta Telegram'ga ulash (1 marta)
├── requirements.txt ← Python kutubxonalari
├── Procfile         ← Railway deploy uchun
├── static/
│   └── index.html   ← Katta, chiroyli boshqaruv paneli
└── README.md        ← Siz o'qiyotgan fayl
```

---

## 🚀 ISHGA TUSHIRISH

### 1. Kompyuterda (Windows/Mac/Linux)

```bash
# 1. Python o'rnating: https://python.org (Python 3.11+)
# 2. Terminal/CMD ochib autobot2 papkasiga kiring:

pip install -r requirements.txt

# 3. Telegram'ga birinchi marta ulaning (1 marta):
python setup.py
# → Telefon raqam kiriting (+998...)
# → Telegramdan kelgan kodni kiriting

# 4. Serverni ishga tushiring:
python app.py

# 5. Brauzerda oching:
# http://localhost:5000
# Login: ozodbek | Parol: ozodbek1209
```

---

### 2. Railway.app (Internet, bepul) ✅ TAVSIYA

**Qadam 1** — GitHub
1. https://github.com → Sign Up (bepul)
2. "New repository" → nom: `autobot2` → Public → Create
3. "uploading an existing file" → barcha fayllarni tortib tashlang
4. "Commit changes"

**Qadam 2** — Railway
1. https://railway.app → "Login with GitHub"
2. "New Project" → "Deploy from GitHub repo" → `autobot2`
3. Deploy bo'lishini kuting (2-3 daqiqa) ⏳
4. Settings → Networking → "Generate Domain"
5. Sizga link beriladi: `https://autobot2-xxx.up.railway.app`

**Qadam 3** — Setup (muhim!)
1. Railway dashboard → loyiha → "New Service" yoki terminal
2. `python setup.py` ishga tushiring
3. Telefon raqam va kodni kiriting

**Qadam 4** — Saytga kiring
- `https://autobot2-xxx.up.railway.app`
- Login: `ozodbek` | Parol: `ozodbek1209`

---

## 🤖 TELEGRAM BOT SOZLASH

Botga xabar yuboring (bot: `@YourBotUsername`):

| Buyruq | Natija |
|--------|--------|
| `/start` | Panel menyusini ochish, Chat ID saqlash |
| `/panel` | Menyuni ko'rsatish |
| `/setdefault Matn` | Default javobni o'zgartirish |
| `/help` | Barcha buyruqlar |

**Tugmalar:**
- 🟢/🔴 Bot yoqish/o'chirish
- 📋 Qoidalar ro'yxati
- ➕ Yangi qoida qo'shish (3 qadam: kalit → javob → tur)
- 📊 Statistika
- 📝 So'nggi loglar
- ⚙️ Sozlamalar
- 👤 Akkaunt ma'lumotlari
- 🗑️ Loglarni tozalash

---

## 🌐 SAYT FUNKSIYALARI

| Sahifa | Funksiyalar |
|--------|-------------|
| **Dashboard** | Statistika kartalar, akkaunt banneri, so'nggi loglar, tezkor qoidalar |
| **Qoidalar** | Qo'shish, tahrirlash, o'chirish, yoqish/o'chirish, qidirish |
| **Loglar** | Kim yozdi, xabar, javob, vaqt — 100 ta log |
| **Sozlamalar** | Default javob, bildirishnoma ID, bloklangan userlar |
| **Akkaunt** | Telegram akkaunt ma'lumotlari |

---

## 🔑 MOSLIK TURLARI

| Tur | Izoh | Misol |
|-----|------|-------|
| `contains` | Xabarda kalit so'z bo'lsa | "narx" → "narx qancha?" da ishlaydi |
| `exact` | Aynan shu so'z | "salom" → faqat "salom" ga |
| `starts` | Xabar shu so'zdan boshlanishi | "help" → "help me" da ishlaydi |
| `ends` | Xabar shu so'z bilan tugashi | "?" → savol beruvchilarga |
| `regex` | Regex pattern (ilg'or) | `\d+` → raqam bo'lsa |

---

## ⚠️ MUHIM

1. `setup.py` — faqat **bir marta** ishga tushiriladi
2. Session Firebase da saqlanadi — qayta kirish shart emas
3. Railway bepul tier: oyiga 500 soat (yetarli)
4. API kalitlarini hech kimga bermang!

---

## 🛠️ XATOLIKLAR

| Xato | Yechim |
|------|--------|
| `ModuleNotFoundError` | `pip install -r requirements.txt` |
| Bot javob bermayapti | Saytda Bot ON ekanligini tekshiring |
| "Auth error" | `python setup.py` ni qayta ishga tushiring |
| Firebase xato | Internet ulanishini tekshiring |

---

*OzodDev AutoBot Pro v2.0 — 2024*
