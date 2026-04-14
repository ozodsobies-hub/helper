import os, json, asyncio, threading, requests, re
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from datetime import datetime

app = Flask(__name__, static_folder='static')
CORS(app)

API_ID    = 36804709
API_HASH  = "ad42fd38a08ec4a70bda1b504d50c778"
BOT_TOKEN = "8638377797:AAFkD16aMSOAkVigXQmG63EsDvlgTfDSQvU"
OWNER_ID  = 6318021745
FB_URL    = "https://ozoddev-a3545-default-rtdb.asia-southeast1.firebasedatabase.app"

def fb_get(path):
    try:
        r = requests.get(f"{FB_URL}/{path}.json", timeout=5)
        return r.json() if r.status_code==200 and r.text!='null' else None
    except: return None

def fb_set(path, data):
    try: return requests.put(f"{FB_URL}/{path}.json", json=data, timeout=5).status_code==200
    except: return False

def fb_push(path, data):
    try: return requests.post(f"{FB_URL}/{path}.json", json=data, timeout=5).status_code==200
    except: return False

def fb_del(path):
    try: requests.delete(f"{FB_URL}/{path}.json", timeout=5); return True
    except: return False

def tg(chat_id, text, kb=None):
    p = {"chat_id":chat_id,"text":text,"parse_mode":"HTML"}
    if kb: p["reply_markup"] = json.dumps(kb)
    try: requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json=p, timeout=5)
    except: pass

def tg_edit(chat_id, msg_id, text, kb=None):
    p = {"chat_id":chat_id,"message_id":msg_id,"text":text,"parse_mode":"HTML"}
    if kb: p["reply_markup"] = json.dumps(kb)
    try: requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/editMessageText", json=p, timeout=5)
    except: pass

def tg_answer(cid, text=""):
    try: requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/answerCallbackQuery",
                       json={"callback_query_id":cid,"text":text}, timeout=5)
    except: pass

def main_kb():
    running = fb_get("settings/bot_running") or False
    return {"inline_keyboard":[
        [{"text":"🟢 Botni YOQISH" if not running else "🔴 Botni O'CHIRISH","callback_data":"toggle_bot"}],
        [{"text":"📋 Qoidalar","callback_data":"list_rules"},{"text":"➕ Qoida qo'shish","callback_data":"add_rule_start"}],
        [{"text":"📊 Statistika","callback_data":"stats"},{"text":"📝 Loglar","callback_data":"show_logs"}],
        [{"text":"⚙️ Sozlamalar","callback_data":"settings"},{"text":"👤 Akkaunt","callback_data":"account"}],
        [{"text":"🗑️ Loglarni tozalash","callback_data":"clear_logs"}]
    ]}

client=None; bot_running=False; ub_loop=None; ub_thread=None; add_state={}

async def run_userbot():
    global client, bot_running
    session = fb_get("settings/session") or ""
    client  = TelegramClient(StringSession(session), API_ID, API_HASH)

    @client.on(events.NewMessage(incoming=True))
    async def on_msg(event):
        if not bot_running or not event.is_private: return
        sender = await event.get_sender()
        blocked = fb_get("settings/blocked_users") or []
        if str(sender.id) in blocked or (getattr(sender,'username',None) and sender.username in blocked): return
        sname  = f"@{sender.username}" if getattr(sender,'username',None) else getattr(sender,'first_name','?')
        msg    = event.raw_text.strip()
        rules  = fb_get("rules") or {}
        matched = False

        for rid, rule in (rules.items() if isinstance(rules,dict) else []):
            if not rule.get('active',True): continue
            kw,rep,mt = rule.get('keyword','').lower(), rule.get('reply',''), rule.get('match_type','contains')
            ml = msg.lower()
            try:
                hit = (mt=='contains' and kw in ml) or (mt=='exact' and kw==ml.strip()) or \
                      (mt=='starts' and ml.startswith(kw)) or (mt=='ends' and ml.endswith(kw)) or \
                      (mt=='regex' and bool(re.search(kw,ml)))
            except: hit=False
            if hit and rep:
                await event.reply(rep); matched=True
                fb_push("logs",{"sender":sname,"sender_id":sender.id,"message":msg,"reply":rep,"keyword":kw,"time":datetime.now().isoformat()})
                fb_set("settings/total_replies",(fb_get("settings/total_replies") or 0)+1)
                tg(OWNER_ID,f"🔔 <b>Yangi xabar!</b>\n👤 <b>Kim:</b> {sname}\n💬 <b>Xabar:</b> {msg}\n🤖 <b>Javob:</b> {rep}\n🔑 <b>Kalit:</b> {kw}\n🕐 {datetime.now().strftime('%H:%M:%S')}")
                break

        if not matched:
            dr = fb_get("settings/default_reply")
            if dr:
                await event.reply(dr)
                fb_push("logs",{"sender":sname,"sender_id":sender.id,"message":msg,"reply":dr,"keyword":"default","time":datetime.now().isoformat()})
                tg(OWNER_ID,f"🔔 <b>Xabar (default):</b>\n👤 {sname}: {msg}\n🤖 {dr}")

    await client.start()
    me = await client.get_me()
    fb_set("settings/session",client.session.save())
    fb_set("settings/account",{"name":f"{me.first_name} {me.last_name or ''}".strip(),"username":me.username or "","phone":me.phone or "","id":me.id})
    await client.run_until_disconnected()

def _start_loop():
    global ub_loop
    ub_loop = asyncio.new_event_loop()
    asyncio.set_event_loop(ub_loop)
    ub_loop.run_until_complete(run_userbot())

@app.route('/')
def index(): return send_from_directory('static','index.html')

@app.route('/api/login', methods=['POST'])
def login():
    d = request.json or {}
    if d.get('username')=='ozodbek' and d.get('password')=='ozodbek1209':
        return jsonify({"ok":True})
    return jsonify({"ok":False,"msg":"Login yoki parol noto'g'ri"}),401

@app.route('/api/bot/start', methods=['POST'])
def start_bot():
    global bot_running, ub_thread
    bot_running=True; fb_set("settings/bot_running",True)
    if ub_thread is None or not ub_thread.is_alive():
        ub_thread=threading.Thread(target=_start_loop,daemon=True); ub_thread.start()
    return jsonify({"ok":True,"msg":"✅ Bot ishga tushdi!"})

@app.route('/api/bot/stop', methods=['POST'])
def stop_bot():
    global bot_running, client
    bot_running=False; fb_set("settings/bot_running",False)
    if client and ub_loop: asyncio.run_coroutine_threadsafe(client.disconnect(),ub_loop)
    return jsonify({"ok":True,"msg":"⛔ Bot to'xtatildi"})

@app.route('/api/bot/status')
def bot_status(): return jsonify({"running":fb_get("settings/bot_running") or False,"account":fb_get("settings/account") or {}})

@app.route('/api/rules')
def get_rules(): return jsonify({"rules":fb_get("rules") or {}})

@app.route('/api/rules', methods=['POST'])
def add_rule():
    d=request.json or {}
    if not d.get('keyword') or not d.get('reply'): return jsonify({"ok":False,"msg":"Kalit so'z va javob kerak!"}),400
    fb_push("rules",{"keyword":d['keyword'].strip(),"reply":d['reply'].strip(),"match_type":d.get('match_type','contains'),"active":True,"created":datetime.now().isoformat()})
    return jsonify({"ok":True,"msg":"✅ Qoida qo'shildi!"})

@app.route('/api/rules/<rid>', methods=['PUT'])
def edit_rule(rid):
    d=request.json or {}; r=fb_get(f"rules/{rid}")
    if not r: return jsonify({"ok":False}),404
    r.update({k:d[k] for k in ('keyword','reply','match_type') if k in d})
    fb_set(f"rules/{rid}",r); return jsonify({"ok":True,"msg":"✅ Qoida yangilandi!"})

@app.route('/api/rules/<rid>', methods=['DELETE'])
def del_rule(rid): fb_del(f"rules/{rid}"); return jsonify({"ok":True,"msg":"🗑️ Qoida o'chirildi"})

@app.route('/api/rules/<rid>/toggle', methods=['POST'])
def toggle_rule(rid):
    r=fb_get(f"rules/{rid}")
    if not r: return jsonify({"ok":False}),404
    r['active']=not r.get('active',True); fb_set(f"rules/{rid}",r)
    return jsonify({"ok":True,"active":r['active']})

@app.route('/api/settings')
def get_settings(): return jsonify(fb_get("settings") or {})

@app.route('/api/settings', methods=['POST'])
def save_settings():
    d=request.json or {}
    for k,v in d.items(): fb_set(f"settings/{k}",v)
    return jsonify({"ok":True,"msg":"✅ Sozlamalar saqlandi"})

@app.route('/api/logs')
def get_logs():
    logs=fb_get("logs") or {}
    lst=list(logs.values()) if isinstance(logs,dict) else []; lst.reverse()
    return jsonify({"logs":lst[:100]})

@app.route('/api/logs/clear', methods=['POST'])
def clear_logs(): fb_del("logs"); fb_set("settings/total_replies",0); return jsonify({"ok":True,"msg":"🗑️ Loglar tozalandi"})

@app.route('/api/stats')
def get_stats():
    rules=fb_get("rules") or {}; logs=fb_get("logs") or {}
    return jsonify({"rules_count":len(rules),"total_replies":fb_get("settings/total_replies") or 0,"logs_count":len(logs),"bot_running":fb_get("settings/bot_running") or False})

@app.route('/api/tg-webhook', methods=['POST'])
def tg_webhook():
    data=request.json or {}

    if 'callback_query' in data:
        cq=data['callback_query']; cid=cq['from']['id']; mid=cq['message']['message_id']; cb=cq.get('data','')
        tg_answer(cq['id'])

        if cb=='toggle_bot':
            running=fb_get("settings/bot_running") or False
            port=os.environ.get('PORT',5000)
            if not running: requests.post(f"http://localhost:{port}/api/bot/start"); tg_edit(cid,mid,"✅ <b>Bot ishga tushdi!</b>",main_kb())
            else: requests.post(f"http://localhost:{port}/api/bot/stop"); tg_edit(cid,mid,"⛔ <b>Bot to'xtatildi.</b>",main_kb())

        elif cb=='list_rules':
            rules=fb_get("rules") or {}
            txt="📋 <b>Barcha qoidalar:</b>\n\n" if rules else "📋 <b>Qoidalar yo'q.</b>"
            if rules:
                for i,(rid,r) in enumerate(rules.items(),1):
                    s="✅" if r.get('active',True) else "⛔"
                    txt+=f"{i}. {s} <code>{r.get('keyword','')}</code>\n   → {r.get('reply','')[:50]}\n\n"
            tg_edit(cid,mid,txt,{"inline_keyboard":[[{"text":"◀️ Menyu","callback_data":"back"},{"text":"➕ Qo'shish","callback_data":"add_rule_start"}]]})

        elif cb=='add_rule_start':
            add_state[cid]={'step':'keyword'}
            tg(cid,"➕ <b>Yangi qoida — 1/3</b>\n\nKalit so'zni yuboring:\n<i>(masalan: narx, salom, ish vaqti)</i>")

        elif cb=='stats':
            rules=fb_get("rules") or {}; total=fb_get("settings/total_replies") or 0
            logs=fb_get("logs") or {}; acct=fb_get("settings/account") or {}; run=fb_get("settings/bot_running") or False
            tg_edit(cid,mid,f"📊 <b>Statistika</b>\n\n{'🟢 Bot ishlamoqda' if run else '🔴 Bot to\'xtatilgan'}\n📌 Qoidalar: <b>{len(rules)}</b>\n✉️ Jami javoblar: <b>{total}</b>\n📝 Loglar: <b>{len(logs)}</b>\n👤 Akkaunt: <b>{acct.get('name','?')}</b>",
                    {"inline_keyboard":[[{"text":"◀️ Menyu","callback_data":"back"}]]})

        elif cb=='show_logs':
            logs=fb_get("logs") or {}; lst=list(logs.values())[-6:] if logs else []
            txt="📝 <b>So'nggi loglar:</b>\n\n" if lst else "📝 <b>Loglar bo'sh.</b>"
            for log in reversed(lst):
                t=log.get('time','')[:16].replace('T',' ')
                txt+=f"👤 <b>{log.get('sender','?')}</b>\n💬 {log.get('message','')[:40]}\n🤖 {log.get('reply','')[:40]}\n🕐 {t}\n\n"
            tg_edit(cid,mid,txt,{"inline_keyboard":[[{"text":"🗑️ Tozalash","callback_data":"clear_logs"},{"text":"◀️ Menyu","callback_data":"back"}]]})

        elif cb=='clear_logs':
            fb_del("logs"); fb_set("settings/total_replies",0)
            tg_edit(cid,mid,"🗑️ <b>Loglar tozalandi!</b>",main_kb())

        elif cb=='settings':
            dr=fb_get("settings/default_reply") or "Yo'q"
            tg_edit(cid,mid,f"⚙️ <b>Sozlamalar</b>\n\n📌 Default javob: <i>{dr}</i>\n\nO'zgartirish:\n<code>/setdefault Yangi javob</code>",
                    {"inline_keyboard":[[{"text":"◀️ Menyu","callback_data":"back"}]]})

        elif cb=='account':
            a=fb_get("settings/account") or {}
            tg_edit(cid,mid,f"👤 <b>Akkaunt</b>\n\nIsm: <b>{a.get('name','?')}</b>\nUsername: @{a.get('username','?')}\nTelefon: <code>{a.get('phone','?')}</code>\nID: <code>{a.get('id','?')}</code>",
                    {"inline_keyboard":[[{"text":"◀️ Menyu","callback_data":"back"}]]})

        elif cb.startswith('match_'):
            mt=cb[6:]; st=add_state.get(cid,{})
            if st.get('step')=='match':
                fb_push("rules",{"keyword":st['keyword'],"reply":st['reply'],"match_type":mt,"active":True,"created":datetime.now().isoformat()})
                del add_state[cid]
                tg(cid,f"✅ <b>Qoida saqlandi!</b>\n\nKalit: <code>{st['keyword']}</code>\nJavob: {st['reply']}\nTur: {mt}",
                   {"inline_keyboard":[[{"text":"📋 Qoidalar","callback_data":"list_rules"},{"text":"➕ Yana","callback_data":"add_rule_start"}],[{"text":"🏠 Menyu","callback_data":"back"}]]})

        elif cb=='back':
            run=fb_get("settings/bot_running") or False
            tg_edit(cid,mid,f"🤖 <b>AutoBot Pro</b>\n\n{'🟢 Bot ishlamoqda' if run else '🔴 Bot to\'xtatilgan'}\n\nNimani qilmoqchisiz?",main_kb())

        return jsonify({})

    if 'message' in data:
        msg=data['message']; text=msg.get('text',''); cid=msg['chat']['id']

        if cid in add_state:
            st=add_state[cid]
            if st['step']=='keyword':
                st['keyword']=text.strip(); st['step']='reply'
                tg(cid,f"✅ Kalit so'z: <code>{text}</code>\n\n➕ <b>Qoida — 2/3</b>\n\nJavob matnini yuboring:")
                return jsonify({})
            if st['step']=='reply':
                st['reply']=text.strip(); st['step']='match'
                kb={"inline_keyboard":[[{"text":"📌 Ichida (contains)","callback_data":"match_contains"}],[{"text":"🎯 Aniq (exact)","callback_data":"match_exact"}],[{"text":"▶️ Boshida (starts)","callback_data":"match_starts"}],[{"text":"◀️ Oxirida (ends)","callback_data":"match_ends"}],[{"text":"⚡ Regex","callback_data":"match_regex"}]]}
                tg(cid,"➕ <b>Qoida — 3/3</b>\n\nMoslik turini tanlang:",kb)
                return jsonify({})

        if text=='/start':
            fb_set("settings/owner_id",cid)
            tg(cid,f"🤖 <b>AutoBot Pro ga xush kelibsiz!</b>\n\nChat ID: <code>{cid}</code> saqlandi ✅\n\nMenyudan foydalaning:",main_kb())
        elif text.startswith('/setdefault '):
            val=text[12:].strip(); fb_set("settings/default_reply",val)
            tg(cid,f"✅ Default javob saqlandi:\n<i>{val}</i>",{"inline_keyboard":[[{"text":"🏠 Menyu","callback_data":"back"}]]})
        elif text in ('/panel','/menu'):
            tg(cid,"🤖 <b>AutoBot Pro Menyu</b>",main_kb())
        elif text=='/help':
            tg(cid,"📖 <b>Buyruqlar:</b>\n\n/start — Boshlash\n/panel — Menyu\n/setdefault <i>matn</i> — Default javob\n/help — Yordam",main_kb())

    return jsonify({})

@app.after_request
def cors(r):
    r.headers['Access-Control-Allow-Origin']='*'
    r.headers['Access-Control-Allow-Headers']='Content-Type'
    r.headers['Access-Control-Allow-Methods']='GET,POST,PUT,DELETE,OPTIONS'
    return r

@app.route('/api/<path:p>', methods=['OPTIONS'])
def opt(p): return '',204

if __name__=='__main__':
    port=int(os.environ.get('PORT',5000))
    app.run(host='0.0.0.0',port=port,debug=False)
