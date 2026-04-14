"""
BIRINCHI MARTA ISHGA TUSHIRISH
================================
Bu faylni faqat bir marta ishga tushiring!
Telegram akkauntingizga ulanadi va session Firebase ga saqlanadi.

Ishlatish:
  pip install -r requirements.txt
  python setup.py
"""
import asyncio, requests
from telethon import TelegramClient
from telethon.sessions import StringSession

API_ID   = 36804709
API_HASH = "ad42fd38a08ec4a70bda1b504d50c778"
FB_URL   = "https://ozoddev-a3545-default-rtdb.asia-southeast1.firebasedatabase.app"

async def main():
    print("="*55)
    print("  🤖  AutoBot Pro — Birinchi Sozlash")
    print("="*55)
    print()
    print("⚠️  Telefon raqamingizni kiriting (masalan: +998901234567)")
    print()

    client = TelegramClient(StringSession(), API_ID, API_HASH)
    await client.start()

    me      = await client.get_me()
    session = client.session.save()

    print(f"\n{'='*55}")
    print(f"  ✅  Muvaffaqiyatli ulandi!")
    print(f"  👤  Ism:      {me.first_name} {me.last_name or ''}")
    print(f"  📱  Username: @{me.username or 'yo\'q'}")
    print(f"  📞  Telefon:  {me.phone}")
    print(f"{'='*55}\n")

    # Save to Firebase
    ok1 = requests.put(f"{FB_URL}/settings/session.json", json=session).status_code == 200
    ok2 = requests.put(f"{FB_URL}/settings/account.json", json={
        "name":     f"{me.first_name} {me.last_name or ''}".strip(),
        "username": me.username or "",
        "phone":    me.phone    or "",
        "id":       me.id
    }).status_code == 200

    if ok1 and ok2:
        print("  ✅  Session Firebase ga saqlandi!")
        print("  🚀  Endi 'python app.py' ni ishga tushiring!")
    else:
        print("  ⚠️  Firebase ga saqlashda xato!")
        print(f"  🔑  Session (qo'lda saqlang): {session[:60]}...")

    await client.disconnect()
    print()

asyncio.run(main())
