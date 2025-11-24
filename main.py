import time
import random
import json
import os
import re
import traceback
import asyncio
from asyncio import Task
from datetime import datetime
import signal
import sys
from typing import cast, Literal

# 🏗️ مكتبة Highrise الرسمية
from highrise import Highrise, BaseBot
from highrise.__main__ import main as highrise_main


# 📦 النماذج (Models)
from highrise.models import (
    User,
    Position,
    AnchorPosition,
    CurrencyItem,
    Item,
    SessionMetadata,
    GetMessagesRequest
)

# 🌐 WebApi للوصول إلى بيانات المستخدمين
try:
    from highrise.webapi import WebApi
except ImportError:
    print("⚠️ WebApi import failed, using mock implementation")
    class WebApi:
        async def get_users(self, username=None, limit=1):
            class MockUsers:
                def __init__(self):
                    self.users = []
            return MockUsers()

        async def get_user(self, user_id):
            class MockUser:
                def __init__(self):
                    self.user = type('obj', (object,), {
                        'username': '',
                        'display_name': '',
                        'bio': '',
                        'num_followers': 0,
                        'num_following': 0,
                        'num_friends': 0,
                        'country_code': '',
                        'joined_at': None,
                        'last_online_in': None,
                        'crew': None
                    })()
            return MockUser()

# Helper function لتحويل amount لـ gold_bar format
def amount_to_gold_bar(amount: int) -> Literal["gold_bar_1", "gold_bar_5", "gold_bar_10", "gold_bar_50", "gold_bar_100", "gold_bar_500", "gold_bar_1k", "gold_bar_5000", "gold_bar_10k"]:
    """تحويل رقم الذهب إلى الـ format المطلوب"""
    valid_amounts = [1, 5, 10, 50, 100, 500, 1000, 5000, 10000]
    if amount not in valid_amounts:
        # إيجاد أقرب قيمة صحيحة
        amount = min(valid_amounts, key=lambda x: abs(x - amount))
    
    amount_map = {
        1: "gold_bar_1",
        5: "gold_bar_5",
        10: "gold_bar_10",
        50: "gold_bar_50",
        100: "gold_bar_100",
        500: "gold_bar_500",
        1000: "gold_bar_1k",
        5000: "gold_bar_5000",
        10000: "gold_bar_10k"
    }
    return cast(Literal["gold_bar_1", "gold_bar_5", "gold_bar_10", "gold_bar_50", "gold_bar_100", "gold_bar_500", "gold_bar_1k", "gold_bar_5000", "gold_bar_10k"], amount_map[amount])


# 🌐 السيرفر الجانبي (لو عندك keep_alive)
from webserver import keep_alive

# ⏰ تتبع وقت تشغيل البوت
bot_start_time = datetime.now()
auto_tip_enabled = False
auto_tip_amount = 1
auto_tip_delay = 5

# 📞 قائمة المستخدمين الذين تواصلوا مع البوت
contact_list_file = "contact_list.json"
def load_contact_list():
    if os.path.exists(contact_list_file):
        with open(contact_list_file, "r", encoding="utf-8") as f:
            try:
                return set(json.load(f))
            except:
                return set()
    return set()

def save_contact_list(contacts):
    with open(contact_list_file, "w", encoding="utf-8") as f:
        json.dump(list(contacts), f, ensure_ascii=False, indent=2)

contact_list = load_contact_list()
















OUTFITS_FILE = "outfits.json"

def load_all_outfits():
    if os.path.exists(OUTFITS_FILE):
        with open(OUTFITS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_all_outfits(data):
    with open(OUTFITS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def save_named_outfit(username, outfit):
    data = load_all_outfits()
    data[username.lower()] = [
        {"id": item.id, "type": item.type, "amount": getattr(item, "amount", 1)}
        for item in outfit
    ]
    save_all_outfits(data)






def save_bot_position(position: dict):
    with open("bot_position.json", "w", encoding="utf-8") as f:
        json.dump(position, f)

def load_bot_position():
    if os.path.exists("bot_position.json"):
        with open("bot_position.json", "r", encoding="utf-8") as f:
            return json.load(f)
    return None


    

# ⬅️ فوق في الكود (global variable)
allowed_vip_users = ["q.xx"]  # صاحب البوت الأساسي

def save_allowed_vip_users():
    with open("allowed_vip_users.json", "w", encoding="utf-8") as f:
        json.dump(allowed_vip_users, f)

def load_allowed_vip_users():
    global allowed_vip_users
    try:
        with open("allowed_vip_users.json", "r", encoding="utf-8") as f:
            allowed_vip_users = json.load(f)
    except:
        allowed_vip_users = ["q.xx"]



# 📌 ملف نخزن فيه المستخدمين المسموح لهم
ALLOWED_SWMS_FILE = "allowed_swms.json"

# نحاول نقرأ الملف لو موجود
if os.path.exists(ALLOWED_SWMS_FILE):
    with open(ALLOWED_SWMS_FILE, "r") as f:
        allowed_addswm_users = json.load(f)
        if not isinstance(allowed_addswm_users, list):  # 👈 حماية
            allowed_addswm_users = ["q.xx"]
else:
    allowed_addswm_users = ["q.xx"]



# 🛠️ دوال الحفظ
def save_allowed_swms():
    with open(ALLOWED_SWMS_FILE, "w") as f:
        json.dump(allowed_addswm_users, f, indent=4)




special_welcomes = {}
def load_custom_welcomes():
    try:
        with open("special_welcomes.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_custom_welcomes():
    with open("special_welcomes.json", "w", encoding="utf-8") as f:
        json.dump(special_welcomes, f, ensure_ascii=False, indent=2)


room_commands_file = "room_commands.json"
room_commands = {}
def load_room_commands():
    global room_commands
    if os.path.exists(room_commands_file):
        with open(room_commands_file, "r", encoding="utf-8") as f:
            try:
                room_commands = json.load(f)
            except json.JSONDecodeError:
                room_commands = {}

def save_room_commands():
    with open(room_commands_file, "w", encoding="utf-8") as f:
        json.dump(room_commands, f, ensure_ascii=False, indent=2)


banned_users = {}  # لتخزين المستخدمين المحظورين
def save_banned_users():
    with open("banned_users.json", "w", encoding="utf-8") as f:
        json.dump(banned_users, f)
def load_banned_users():
    global banned_users
    try:
        with open("banned_users.json", "r", encoding="utf-8") as f:
            banned_users = json.load(f)
    except FileNotFoundError:
        banned_users = {}

# 👑 نظام المالكين (أعلى من الأدمنز)
owners = set()

def is_owner(username):
    return username.lower() in owners

def load_owners():
    global owners
    if os.path.exists("owners.json"):
        with open("owners.json", "r", encoding="utf-8") as f:
            try:
                data = json.load(f)

                if isinstance(data, list):
                    owners = set(o.lower().lstrip("@") for o in data)

                elif isinstance(data, dict):
                    # لو لقيت الملف {} أو أي شيء غلط
                    owners = {"q.xx"}

                else:
                    owners = {"q.xx"}

            except:
                owners = {"q.xx"}
    else:
        owners = {"q.xx"}

    # التأكد من وجود المالك الأساسي
    owners.add("q.xx")
    save_owners()
    return owners


def save_owners():
    with open("owners.json", "w", encoding="utf-8") as f:
        json.dump(list(owners), f, ensure_ascii=False, indent=2)


vip_users = set()

def load_vip_users():
    global vip_users
    if os.path.exists("vip_users.json"):
        with open("vip_users.json", "r", encoding="utf-8") as f:
            try:
                vip_users.update(json.load(f))
            except json.JSONDecodeError:
                vip_users.clear()

def save_vip_users():
    with open("vip_users.json", "w", encoding="utf-8") as f:
        json.dump(list(vip_users), f, ensure_ascii=False)

# تحميل الترحيبات من الملف
special_welcomes = load_custom_welcomes()

# 🔧 تعريف دالة التحويل
def migrate_old_welcomes():
    updated = False
    for username, data in special_welcomes.items():
        if isinstance(data, str):
            special_welcomes[username] = {
                "welcome": data,
                "added_by": "q.xx"  # ← غيرها لو تحب
            }
            updated = True
    if updated:
        save_custom_welcomes()
        print("✅ تم تحويل الترحيبات القديمة.")

migrate_old_welcomes()

def split_message(text, max_length=200):
    lines = text.split('\n')
    chunks = []
    current = ""

    for line in lines:
        if len(current) + len(line) + 1 > max_length:
            chunks.append(current)
            current = line
        else:
            current += ("\n" if current else "") + line

    if current:
        chunks.append(current)

    return chunks






# ✅ قائمة الرقصات: (الاسم، المعرف داخل اللعبة، المدة بالثواني)
emote_list: list[tuple[str, str, float]] = [
        ('1', 'idle_layingdown2', 12),
        ('2', 'dance-macarena', 10),
        ('3', 'dance-blackpink', 14),
        ('4', 'dance-breakdance', 13),
        ('5', 'dance-handsup', 9),
        ('6', 'dance-aerobics', 12),
        ('7', 'emote-robot', 9),
        ('8', 'emote-hello', 5),
        ("9", "idleingdown", 4.5),
        ("10", "idle-sleep", 22.620446),
        ("11", "idle-sad", 24.377214),
        ("12", "idle-posh", 21.851256),
        ("13", "idle-loop-tired", 21.95900),
        ("14", "idle-loop-tapdance", 6.261593),
        ("15", "idle-loop-shy", 16.47449),
        ("16", "idle-loop-sad", 6.052999),
        ("17", "idle-loop-happy", 18.798322),
        ("18", "idle-loop-annoyed", 17.058522),
        ("19", "idle-loop-aerobics", 8.507535),
        ("20", "idle-lookup", 22.339865),
        ("21", "idle-hero", 21.877099),
        ("22", "idle-floorsleeping2", 4.5),
        ("23", "idle-floorsleeping", 4.5),
        ("24", "idle-dance-swinging", 13.198551),
        ("25", "idle-dance-headbobbing", 25.367458),
        ("26", "idle-angry", 25.427848),
        ("27", "emote-wings", 13.134487),
        ("28", "emote-think", 3.691104),
        ("29", "emote-theatrical", 8.591869),
        ("30", "emote-tapdance", 11.057294),
        ("31", "emote-superrun", 6.273226),
        ("32", "emote-superpunch", 3.751054),
        ("33", "emote-sumo", 10.868834),
        ("32", "emote-suckthumb", 4.185944),
        ("33", "emote-splitsdrop", 4.46931),
        ("34", "emote-secrethandshake", 3.879024),
        ("35", "emote-ropepull", 8.769656),
        ("36", "emote-roll", 3.560517),
        ("37", "emote-rofl", 6.314731),
        ("38", "emote-robot", 7.607362),
        ("39", "emote-rainbow", 2.813373),
        ("40", "emote-proposing", 4.27888),
        ("41", "emote-peekaboo", 3.629867),
        ("42", "emote-panic", 2.850966),
        ("43", "emote-ninjarun", 4.754721),
        ("45", "emote-nightfever", 5.488424),
        ("46", "emote-monster_fail", 4.632708),
        ("47", "emote-levelup", 6.0545),
        ("48", "emote-laughing2", 5.056641),
        ("49", "emote-jumpb", 3.584234),
        ("50", "emote-jetpack", 16.759457),
        ("51", "emote-hugyourself", 4.992751),
        ("52", "emote-hero", 4.996096),
        ("53", "emote-headball", 10.073119),
        ("54", "emote-harlemshake", 13.55859),
        ("55", "emote-happy", 3.483462),
        ("56", "emote-handstand", 4.015678),
        ("57", "emote-graceful", 3.7498),
        ("58", "emote-gordonshuffle", 8.052307),
        ("200", "emote-ghost-idle", 2.5),
        ("جوست", "emote-ghost-idle", 2.5),
        ("60", "emote-gangnam", 7.275486),
        ("61", "emote-frollicking", 3.700665),
        ("62", "emote-fainting", 18.423499),
        ("63", "emote-fail2", 6.475972),
        ("64", "emote-fail1", 5.617942),
        ("65", "emote-exasperated", 2.367483),
        ("66", "emote-elbowbump", 3.799768),
        ("67", "emote-disco", 5.366973),
        ("68", "emote-disappear", 6.195985),
        ("69", "emote-deathdrop", 3.762728),
        ("71", "emote-death", 6.615967),
        ("72", "emote-dab", 2.717871),
        ("73", "emote-cold", 3.664348),
        ("74", "emote-bunnyhop", 12.380685),
        ("75", "emote-boo", 4.501502),
        ("76", "emote-baseball", 7.254841),
        ("77", "emote-apart", 4.809542),
        ("78", "emoji-there", 2.059095),
        ("79", "emoji-sneeze", 2.996694),
        ("80", "emoji-smirking", 4.823158),
        ("81", "emoji-sick", 5.070367),
        ("82", "emoji-scared", 3.008487),
        ("83", "emoji-punch", 1.755783),
        ("84", "emoji-pray", 4.503179),
        ("85", "emoji-poop", 4.795735),
        ("86", "emoji-naughty", 4.277602),
        ("87", "emoji-mind-blown", 2.397167),
        ("88", "emoji-lying", 6.313748),
        ("89", "emoji-halo", 5.837754),
        ("90", "emoji-hadoken", 2.723709),
        ("91", "emoji-give-up", 5.407888),
        ("92", "emoji-dizzy", 4.053049),
        ("93", "emoji-clapping", 2.161757),
        ("94", "emoji-arrogance", 6.869441),
        ("95", "dance-voguehands", 9.150634),
        ("97", "dance-smoothwalk", 6.690023),
        ("98", "dance-singleladies", 21.191372),
        ("99", "dance-robotic", 17.814959),
        ("100", "dance-orangejustice", 6.475263),
        ("101", "dance-metal", 15.076377),
        ("102", "dance-martial-artist", 13.284405),
        ("103", "dance-handsup", 22.283413),
        ("104", "dance-floss", 21.329661),
        ("105", "dance-duckwalk", 11.748784),
        ("106", "dance-breakdance", 17.623849),
        ("107", "dance-aerobics", 8.796402),
        ("108", "emote-attention", 4.401206),
        ("109", "emoji-ghost", 3.472759),
        ("110", "emote-heartshape", 6.232394),
        ("111", "emote-hug", 3.503262),
        ("112", "emote-lagughing", 1.125537),
        ("113", "emoji-eyeroll", 3.020264),
        ("114", "emote-embarrassed", 7.414283),
        ("115", "dance-sexy", 12.30883),
        ("116", "emote-puppet", 16.325823),
        ("117", "idle-fighter", 17.19123),
        ("118", "emote-zombierun", 9.182984),
        ("119", "emote-frustrated", 5.584622),
        ("120", "sit-relaxed", 29.889858),
        ("121", "sit-open", 2.3),
        ("ريست ", "sit-open", 2.3),
        ("122", "emote-stargaze", 1.127464),
        ("123", "emote-slap", 2.724945),
        ("124", "emote-kawaiigogo", 10),
        ("125", "idle-dance-tiktok7", 12.956484),
        ("126", "emote-shrink", 8.738784),
        ("128", "emote-exasperatedb", 2.722748),
        ("129", "emote-hearteyes", 4.034386),
        ("130", "emote-heartfingers", 4.001974),
        ("131", "emote-trampoline", 15.665778),
        ("132", "emote-howl", 4.584849),
        ("133", "idle-howl", 4.584849),
        ("134", "dle-space", 4.584849),
        ("135", "dance-popularvibe", 4.584849),
        ("136", "dance-twerk", 4.584849),
        ("138", "dance-martial-artist", 4.584849),
        ("139", "emote-kissing", 5.589569),
        ("140", "dance-cheerleader", 15.556789),
        ("141", "dance-fruity", 15.556789),
        ("142", "dance-twist", 8.506239),
        ("143", "dance-pinguin", 4.803885),
        ("144", "dance-jinglebell", 6.816367),
        ("145", "dance-creepypuppet", 12.050678),
        ("146", "dance-cutey", 6.281996),
        ("147", "dance-weird", 8.869744),
        ("148", "dance-bollywood", 7.301857),
        ("149", "dance-russian", 11.299478),
        ("150", "dance-anime", 7.948141),
        ("151", "dance-tiktok8", 9.504799),
        ("152", "dance-tiktok9", 8.939271),
        ("153", "dance-tiktok10", 6.969185),
        ("154", "idle-enthusiastic", 24.233721),
        ("155", "idle-toilet", 29.966889),
        ("156", "idle-model", 27.418991),
        ("157", "idle-uwu", 20.801859),
        ("158", "idle-wild", 23.269731),
        ("159", "idle-nervous", 12.690867),
        ("160", "emoji-celebrating", 3.504823),
        ("161", "emoji-bow", 2.950967),
        ("162", "emoji-curtsy", 2.936054),
        ("163", "emoji-snowangel", 6.032831),
        ("164", "emoji-snowball", 2.067924),
        ("165", "emoji-astronaut", 8.490897),
        ("166", "emote-energyball", 3.759896),
        ("167", "emote-maniac", 4.277476),
        ("168", "emote-headblowup", 4.929994),
        ("169", "emote-astronaut", 8.490897),
        ("170", "emote-snake", 11.053478),
        ("171", "emote-frog", 9.766589),
        ("172", "emote-superpose", 4.461941),
        ("173", "emote-cute", 4.795735),
        ("174", "sit-idle-cute", 29.999924),
        ("175", "sit-idle-enthusiastic", 29.999924),
    ]






class MyBot(BaseBot):
    

    def save_teleports(self):
        try:
            with open(self.teleport_file, "w") as f:
                json.dump({
                    role: {
                        "x": pos.x,
                        "y": pos.y,
                        "z": pos.z,
                        "facing": pos.facing
                    } for role, pos in self.teleport_roles.items()
                }, f)
        except Exception as e:
            print("Error saving teleport positions:", e)

    def load_teleports(self):
        if not os.path.exists(self.teleport_file):
            return
        try:
            with open(self.teleport_file, "r") as f:
                data = json.load(f)
                from highrise.models import Position
                self.teleport_roles = {
                    role: Position(**pos) for role, pos in data.items()
                }
        except Exception as e:
            print("Error loading teleport positions:", e)



    
    
    def __init__(self):
        
      

        # 📌 متغير اللغة الافتراضي

        # 📋 الترحيبات العربية
        self.welcomes_ar = [
            "خش يبن قلبي {user} 😍",
            "يخربيت جمالك دوبتني {user} 🤤❤️",
            "ابتعد 100 متر جميلنا وصل {user} 🙈🤚",
            "اللي جاب الحلاويات هنا {user} 🌚",
            "هتعمي من جمالك نورتنا {user} 🙆🔥",
            "المز دخل الروم ولعها {user} 🔥❤️",
            "اررحب دخل الصاروخ {user} 💋",
            "صلي على النبي {user} ❤️",
        ]

        # 📋 الترحيبات الإنجليزية
        self.welcomes_en = [
            "Welcome in, my favorite {user}! 😍",
            "Damn, you're too good-looking {user} 🤤❤️",
            "Warning! Beauty overload detected — {user} just arrived 🙈🤚",
            "The sweets have arrived — it’s {user}! 🌚",
            "You’re blinding us with that beauty, {user}! 🙆🔥",
            "The legend just entered the room — {user}! 🔥❤️",
            "Make way! The rocket {user} has landed 💋",
            "Bless us with your presence, {user}! ❤️",
        ]

        # ⚙️ تحميل الإعدادات والبيانات
        self.load_settings()
        self.owner_username = "q.xx"  # ← غيرها لاسمك
        self.saved_position = None
        self.teleport_roles = {}
        self.teleport_file = "teleports.json"

        self.load_teleports()
        load_room_commands()
        load_banned_users()  # تحميل قائمة المحظورين عند بداية التشغيل
        self.autotip_task = None
        self.spam_task = None  # 📢 متغير لتتبع مهمة السبام
        self.is_spamming = False  # 📢 حالة السبام
        self.follow_task = None  # 📍 متغير لتتبع مهمة التتبع
        self.is_following = False  # 📍 حالة التتبع
        self.follow_target = None  # 📍 الشخص المستهدف للتتبع
        load_vip_users()
        self.position_tasks = {}
        self.haricler = set()
        self.saved_position = load_bot_position()
        self.last_ping_time = None  # ⏱️ لتتبع آخر اتصال
        self.heartbeat_task = None  # ❤️ مهمة نبضات القلب للحفاظ على الاتصال
        
        # 🛡️ Rate limiting لحماية من الانقطاع في الغرف المزدحمة
        self.last_room_users_check = None
        self.room_users_cache = None
        self.room_users_cache_duration = 2.0  # ثانيتين cache
        
        # 👮 إدارة المشرفين
        self.admins = []
        self.filename = "admins.json"
        self.load_admins()

        # 💰 إعداد صلاحيات الأوتو تيب
        self.auto_tip_enabled = False
        
        # 🌐 تهيئة WebApi
        try:
            self.webapi = WebApi()
            print("✅ WebApi initialized successfully")
        except Exception as e:
            print(f"⚠️ WebApi initialization failed: {e}")
            self.webapi = WebApi()  # استخدام الكلاس البديل
        
        # 👑 تحميل المالكين
        global owners
        owners = load_owners()
        print(f"👑 Loaded owners: {owners}")


        # 🗂️ تحميل المشرفين من ملف
    def load_admins(self):
            if os.path.exists(self.filename):
                with open(self.filename, "r") as f:
                    try:
                        data = json.load(f)
                        if isinstance(data, list):
                            self.admins = data
                        else:
                            self.admins = []
                    except:
                        self.admins = []
            else:
                self.admins = []
            print(f"📂 Loaded admins: {self.admins}")  # Debug


    def save_admins(self):
            with open(self.filename, "w") as f:
                json.dump(self.admins, f, indent=4)
            print(f"💾 Saved admins: {self.admins} → {os.path.abspath(self.filename)}")  # Debug


        # ⚙️ تحميل الإعدادات العامة
    def load_settings(self):
            try:
                path = os.path.join(os.getcwd(), "settings.json")

                if os.path.exists(path):
                    with open(path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    self.welcome_lang = data.get("welcome_lang", "ar")
                    print(f"📂 تم تحميل الإعدادات - اللغة الحالية: {self.welcome_lang}")
                else:
                    self.welcome_lang = "ar"
                    self.save_settings()
                    print("⚙️ تم إنشاء ملف إعدادات جديد باللغة العربية 🇪🇬")

            except Exception as e:
                print(f"⚠️ خطأ أثناء تحميل الإعدادات: {e}")
                self.welcome_lang = "ar"


    def save_settings(self):
            try:
                data = {"welcome_lang": getattr(self, "welcome_lang", "ar")}
                with open("settings.json", "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=4)
                print(f"💾 تم حفظ الإعدادات بنجاح - اللغة: {self.welcome_lang}")
            except Exception as e:
                print(f"⚠️ خطأ أثناء حفظ الإعدادات: {e}")


        # 💰 تحميل قائمة المستخدمين المسموح ليهم بالأوتو تيب
    def load_allowed_users(self):
            if os.path.exists(self.file_path):
                try:
                    with open(self.file_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        if isinstance(data, list):
                            return set(data)
                except Exception as e:
                    print(f"⚠️ خطأ في قراءة الملف: {e}")
            # 👑 افتراضي: صاحب البوت فقط
            return {"q.xx"}


        # 💾 حفظ الصلاحيات في الملف
    def save_allowed_users(self):
            try:
                with open(self.file_path, "w", encoding="utf-8") as f:
                    json.dump(list(self.allowed_autotip_users), f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"⚠️ خطأ في حفظ الملف: {e}")

        
      
        
    def is_owner(self, user):
        return user.username.lower() in owners
    
    # ✅ دالة التحقق من صلاحيات المستخدم (تلقائي + دعم WebAPI)
    async def is_user_allowed(self, user: User):
        try:
            # 👑 أولًا: لو هو من المالكين
            if self.is_owner(user):
                return True
            
            # 👑 ثانياً: لو هو المالك المسجل للروم
            if hasattr(self, "room_owner") and self.room_owner:
                if user.username.lower() == self.room_owner.lower():
                    return True

            # 👮‍♂️ ثالثاً: لو هو من الأدمنز المخزنين
            if user.username.lower() in [a.lower() for a in getattr(self, "admins", [])]:
                return True

            # 🧰 رابعاً: تحقق مباشر من صلاحياته بالغرفة (مشرف أو كوهوست أو هوست)
            try:
                privilege = await self.highrise.get_room_privilege(user.id)
                if privilege and (
                    getattr(privilege, "moderator", False)
                    or getattr(privilege, "co_host", False)
                    or getattr(privilege, "host", False)
                ):
                    return True
            except:
                pass

            return False

        except Exception as e:
            print(f"⚠️ خطأ أثناء التحقق من صلاحيات {user.username}: {e}")
            return False


    # 🧩 دالة: تحديث المشرفين تلقائيًا عند دخول البوت للروم
    async def update_room_admins(self):
        try:
            users_data_response = await self.highrise.get_room_users()
            users_data = users_data_response.content
            self.admins = []

            for user, _ in users_data:
                try:
                    privilege = await self.highrise.get_room_privilege(user.id)
                    if privilege and (
                        getattr(privilege, "moderator", False)
                        or getattr(privilege, "co_host", False)
                        or getattr(privilege, "host", False)
                    ):
                        self.admins.append(user.username)
                except:
                    continue

            print(f"👑 تم اكتشاف {len(self.admins)} مشرف في الروم: {self.admins}")

            # 💬 إرسال إشعار داخل الروم
            if len(self.admins) > 0:
                admins_list = ", ".join([f"@{a}" for a in self.admins])
                 
            else:
                await self.highrise.chat("ℹ️ لا يوجد مشرفين في هذه الغرفة حالياً.")

        except Exception as e:
            print(f"⚠️ فشل في تحديث قائمة المشرفين: {e}")






  




    


    
    
    
    
    
   

    
    
    
    
    
    async def get_bot_gold(self):
        try:
            inventory_response = await self.highrise.get_inventory()
            gold = 0
            for item in inventory_response.content:
                if "gold_bar_" in item.type:
                    amount = int(item.type.replace("gold_bar_", ""))
                    gold += amount * item.count
            return gold
        except:
            return 0

   
    async def auto_tip_loop(self):
        global auto_tip_enabled, auto_tip_amount, auto_tip_delay  # ← لازم يكون في الأول

        while auto_tip_enabled:
            try:
                await self.highrise.tip_user(self.user_id, amount_to_gold_bar(auto_tip_amount))
            except:
                pass

            await asyncio.sleep(auto_tip_delay)


    
    
    async def add_owner(self, name, requester):
        global owners
        clean = name.lower().lstrip("@")

        if clean in owners:
            await self.highrise.chat(f"ℹ️ @{clean} مسجل بالفعل كمالك.")
            return

        owners.add(clean)
        save_owners()   # ← لازم
        await self.highrise.chat(f"👑 تمت إضافة @{clean} إلى قائمة المالكين بواسطة @{requester.username}.")


    async def remove_owner(self, name, requester):
        global owners
        clean = name.lower().lstrip("@")

        if clean not in owners:
            await self.highrise.chat(f"ℹ️ @{clean} غير موجود في قائمة المالكين.")
            return

        owners.remove(clean)
        save_owners()   # ← لازم
        await self.highrise.chat(f"❌ تمت إزالة @{clean} من المالكين بواسطة @{requester.username}.")


    
       
    

    
    
    
    

    

    
    
    
    
    
    async def add_admin(self, username, user):
        if username not in self.admins:
            self.admins.append(username)
            self.save_admins()
            await self.highrise.chat(f"✅ تم إضافة {username} كأدمن")
        else:
            await self.highrise.chat(f"❌ {username} هو بالفعل أدمن")

    async def remove_admin(self, username, user):
        if username in self.admins:
            self.admins.remove(username)
            self.save_admins()
            await self.highrise.chat(f"❌ تم إزالة {username} من الأدمن")
        else:
            await self.highrise.chat(f"❌ {username} مش موجود كأدمن")
    


        
   
        

    
        

        

               
    
   
    

       


        
        
   

    async def switch_users(self, user, target_username):
        room_users_response = await self.highrise.get_room_users()
        room_users = room_users_response.content

        user_pos = None
        target_user = None
        target_pos = None

        for u, pos in room_users:
            if u.id == user.id:
                user_pos = pos
            elif u.username.lower() == target_username.lower():
                target_user = u
                target_pos = pos

        if not target_user or not user_pos or not target_pos:
            await self.highrise.send_whisper(user.id, "❌ لم يتم العثور على أحد المستخدمين أو مواقعهما.")
            return

        try:
            if isinstance(target_pos, Position):
                await self.highrise.teleport(user.id, target_pos)
            if isinstance(user_pos, Position):
                await self.highrise.teleport(target_user.id, user_pos)
            await self.highrise.send_whisper(user.id, f"🔄 تم تبديلك مع @{target_user.username}.")
            await self.highrise.send_whisper(target_user.id, f"🔄 تم تبديلك مع @{user.username}.")
        except Exception as e:
            await self.highrise.send_whisper(user.id, f"❌ فشل التبديل: {str(e)}")
            print(f"Switch users error: {e}")

    async def get_user_by_username(self, highrise, username: str):
        room_users_response = await highrise.get_room_users()
        for user_obj, _ in room_users_response.content:
            if user_obj.username.lower() == username.lower():
                return user_obj
        return None

    # دالة لمساعدة البوت في إرسال تفاعل معين لكل المستخدمين بالغرفة
    async def react_all(self, command: str, count: int):
        room_users_response = await self.highrise.get_room_users()
        for user_obj, _ in room_users_response.content:
            if user_obj.id == self.my_user_id:
                continue  # تجاهل البوت نفسه
            try:
                for _ in range(count):
                    await self.highrise.react(cast(Literal["clap", "heart", "thumbs", "wave", "wink"], command), user_obj.id)
                    await asyncio.sleep(0.1)
            except Exception as e:
                print(f"⚠️ فشل إرسال {command} إلى {user_obj.username}: {e}")


    async def reset_target_position(self, target_user, fixed_position):
        try:
            while True:
                try:
                    await self.highrise.teleport(target_user.id, fixed_position)
                except Exception as e:
                    print(f"Reset position error: {e}")
                await asyncio.sleep(1.2)  # ← كل ثانية يرجّعه مكانه
        except asyncio.CancelledError:
            pass

    async def get_room_users_cached(self):
        """🛡️ الحصول على مستخدمي الغرفة مع caching لتقليل الضغط على API"""
        import time
        current_time = time.time()
        
        if (self.room_users_cache is not None and 
            self.last_room_users_check is not None and 
            (current_time - self.last_room_users_check) < self.room_users_cache_duration):
            return self.room_users_cache
        
        try:
            room_users_response = await self.highrise.get_room_users()
            self.room_users_cache = room_users_response
            self.last_room_users_check = current_time
            return room_users_response
        except Exception as e:
            print(f"⚠️ خطأ في get_room_users_cached: {e}")
            if self.room_users_cache is not None:
                print("📦 استخدام cache قديم بسبب الخطأ")
                return self.room_users_cache
            raise
    
    async def teleport_to_user(self, requester: User, target_username: str):
        room_users_response = await self.get_room_users_cached()
        room_users = room_users_response.content
        target_user = next((u for u, _ in room_users if u.username.lower() == target_username), None)

        if not target_user:
            await self.highrise.send_whisper(requester.id, f"❌ @{target_username} مش موجود في الروم.")
            return

        target_pos = next((pos for u, pos in room_users if u.username.lower() == target_username and isinstance(pos, Position)), None)

        if not target_pos:
            await self.highrise.send_whisper(requester.id, "❌ لا يمكن تحديد موقع المستخدم (ربما واقف على أنكر أو كرسي).")
            return

        # تحويل إلى Position صريح
        pos = Position(
            x=target_pos.x,
            y=target_pos.y,
            z=target_pos.z,
            facing=target_pos.facing
        )

        try:
            await self.highrise.teleport(requester.id, pos)
            await self.highrise.send_whisper(requester.id, f"✅ تم نقلك إلى @{target_username}.")
        except Exception as e:
            await self.highrise.send_whisper(requester.id, f"❌ فشل النقل: {str(e)}")
            print(f"Teleport to user error: {e}")

   
    async def teleport_user_next_to(self, target_user_id: str, reference_user: User):
        room_users_response = await self.get_room_users_cached()
        room_users = room_users_response.content
        reference_pos = None

        for u, pos in room_users:
            if u.id == reference_user.id:
                reference_pos = pos
                break

        if not reference_pos:
            await self.highrise.send_whisper(reference_user.id, "❌ لم يتم العثور على موقعك.")
            return

        # تعديل الموقع لتفادي التراكب
        if isinstance(reference_pos, Position):
            new_pos = Position(
                x=reference_pos.x + 1,
                y=reference_pos.y,
                z=reference_pos.z,
                facing=reference_pos.facing
            )
        else:
            return

        new_pos_dict = Position(
            x=new_pos.x,
            y=new_pos.y,
            z=new_pos.z,
            facing=new_pos.facing
        )

        try:
            await self.highrise.teleport(target_user_id, new_pos)
        except Exception as e:
            print(f"Teleport user next to error: {e}")
    
    async def heartbeat_loop(self):
        """❤️ Enhanced Passive heartbeat مع حماية من الانقطاع
        
        نظام heartbeat محسّن لمنع انقطاع البوت في الغرف المزدحمة:
        - لا يقوم بـ API calls ثقيلة
        - يتكيف مع حجم الغرفة
        - يتعامل مع الأخطاء بذكاء
        """
        try:
            retry_count = 0
            max_retries = 3
            
            while True:
                try:
                    # Passive heartbeat - just sleep and log
                    await asyncio.sleep(300)  # كل 5 دقائق
                    print(f"💓 Heartbeat: Bot alive at {datetime.now().strftime('%H:%M:%S')}")
                    retry_count = 0
                    
                except asyncio.CancelledError:
                    print("🛑 Heartbeat task cancelled")
                    raise
                except Exception as e:
                    retry_count += 1
                    print(f"⚠️ Heartbeat error (attempt {retry_count}/{max_retries}): {e}")
                    
                    if retry_count >= max_retries:
                        print("❌ Heartbeat failed too many times, but continuing...")
                        retry_count = 0
                    
                    await asyncio.sleep(10)
                    
        except asyncio.CancelledError:
            print("🛑 Heartbeat task cancelled")
        except Exception as e:
            print(f"⚠️ Heartbeat loop fatal error: {e}")
            # Continue silently - never crash the bot

    async def continuous_dance_loop(self):
        """رقصة تلقائية مستمرة بدون توقف - البوت يرقص طول الوقت"""
        dance_count = 0
        try:
            while True:
                try:
                    emote_id, emote_name, duration = random.choice(emote_list)
                    await self.highrise.send_emote(emote_name)
                    dance_count += 1
                    print(f"🎭 رقصة #{dance_count}: {emote_name} ({duration}ث)")
                    await asyncio.sleep(float(duration) + 0.5)
                except asyncio.CancelledError:
                    print("🛑 توقفت الرقصة المستمرة")
                    break
                except Exception as e:
                    print(f"⚠️ خطأ في الرقصة: {e}")
                    await asyncio.sleep(2)
        except Exception as e:
            print(f"❌ خطأ في حلقة الرقصة المستمرة: {e}")

    async def on_start(self, session_metadata: SessionMetadata) -> None:
        self.my_user_id = session_metadata.user_id
       
        

        # نجيب اسم البوت من قائمة المستخدمين في الروم
        try:
            room_users_response = await self.highrise.get_room_users()
            for u, _ in room_users_response.content:
                if u.id == self.my_user_id:
                    self.bot_username = u.username.lower()
                    break
        except Exception as e:
            print(f"⚠️ خطأ في جلب اسم البوت: {e}")
            self.bot_username = "bot"

        print(f"✅ تم الاتصال بالغرفة بنجاح. UserID: {self.my_user_id}")
        await self.highrise.chat("✅ البوت بدأ التشغيل وسيبدأ الرقص الآن! 🎭")
        
        # 🎭 بدء الرقصة التلقائية المستمرة (بدون توقف)
        try:
            self.dance_task = asyncio.create_task(self.continuous_dance_loop())
            print(f"🎉 تم بدء حلقة الرقصة المستمرة!")
        except Exception as e:
            print(f"⚠️ فشل في بدء الرقصة المستمرة: {e}")
        
        # ❤️ تشغيل نبضات القلب للحفاظ على الاتصال (بشكل آمن)
        try:
            if self.heartbeat_task:
                self.heartbeat_task.cancel()
                await asyncio.sleep(0.1)  # انتظار صغير للإلغاء
        except:
            pass
        
        self.heartbeat_task = asyncio.create_task(self.heartbeat_loop())
        print("💓 Heartbeat task started")
        
        # تشغيل auto_tip بشكل آمن
        try:
            asyncio.create_task(self.auto_tip_loop())
        except Exception as e:
            print(f"⚠️ خطأ في auto_tip_loop: {e}")




       



   

    

   

    
        

    





    








    

    


    


    


   

        




    


   


    async def on_user_join(self, user: User, position: Position | AnchorPosition):
        # 🔹 اختار رقصة عشوائية من القائمة
        emote_id, emote_name, duration = random.choice(emote_list)
        try:
            await self.highrise.send_emote(emote_name, user.id)
        except Exception as e:
            print(f"⚠️ فشل في تشغيل الرقصة {emote_name}: {e}")

        # 🔹 تحقق من الترحيب الخاص أولًا
        username = user.username.lower()
        if username in special_welcomes:
            welcome = special_welcomes[username]["welcome"]

        else:
            # 🔹 الترحيبات بالعربية
            welcomes_ar = [
                "خش يبن قلبي {user} 😍",
                "يخربيت جمالك دوبتني {user} 🤤❤️",
                "ابتعد 100 متر جميلنا وصل {user} 🙈🤚",
                "اللي جاب الحلاويات هنا {user} 🌚",
                "هتعمي من جمالك نورتنا {user} 🙆🔥",
                "المز دخل الروم ولعها {user} 🔥❤️",
                "اررحب دخل الصاروخ {user} 💋",
                "صلي على النبي {user} ❤️",
            ]

            # 🔹 الترحيبات بالإنجليزية
            welcomes_en = [
                "Welcome in, my favorite {user}! 😍",
                "Damn, you're too good-looking {user} 🤤❤️",
                "Warning! Beauty overload detected — {user} just arrived 🙈🤚",
                "The sweets have arrived — it’s {user}! 🌚",
                "You’re blinding us with that beauty, {user}! 🙆🔥",
                "The legend just entered the room — {user}! 🔥❤️",
                "Make way! The rocket {user} has landed 💋",
                "Bless us with your presence, {user}! ❤️",
            ]

            # 🔹 تحقق من اللغة المختارة
            lang = getattr(self, "welcome_lang", "ar")  # الافتراضي عربي لو مش متعرف
            if lang == "en":
                welcome = random.choice(welcomes_en).format(user=user.username)
            else:
                welcome = random.choice(welcomes_ar).format(user=user.username)

        # 🔹 إرسال رسالة الترحيب
        await self.highrise.chat(welcome)
        # ❤️ توزيع قلب تلقائي عند الدخول
        try:
            heart_count = 3  # ← عدد القلوب اللي يوزعها (غيره لو حبيت)
            for _ in range(heart_count):
                await self.highrise.react("heart", user.id)
                await asyncio.sleep(0.4)
            print(f"💖 تم إرسال {heart_count} قلوب إلى {user.username}")
        except Exception as e:
            print(f"⚠️ خطأ أثناء إرسال القلوب لـ {user.username}: {e}")





    async def loop_emote(self, user: User, emote_id: str, emote_name: str, duration: int):
        try:
            await self.highrise.chat(f"🔁 @{user.username} is looping: {emote_name}")
            while True:
                try:
                    await self.highrise.send_emote(emote_id, user.id)
                    await asyncio.sleep(duration)
                    users_response = await self.highrise.get_room_users()
                    users = users_response.content
                    if not any(u.id == user.id for u, _ in users):
                        break
                except asyncio.CancelledError:
                    break
                except Exception as e:
                    print(f"⚠️ خطأ في loop_emote: {e}")
                    break
        except Exception as e:
            print(f"⚠️ خطأ عام في loop_emote: {e}")

    async def spam_message(self, message: str, delay: float = 1.0):
        """دالة السبام المستمر - محسنة بإيقاف فوري صحيح"""
        spam_count = 0
        try:
            self.is_spamming = True
            
            while self.is_spamming:
                await self.highrise.chat(message)
                spam_count += 1
                await asyncio.sleep(delay)
                    
        except asyncio.CancelledError:
            print(f"🛑 تم إيقاف السبام بواسطة cancel - تم إرسال {spam_count} رسالة")
            raise
        except Exception as e:
            print(f"⚠️ خطأ في spam_message بعد {spam_count} رسالة: {e}")
        finally:
            self.is_spamming = False
            self.spam_task = None
            print(f"✅ انتهى السبام - تم إرسال {spam_count} رسالة إجمالاً")

    async def follow_user(self, target_username: str):
        """📍 متابعة مستخدم باستمرار"""
        try:
            self.is_following = True
            self.follow_target = target_username.lower()
            print(f"📍 بدء متابعة @{target_username}")
            
            while self.is_following:
                try:
                    room_users_response = await self.highrise.get_room_users()
                    room_users = room_users_response.content
                    target_user = None
                    target_position = None
                    
                    for u, pos in room_users:
                        if u.username.lower() == self.follow_target:
                            target_user = u
                            target_position = pos
                            break
                    
                    if target_user and target_position:
                        await self.highrise.walk_to(target_position)
                    else:
                        print(f"⚠️ لم يتم العثور على @{target_username} في الروم")
                        break
                    
                    await asyncio.sleep(0.5)  # تحديث كل نصف ثانية
                    
                except asyncio.CancelledError:
                    break
                except Exception as e:
                    print(f"⚠️ خطأ في متابعة المستخدم: {e}")
                    await asyncio.sleep(2)
        except Exception as e:
            print(f"❌ خطأ عام في follow_user: {e}")
        finally:
            self.is_following = False
            self.follow_target = None

    async def stop_loop(self, user: User):
        for task in list(self.highrise.tg._tasks):
            if task.get_name() == user.username:
                task.cancel()
                await self.highrise.chat(f"🛑 Loop stopped for @{user.username}")
                return
        await self.highrise.chat(f"⚠️ @{user.username}, no active loop found.")
    
    async def get_ping(self):
        """قياس سرعة الاستجابة"""
        try:
            start_time = time.time()
            await self.highrise.get_room_users()
            end_time = time.time()
            ping_ms = round((end_time - start_time) * 1000, 2)
            self.last_ping_time = datetime.now()
            return ping_ms
        except Exception as e:
            print(f"⚠️ خطأ في قياس البينج: {e}")
            return None
    
    async def get_uptime(self):
        """حساب مدة تشغيل البوت"""
        global bot_start_time
        uptime_delta = datetime.now() - bot_start_time
        days = uptime_delta.days
        hours, remainder = divmod(uptime_delta.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        if days > 0:
            return f"{days} يوم، {hours} ساعة، {minutes} دقيقة"
        elif hours > 0:
            return f"{hours} ساعة، {minutes} دقيقة، {seconds} ثانية"
        elif minutes > 0:
            return f"{minutes} دقيقة، {seconds} ثانية"
        else:
            return f"{seconds} ثانية"
    
    async def get_user_info(self, username: str):
        """الحصول على معلومات المستخدم"""
        try:
            room_users_response = await self.highrise.get_room_users()
            room_users = room_users_response.content
            target_user = None
            target_position = None
            
            for u, pos in room_users:
                if u.username.lower() == username.lower():
                    target_user = u
                    target_position = pos
                    break
            
            if not target_user:
                return None
            
            info = {
                "username": target_user.username,
                "user_id": target_user.id,
                "position": f"X:{target_position.x:.1f}, Y:{target_position.y:.1f}, Z:{target_position.z:.1f}" if target_position else "غير متاح"
            }
            
            try:
                privilege = await self.highrise.get_room_privilege(target_user.id)
                if privilege:
                    roles = []
                    if getattr(privilege, "host", False):
                        roles.append("Host")
                    if getattr(privilege, "co_host", False):
                        roles.append("Co-Host")
                    if getattr(privilege, "moderator", False):
                        roles.append("Moderator")
                    info["roles"] = ", ".join(roles) if roles else "User"
                else:
                    info["roles"] = "User"
            except:
                info["roles"] = "User"
            
            return info
        except Exception as e:
            print(f"⚠️ خطأ في الحصول على معلومات المستخدم: {e}")
            return None
    
    
    async def on_join_room(self, room, user):
        try:
            self.current_room_id = room.id
            print(f"[✔] Room ID saved: {self.current_room_id}")
        except Exception as e:
            print("خطأ في on_join_room:", e)


    
    


    async def send_emote_list(self, user: User):
        lines = [f"{i+1}. {name} ({duration}s)" for i, (name, _, duration) in enumerate(emote_list)]
        chunk = ""
        for line in lines:
            if len(chunk) + len(line) + 1 < 250:
                chunk += line + "\n"
            else:
                await self.highrise.chat(chunk)
                chunk = line + "\n"
        if chunk:
            await self.highrise.chat(chunk)

    async def loop_all_users(self, message: str):
        parts = message.strip().split()
        if len(parts) < 2:
            await self.highrise.chat("❌ استخدم: /loopall <رقم أو اسم الرقصة>")
            return

        emote_input = parts[1]
        emote_id = None
        emote_name = None
        duration = None

        if emote_input.isdigit():
            index = int(emote_input) - 1
            if 0 <= index < len(emote_list):
                emote_name, emote_id, duration = emote_list[index]
        else:
            for name, eid, dur in emote_list:
                if name.lower() == emote_input.lower():
                    emote_name, emote_id, duration = name, eid, dur
                    break

        if not emote_id:
            await self.highrise.chat("❌ رقصة غير موجودة.")
            return

        users_response = await self.highrise.get_room_users()
        for u, _ in users:
            await self.stop_loop(u)
            task = self.highrise.tg.create_task(self.loop_emote(u, emote_id, emote_name or "", int(duration) if duration else 0))
            task.set_name(u.username)

    async def on_chat(self, user: User, message: str) -> None:
        global auto_tip_enabled, auto_tip_amount, auto_tip_delay

        msg = message.lower().strip()
        parts = msg.split()
        clean_message = msg
        cmd = parts[0] if parts else ""

        
       
       

       


    


        # 👗 أمر outfit لعرض لبس مستخدم في الروم
        if msg.startswith("outfit"):
            parts = message.split()

            if len(parts) < 2:
                await self.highrise.chat("❌ استخدم: outfit @username")
                return

            username = parts[1].lstrip("@").lower()

            try:
                # 📥 جلب بيانات المستخدم من الروم الحالي
                room_users_response = await self.highrise.get_room_users()
                target_user = None
                
                for u, pos in room_users_response.content:
                    if u.username.lower() == username:
                        target_user = u
                        break

                if not target_user:
                    await self.highrise.chat(f"❌ @{username} غير موجود في الروم حالياً.")
                    return

                # جرب الحصول على outfit من خصائص المستخدم
                outfit_text = f"👗 لبس @{target_user.username}:\n"
                
                if hasattr(target_user, 'outfit') and target_user.outfit:
                    try:
                        outfit_list = []
                        for item in target_user.outfit:
                            if hasattr(item, 'name') and item.name:
                                outfit_list.append(f"• {item.name}")
                            elif hasattr(item, 'item_id'):
                                outfit_list.append(f"• {item.item_id}")
                            else:
                                outfit_list.append(f"• {str(item)}")
                        
                        if outfit_list:
                            outfit_text += "\n".join(outfit_list)
                        else:
                            outfit_text = f"⚠️ @{target_user.username} لا يرتدي أي عناصر"
                    except Exception as item_err:
                        outfit_text = f"⚠️ لا يمكن عرض تفاصيل اللبس للآن"
                else:
                    outfit_text = f"⚠️ @{target_user.username} لا يرتدي أي عناصر"

                await self.highrise.chat(outfit_text)

            except Exception as e:
                print(f"⚠️ خطأ في عرض الملابس: {e}")
                await self.highrise.chat(f"❌ حدث خطأ أثناء جلب البيانات")
            return

        # 👕 أمر equip - نسخ ملابس مستخدم
        if message.lower().startswith("equip ") and await self.is_user_allowed(user):
            parts = message.split()
            if len(parts) < 2 or not parts[1].startswith("@"):
                await self.highrise.chat("❌ Usage: equip @username")
                return

            target_username = parts[1][1:]

            try:
                if hasattr(self, 'webapi') and self.webapi:
                    user_info = await self.webapi.get_users(username=target_username, limit=1)
                    if not user_info.users:
                        await self.highrise.chat("❌ المستخدم غير موجود!")
                        return

                    target_user_id = user_info.users[0].user_id
                    target_outfit = await self.highrise.get_user_outfit(target_user_id)
                    if not target_outfit or not target_outfit.outfit:
                        await self.highrise.chat("❌ لا يمكن الحصول على ملابس هذا المستخدم!")
                        return

                    await self.highrise.set_outfit(outfit=target_outfit.outfit)
                    await self.highrise.chat(f"🎭 البوت ارتدى ملابس @{target_username}!")
                else:
                    await self.highrise.chat("❌ خدمة WebAPI غير متاحة")
            except Exception as e:
                print(f"Error copying outfit: {e}")
                await self.highrise.chat("❌ حدث خطأ أثناء نسخ الملابس!")
            return

        # 👥 أمر e - نسخ ملابس مستخدم من مستخدم آخر
        if message.lower().startswith("e ") and await self.is_user_allowed(user):
            parts = message.split()
            if len(parts) == 3 and parts[1].startswith("@") and parts[2].startswith("@"):
                target1_username = parts[1][1:].strip()
                target2_username = parts[2][1:].strip()

                try:
                    user1_info = await self.webapi.get_users(username=target1_username, limit=1)
                    if not user1_info.users:
                        await self.highrise.chat(f"❌ المستخدم {target1_username} غير موجود!")
                        return

                    target1_user_id = user1_info.users[0].user_id

                    user2_info = await self.webapi.get_users(username=target2_username, limit=1)
                    if not user2_info.users:
                        await self.highrise.chat(f"❌ المستخدم {target2_username} غير موجود!")
                        return

                    target2_user_id = user2_info.users[0].user_id
                    target2_outfit = await self.highrise.get_user_outfit(target2_user_id)
                    if not target2_outfit or not target2_outfit.outfit:
                        await self.highrise.chat(f"❌ لا يمكن الحصول على ملابس {target2_username}!")
                        return

                    await self.highrise.set_outfit(outfit=target2_outfit.outfit)
                    await self.highrise.chat(f"🎭 تم نسخ ملابس {target2_username} بنجاح!")
                    await self.highrise.chat(f"👤 {target1_username} يمكنه الآن نسخ الملابس من البوت")

                except Exception as e:
                    print(f"Error in global outfit copying: {e}")
                    await self.highrise.chat(f"❌ حدث خطأ: {str(e)}")
            else:
                await self.highrise.chat("📝 الاستخدام: e @user1 @user2")
            return

        # 👔 أمر q - إلباس آيتم للبوت
        if message.lower().startswith("q "):
            if not await self.is_user_allowed(user):
                await self.highrise.chat("❌ هذا الأمر مخصص للمشرفين فقط")
                return

            item_id = message.split("q ", 1)[1].strip()

            if not item_id:
                await self.highrise.chat("❌ اكتب q متبوعة بمعرف الآيتم")
                await self.highrise.chat("💡 مثال: q watch-n_room12019watch")
                return

            try:
                current_outfit = await self.highrise.get_my_outfit()
                existing_items = list(current_outfit.outfit) if current_outfit and current_outfit.outfit else []

                new_item = Item(
                    type="clothing",
                    amount=1,
                    id=item_id
                )

                existing_items.append(new_item)

                await self.highrise.set_outfit(outfit=existing_items)
                await self.highrise.chat(f"👕 تم إلباس البوت الآيتم {item_id} بنجاح! ✨")

            except Exception as e:
                try:
                    clothing_item = Item(
                        type="clothing",
                        amount=1,
                        id=item_id
                    )

                    await self.highrise.set_outfit(outfit=[clothing_item])
                    await self.highrise.chat(f"👕 تم إلباس البوت الآيتم {item_id} بنجاح! ✨")

                except Exception as final_error:
                    await self.highrise.chat(f"✅ تم محاولة إلباس الآيتم: {item_id}")

            return

        # الأمر q بدون معرف (للساعة الافتراضية)
        elif message.lower() == "q":
            if not await self.is_user_allowed(user):
                await self.highrise.chat("❌ هذا الأمر مخصص للمشرفين فقط")
                return

            try:
                item_id = "watch-n_room12019watch"
                current_outfit = await self.highrise.get_my_outfit()
                existing_items = list(current_outfit.outfit) if current_outfit and current_outfit.outfit else []

                watch_item = Item(
                    type="clothing",
                    amount=1,
                    id=item_id
                )

                existing_items.append(watch_item)

                await self.highrise.set_outfit(outfit=existing_items)
                await self.highrise.chat(f"⌚ تم إلباس البوت الساعة الافتراضية بنجاح! ✨")

            except Exception as e:
                await self.highrise.chat("⌚ تم محاولة إلباس الساعة الافتراضية")

            return

        
        
        if re.search(r"\bم+ح+\b", clean_message):
            await self.highrise.send_emote("emote-kissing", user.id)
            return

        if re.search(r"\bت+ي+\b", clean_message):
            await self.highrise.send_emote("emote-curtsy", user.id)
            return

        if re.search(r"\bت+و+\b", clean_message):
            await self.highrise.send_emote("emote-curtsy", user.id)
            return

        if re.search(r"\bه+\b", clean_message):
            await self.highrise.send_emote("emote-laughing", user.id)
            return

        if re.search(r"\b(و+ل+ك+م+|و+ب+)\b", clean_message):
            await self.highrise.send_emote("emote-bow", user.id)
            return

        if re.search(r"\bشكرا\b", clean_message):
            await self.highrise.send_emote("emote-kiss", user.id)
            return

        
        
        if msg.lower() in ["emotes", "/emotes", "الرقصات"]:
            emote_names = [name for name, _, _ in emote_list]
            chunk_size = 10  # عدد الرقصات في كل رسالة

            await self.highrise.chat("🕺 قائمة الرقصات المتاحة:")

            for i in range(0, len(emote_names), chunk_size):
                chunk = emote_names[i:i+chunk_size]
                text = "\n".join(f"{i+j+1}. {name}" for j, name in enumerate(chunk))
                await self.highrise.chat(text)
                await asyncio.sleep(0.5)  # عشان ما يعملش سبام للـ API
            return


        
        elif cmd in ["loop", "dance", "loopall", "stop", "random"] or cmd.isdigit() or any(cmd.lower() in n.lower() for n, _, _ in emote_list):

              users_response = await self.highrise.get_room_users()
              users = users_response.content

        # ------------------ 🛑 أوامر الأدمن فقط ------------------
        if cmd in ["loopall", "stop"]:
            if not await self.is_user_allowed(user):
                await self.highrise.chat("🚫 هذا الأمر مخصص للأدمن فقط.")
                return

            # أمر /stop
            if cmd == "stop" or (len(parts) > 1 and parts[1].lower() == "stop"):
                await self.stop_loop(user)
                await self.highrise.chat(f"⛔ تم إيقاف رقصة @{user.username}.")
                return

            # أمر /loopall
            if cmd == "loopall":
                if len(parts) < 2:
                    await self.highrise.chat(
                        "🕺 استخدم:\n"
                        "/loopall <رقم أو اسم الرقصة>\n"
                        "/loopall random → رقصة عشوائية\n"
                        "/loopall stop → إيقاف الجميع"
                    )
                    return

                if parts[1].lower() == "stop":
                    for target_user, _ in users:
                        
                        if "bot" in target_user.username.lower():
                            continue
                        await self.stop_loop(target_user)
                    await self.highrise.chat("⛔ تم إيقاف جميع الرقصات.")
                    return

                emote_input = " ".join(parts[1:])
                emote_id, emote_name, duration = None, None, None

                # 🎲 اختيار الرقصة
                if emote_input.lower() == "random":
                    emote_id, emote_name, duration = random.choice(emote_list)
                elif emote_input.isdigit():
                    index = int(emote_input) - 1
                    if 0 <= index < len(emote_list):
                        emote_name, emote_id, duration = emote_list[index]
                else:
                    for name, eid, dur in emote_list:
                        # ✅ دعم العربي والإنجليزي (تأمل | stargaze)
                        for alias in name.split("|"):
                            alias = alias.strip().lower()
                            if emote_input.lower() == alias or emote_input.lower() in alias:
                                emote_name, emote_id, duration = name, eid, dur
                                break
                        if emote_id:
                            break

                if not emote_id:
                    await self.highrise.chat("❌ الرقصة غير موجودة.")
                    return

                count = 0
                for target_user, _ in users:
                    
                    if "bot" in target_user.username.lower():
                        continue
                    if target_user.id == self.my_user_id:
                        continue

                    await self.stop_loop(target_user)
                    task = self.highrise.tg.create_task(
                        self.loop_emote(target_user, emote_id, emote_name or "", int(duration) if duration else 0)
                    )
                    task.set_name(target_user.username)
                    count += 1

                await self.highrise.chat(f"💃 تم تشغيل رقصة {emote_name} لـ {count} مستخدم (ماعدا البوتات).")
                return

        # ------------------ 💃 أوامر الرقص العامة (لكل المستخدمين) ------------------
        if cmd in ["loop", "dance", "random"] or cmd.isdigit() or any(cmd.lower() in n.lower() for n, _, _ in emote_list):

            # لو كتب رقم أو اسم الرقصة بدون "loop" نضيفها أوتوماتيك
            if cmd.isdigit() or any(cmd.lower() in n.lower() for n, _, _ in emote_list):
                parts.insert(0, "loop")
                cmd = "loop"

            if len(parts) < 2 and cmd not in ["loop", "dance", "random"]:
                await self.highrise.chat(
                    "🕺 استخدم:\n"
                    "/loop <رقم أو اسم الرقصة>\n"
                    "/dance <رقم أو اسم الرقصة> → مرة واحدة فقط\n"
                    "/random → رقصة عشوائية\n"
                    "أو اكتب فقط /<رقم> أو /<اسم_رقصة>"
                )
                return

            targets = [p for p in parts[1:] if p.startswith("@")]
            emote_input = next((p for p in reversed(parts[1:]) if not p.startswith("@")), cmd)

            emote_id, emote_name, duration = None, None, None

            # 🎲 اختيار الرقصة
            if emote_input.lower() == "random":
                emote_id, emote_name, duration = random.choice(emote_list)
            elif emote_input.isdigit():
                index = int(emote_input) - 1
                if 0 <= index < len(emote_list):
                    emote_name, emote_id, duration = emote_list[index]
            else:
                for name, eid, dur in emote_list:
                    # ✅ دعم العربي والإنجليزي
                    for alias in name.split("|"):
                        alias = alias.strip().lower()
                        if emote_input.lower() == alias or emote_input.lower() in alias:
                            emote_name, emote_id, duration = name, eid, dur
                            break
                    if emote_id:
                        break

            if not emote_id:
                await self.highrise.chat("❌ الرقصة غير موجودة.")
                return

            def is_bot_user(u):
                return hasattr(u, "is_bot") and u.is_bot or "bot" in u.username.lower()

            # 🕺 تنفيذ الرقصة
            if not targets:
                if is_bot_user(user):
                    return

                await self.stop_loop(user)

                if cmd == "dance":
                    await self.highrise.send_emote(emote_id, user.id)
                    await self.highrise.chat(f"💫 تم تشغيل رقصة {emote_name} مرة واحدة لـ @{user.username}")
                else:
                    task = self.highrise.tg.create_task(
                        self.loop_emote(user, emote_id, emote_name or "", int(duration) if duration else 0)
                    )
                    task.set_name(user.username)
                    await self.highrise.chat(f"💫 تم تشغيل رقصة {emote_name} (loop) لـ @{user.username}")

            else:
                # 💃 رقصة جماعية
                for target in targets:
                    username = target[1:].lower()
                    target_user = next((u for u, _ in users if u.username.lower() == username), None)
                    if not target_user or is_bot_user(target_user) or target_user.id == self.my_user_id:
                        continue

                    await self.stop_loop(target_user)

                    if cmd == "dance":
                        await self.highrise.send_emote(emote_id, target_user.id)
                    else:
                        task = self.highrise.tg.create_task(
                            self.loop_emote(target_user, emote_id, emote_name or "", int(duration) if duration else 0)
                        )
                        task.set_name(target_user.username)

                await self.highrise.chat(
                    f"💃 تم تشغيل رقصة {emote_name} {'مرة واحدة' if cmd == 'dance' else '(loop)'} للمستخدمين المحددين!"
                )
            return










        
      

        





       
        
        allowed_commands = ["switch", "بدل", "değiş", "değis", "degiş"]

        if any(message.lower().startswith(command) for command in allowed_commands) and await self.is_user_allowed(user):
            parts = message.split()
            target_username = None

            for word in parts:
                if word.startswith("@"):
                    target_username = word.lstrip("@").lower()
                    break

            if not target_username:
                await self.highrise.send_whisper(user.id, "❌ من فضلك حدد اسم الشخص اللي عايز تبدله (مثال: switch @username)")
                return

            if target_username not in self.haricler:
                await self.switch_users(user, target_username)
            else:
                await self.highrise.send_whisper(user.id, f"⚠️ لا يمكن تبديل @{target_username} لأنه في قائمة الاستثناء.")
            return





        # ✅ إضافة شخص للقائمة
        if msg.startswith("add swm "):
            if not self.is_owner(user):  # ← تعديل هنا
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر متاح للمالكين فقط.")
                return

            parts = message.split()
            if len(parts) < 3:
                await self.highrise.send_whisper(user.id, "⚠️ الصيغة: add swm @username")
                return

            target_username = parts[2].lstrip("@").lower()
            if target_username not in allowed_addswm_users:
                allowed_addswm_users.append(target_username)
                save_allowed_swms()
                await self.highrise.chat(f"✅ @{target_username} أصبح عنده صلاحية استعمال أمر addswm.")
            else:
                await self.highrise.send_whisper(user.id, f"⚠️ @{target_username} عنده صلاحية بالفعل.")


        # 🗑️ إزالة شخص من القائمة
        if msg.startswith("remove swm "):
            if not self.is_owner(user):  # ← تعديل هنا
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر متاح للمالكين فقط.")
                return

            parts = message.split()
            if len(parts) < 3:
                await self.highrise.send_whisper(user.id, "⚠️ الصيغة: remove swm @username")
                return

            target_username = parts[2].lstrip("@").lower()
            if target_username in allowed_addswm_users:
                allowed_addswm_users.remove(target_username)
                save_allowed_swms()
                await self.highrise.chat(f"🗑️ تم إزالة صلاحية addswm من @{target_username}.")
            else:
                await self.highrise.send_whisper(user.id, f"⚠️ @{target_username} مش عنده صلاحية أصلاً.")


        # 📋 عرض القائمة
        if msg == "swm list":
            if not self.is_owner(user):  # ← تعديل هنا
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر متاح للمالكين فقط.")
                return

            if not allowed_addswm_users:
                await self.highrise.send_whisper(user.id, "⚠️ مفيش حد عنده صلاحية addswm.")
            else:
                await self.highrise.send_whisper(user.id, "📋 المصرح لهم:\n" + "\n".join(f"- @{u}" for u in allowed_addswm_users))


        # 📝 استخدام أمر addswm نفسه
        if msg.startswith("addswm "):
            if user.username.lower() not in allowed_addswm_users:
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر متاح فقط للمصرح لهم.")
                return

            parts = message.split(" ", 2)
            if len(parts) < 3:
                await self.highrise.send_whisper(user.id, "⚠️ الصيغة: addswm @username رسالة الترحيب")
                return

            target_username = parts[1].lstrip("@").lower()
            custom_welcome = parts[2]

            special_welcomes[target_username] = {"welcome": custom_welcome}
            save_custom_welcomes()
            await self.highrise.chat(f"✅ تم إضافة ترحيب مخصص لـ @{target_username} بواسطة @{user.username}")


        # 🗑️ حذف ترحيب مخصص
        if msg.startswith("removeaddswm "):
            if not self.is_owner(user):  # ← تعديل هنا
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر متاح للمالكين فقط.")
                return

            parts = message.split(" ", 1)
            if len(parts) < 2:
                await self.highrise.send_whisper(user.id, "⚠️ الصيغة: removeaddswm @username")
                return

            target_username = parts[1].lstrip("@").lower()
            if target_username in special_welcomes:
                del special_welcomes[target_username]
                save_custom_welcomes()
                await self.highrise.chat(f"🗑️ تم إزالة الترحيب المخصص لـ @{target_username}")
            else:
                await self.highrise.send_whisper(user.id, f"⚠️ لا يوجد ترحيب مخصص لـ @{target_username}")


        # 📋 عرض قائمة الترحيبات
        if msg == "listswm":
            if not self.is_owner(user):  # ← تعديل هنا
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر متاح للمالكين فقط.")
                return

            if not special_welcomes:
                await self.highrise.send_whisper(user.id, "📭 لا توجد ترحيبات مخصصة حالياً.")
                return

            msg_lines = ["📋 قائمة الترحيبات المخصصة:"]
            for username, data in special_welcomes.items():
                if isinstance(data, dict):
                    line = f"🟢 @{username} ← \"{data['welcome']}\""
                else:
                    line = f"🟢 @{username} ← \"{data}\""
                msg_lines.append(line)

            message_text = "\n".join(msg_lines)
            chunks = split_message(message_text)
            for chunk in chunks:
                await self.highrise.send_whisper(user.id, chunk)




        if message.lower() == "add":
            if user.username.lower() != self.owner_username.lower():
                return

            room_users_response = await self.highrise.get_room_users()
            for u, pos in room_users_response.content:
                if u.id == user.id:
                    self.saved_position = {"x": pos.x, "y": pos.y, "z": pos.z, "facing": pos.facing}
                    save_bot_position(self.saved_position)  # ✅ حفظ في ملف
                    await self.highrise.chat("✅ تم حفظ مكان البوت.")
                    return

            await self.highrise.chat("❌ معرفتش مكانك.")
            return
        if message.lower() == "go":
            if user.username.lower() != self.owner_username.lower():
                return

            if not self.saved_position:
                self.saved_position = load_bot_position()  # ✅ تحميل من الملف لو موجود

            if not self.saved_position:
                await self.highrise.chat("❌ مفيش مكان محفوظ للبوت.")
                return

            pos = Position(
                x=self.saved_position["x"],
                y=self.saved_position["y"],
                z=self.saved_position["z"],
                facing=self.saved_position.get("facing", "Front")
            )
            await self.highrise.walk_to(pos)   # ✅ بدل teleport → walk_to
            await self.highrise.chat("🚶 البوت راح لمكانه المحفوظ بالمشي.")
            return


         
        
        if message.startswith(("add_admin")):
            parts = message.split()
            if len(parts) != 2:
                await self.highrise.chat("❌ اكتب add_admin @username")
                return

            username = parts[1].lstrip("@")
            await self.add_admin(username, user)
            return

        if message.startswith(("remove_admin")):
            parts = message.split()
            if len(parts) != 2:
                await self.highrise.chat("❌ اكتب remove_admin @username")
                return

            username = parts[1].lstrip("@")
            await self.remove_admin(username, user)
            return

  
        

        
        






        
        
        if msg.startswith("settele "):
            # السماح فقط لصاحب البوت
            if user.username.lower() != "q.xx":
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص لصاحب البوت فقط.")
                return

            parts = message.strip().split()
            roles = parts[1:]  # باقي الكلام بعد !settele
            if not roles:
                await self.highrise.send_whisper(user.id, "❌ الصيغة: !settele [vip mod owner admin]")
                return

            valid_roles = ["vip", "admin", "owner", "mod"]
            roles = [r.lower() for r in roles if r.lower() in valid_roles]

            if not roles:
                await self.highrise.send_whisper(user.id, "❌ لم يتم تحديد أي رتبة صالحة.")
                return

            room_users_response = await self.highrise.get_room_users()
            for u, pos in room_users_response.content:
                if u.id == user.id:
                    for role in roles:
                         self.teleport_roles[role] = pos
                    self.save_teleports()  # ✅ نحفظ المواقع في ملف
                    await self.highrise.chat(f"✅ تم حفظ الموقع للرتب: {', '.join(roles)}.")
                    return

            await self.highrise.send_whisper(user.id, "❌ لم يتم العثور على موقعك.")
            return



        # 🟡 أمر التنقل إلى vip (أو غيره من الرُتب)
        if len(parts) >= 1 and parts[0] in self.teleport_roles:
            role = parts[0]

            # 👮 فقط المشرفين يقدروا يستخدموا vip
        if msg.startswith("vip") or msg.startswith("mod") or msg.startswith("admin") or msg.startswith("owner"):
            parts = msg.split()
            role = parts[0].lower()

            if role not in self.teleport_roles:
                await self.highrise.send_whisper(user.id, f"❌ لم يتم تحديد موقع لرتبة {role}.")
                return

            # تحقق من صلاحية المستخدم
            if not await self.is_user_allowed(user):
                await self.highrise.send_whisper(user.id, "❌ ليس لديك صلاحية استخدام هذا الأمر.")
                return

            # لو مفيش اسم مستخدم بعد الأمر، انقل المستخدم نفسه
            if len(parts) == 1:
                try:
                    await self.highrise.teleport(user.id, self.teleport_roles[role])
                    await self.highrise.chat(f"✅ تم نقلك إلى موقع {role}.")
                except Exception as e:
                    await self.highrise.send_whisper(user.id, f"❌ فشل النقل: {str(e)}")
                    print(f"Teleport error for {role}: {e}")
                return

            # لو في @اسم، نحاول ننقل الشخص
            target_name = parts[1].lstrip("@").lower()
            room_users_response = await self.highrise.get_room_users()
            for u, _ in room_users_response.content:
                if u.username.lower() == target_name:
                    try:
                        await self.highrise.teleport(u.id, self.teleport_roles[role])
                        await self.highrise.chat(f"✅ تم نقل @{target_name} إلى موقع {role}.")
                    except Exception as e:
                        await self.highrise.send_whisper(user.id, f"❌ فشل نقل @{target_name}: {str(e)}")
                        print(f"Teleport error for {target_name} to {role}: {e}")
                    return

            await self.highrise.send_whisper(user.id, f"❌ لم يتم العثور على المستخدم @{target_name} في الروم.")
            return

        # ✅ نقل شخص آخر إلى f1 / f2 / f3 / f4 (فقط للمشرفين أو صاحب البوت)
        if len(parts) >= 2 and parts[0] in ["تحت", "نص", "فوق", "vr"]:
            if not await self.is_user_allowed(user):
                await self.highrise.send_whisper(user.id, "❌ الأمر ده مخصص للمشرفين فقط.")
                return

            command = parts[0]
            target_name = parts[1].lstrip('@').lower()

            target_user = None
            room_users_response = await self.highrise.get_room_users()
            for u, pos in room_users_response.content:
                if u.username.lower() == target_name:
                    target_user = u
                    break

            if not target_user:
                await self.highrise.send_whisper(user.id, f"❌ @{target_name} مش موجود في الروم.")
                return

            info = room_commands.get(command)
            if not info:
                await self.highrise.send_whisper(user.id, f"❌ مكان '{command}' مش محفوظ.")
                return

            if info.get("admin_only") and not await self.is_user_allowed(target_user):
                await self.highrise.send_whisper(user.id, f"❌ لا يمكن نقل @{target_name} إلى مكان مخصص للمشرفين.")
                return

            pos_data = info["position"]
            pos = Position(x=pos_data["x"], y=pos_data["y"], z=pos_data["z"], facing=pos_data.get("facing", "Front"))
            try:
                await self.highrise.teleport(target_user.id, pos)
                await self.highrise.send_whisper(user.id, f"✅ تم نقل @{target_user.username} إلى '{command}'.")
            except Exception as e:
                await self.highrise.send_whisper(user.id, f"❌ فشل نقل @{target_user.username}: {str(e)}")
                print(f"Custom location teleport error for {command}: {e}")
            return

        # 👮 أمر إضافة مشرف (addmod @username)
        if message.lower().startswith("addmod "):
            if not await self.is_user_allowed(user):
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للمشرفين فقط")
                return
            
            target_name = message.split("addmod ", 1)[1].strip().lstrip("@").lower()
            
            try:
                room_users_response = await self.highrise.get_room_users()
                target_user = None
                for u, pos in room_users_response.content:
                    if u.username.lower() == target_name:
                        target_user = u
                        break
                
                if not target_user:
                    await self.highrise.chat(f"❌ @{target_name} غير موجود في الروم")
                    return
                
                # ترقية المستخدم كمشرف
                try:
                    await self.highrise.moderate_room(user_id=target_user.id, action="promote_moderator")
                    await self.highrise.chat(f"✅ تم ترقية @{target_user.username} كمشرف! 👮")
                except Exception as e:
                    await self.highrise.chat(f"⚠️ حاولنا ترقية @{target_name} لكن حصلت مشكلة: {str(e)[:30]}")
                    print(f"Promote error: {e}")
            except Exception as e:
                await self.highrise.chat(f"❌ حدث خطأ: {str(e)[:50]}")
            return

        # 👁️ أمر إضافة مصمم (adddesigner @username)
        if message.lower().startswith("adddesigner "):
            if not await self.is_user_allowed(user):
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للمشرفين فقط")
                return
            
            target_name = message.split("adddesigner ", 1)[1].strip().lstrip("@").lower()
            
            try:
                room_users_response = await self.highrise.get_room_users()
                target_user = None
                for u, pos in room_users_response.content:
                    if u.username.lower() == target_name:
                        target_user = u
                        break
                
                if not target_user:
                    await self.highrise.chat(f"❌ @{target_name} غير موجود في الروم")
                    return
                
                # ترقية المستخدم كمصمم
                try:
                    await self.highrise.moderate_room(user_id=target_user.id, action="promote_designer")
                    await self.highrise.chat(f"✅ تم ترقية @{target_user.username} كمصمم! 🎨")
                except Exception as e:
                    await self.highrise.chat(f"⚠️ حاولنا ترقية @{target_name} لكن حصلت مشكلة: {str(e)[:30]}")
                    print(f"Designer promote error: {e}")
            except Exception as e:
                await self.highrise.chat(f"❌ حدث خطأ: {str(e)[:50]}")
            return

        # 🗑️ أمر إزالة مشرف (removemod @username)
        if message.lower().startswith("removemod "):
            if not await self.is_user_allowed(user):
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للمشرفين فقط")
                return
            
            target_name = message.split("removemod ", 1)[1].strip().lstrip("@").lower()
            
            try:
                room_users_response = await self.highrise.get_room_users()
                target_user = None
                for u, pos in room_users_response.content:
                    if u.username.lower() == target_name:
                        target_user = u
                        break
                
                if not target_user:
                    await self.highrise.chat(f"❌ @{target_name} غير موجود في الروم")
                    return
                
                # إزالة صلاحيات المشرف
                try:
                    await self.highrise.moderate_room(user_id=target_user.id, action="demote_moderator")
                    await self.highrise.chat(f"✅ تم إزالة صلاحيات @{target_user.username} كمشرف")
                except Exception as e:
                    await self.highrise.chat(f"⚠️ حاولنا إزالة الصلاحيات لكن حصلت مشكلة: {str(e)[:30]}")
                    print(f"Demote error: {e}")
            except Exception as e:
                await self.highrise.chat(f"❌ حدث خطأ: {str(e)[:50]}")
            return

        # 🗑️ أمر إزالة مصمم (removedesigner @username)
        if message.lower().startswith("removedesigner "):
            if not await self.is_user_allowed(user):
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للمشرفين فقط")
                return
            
            target_name = message.split("removedesigner ", 1)[1].strip().lstrip("@").lower()
            
            try:
                room_users_response = await self.highrise.get_room_users()
                target_user = None
                for u, pos in room_users_response.content:
                    if u.username.lower() == target_name:
                        target_user = u
                        break
                
                if not target_user:
                    await self.highrise.chat(f"❌ @{target_name} غير موجود في الروم")
                    return
                
                # إزالة صلاحيات المصمم
                try:
                    await self.highrise.moderate_room(user_id=target_user.id, action="demote_designer")
                    await self.highrise.chat(f"✅ تم إزالة صلاحيات @{target_user.username} كمصمم")
                except Exception as e:
                    await self.highrise.chat(f"⚠️ حاولنا إزالة الصلاحيات لكن حصلت مشكلة: {str(e)[:30]}")
                    print(f"Designer demote error: {e}")
            except Exception as e:
                await self.highrise.chat(f"❌ حدث خطأ: {str(e)[:50]}")
            return

        if msg.startswith(("kick ", "ban ", "mute ", "unmute ", "unban ")):
            parts = msg.strip().split()
            if not parts:
                return

            cmd = parts[0].lower()
            args = parts[1:]

            # تحقق من صلاحيات المستخدم
            if not await self.is_user_allowed(user):
                await self.highrise.send_whisper(user.id, "❌ لا تملك صلاحية استخدام هذا الأمر.")
                return

            # أوامر: kick / ban / mute / unmute
            if cmd in ["kick", "ban", "mute", "unmute"] and args:
                target_name = args[0].lstrip("@").lower()
                duration = int(args[1]) if len(args) > 1 and args[1].isdigit() else None

                room_info = await self.highrise.get_room_users()
                room_users = room_info

                for u, role in room_users:
                    if u.username.lower() == target_name:
                        # 🔹 منع التعامل مع المالك أو المشرفين
                        if role == "owner":
                            await self.highrise.send_whisper(user.id, f"🚫 لا يمكن تنفيذ {cmd} على مالك الغرفة @{u.username}.")
                            return
                        if role == "moderator":
                            await self.highrise.send_whisper(user.id, f"⚠️ لا يمكن تنفيذ {cmd} على مشرف الغرفة @{u.username}.")
                            return

                        # ✅ تنفيذ الإجراء
                        try:
                            if cmd == "kick":
                                await self.highrise.moderate_room(user_id=u.id, action="kick")
                                await self.highrise.chat(f"✅ تم طرد {u.username}.")
                            elif cmd == "ban":
                                duration = duration or 60 * 60 * 24 * 365 * 100  # حظر دائم
                                await self.highrise.moderate_room(user_id=u.id, action="ban", action_length=duration)
                                banned_users[u.id] = u.username
                                save_banned_users()
                                await self.highrise.chat(f"✅ {u.username} تم حظره لمدة {duration} ثانية.")
                            elif cmd == "mute":
                                duration = duration or 3600
                                await self.highrise.moderate_room(user_id=u.id, action="mute", action_length=duration)
                                await self.highrise.chat(f"✅ {u.username} تم كتمه لمدة {duration} ثانية.")
                            elif cmd == "unmute":
                                await self.highrise.moderate_room(user_id=u.id, action="mute", action_length=1)
                                await self.highrise.chat(f"✅ تم فك كتم {u.username}.")
                            return

                        except Exception as e:
                            await self.highrise.send_whisper(user.id, f"⚠️ خطأ أثناء تنفيذ {cmd}: {e}")
                            return

                await self.highrise.chat("❌ لم يتم العثور على المستخدم في الروم.")
                return

            # أمر unban
            elif cmd == "unban" and args:
                target_name = args[0].lstrip("@").lower()
                user_id_to_unban = None

                for uid, uname in banned_users.items():
                    if uname.lower() == target_name:
                        user_id_to_unban = uid
                        break

                if user_id_to_unban:
                    await self.highrise.moderate_room(user_id=user_id_to_unban, action="unban")
                    del banned_users[user_id_to_unban]
                    save_banned_users()
                    await self.highrise.chat(f"✅ تم فك الحظر عن {target_name}.")
                else:
                    await self.highrise.chat("❌ لا يوجد مستخدم بهذا الاسم في قائمة الحظر.")
                return


       

        

        # 🎁 أمر rtip (يدّي جولد لشخص محدد)
        if msg.startswith("rtip "):
            if user.username.lower() not in self.allowed_autotip_users:
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر خاص بالمصرّح لهم فقط.")
                return

            parts = msg.split()
            if len(parts) < 3:
                await self.highrise.send_whisper(user.id, "❌ الصيغة: rtip @username الكمية")
                return

            name = parts[1].lstrip("@")
            try:
                amount = int(parts[2])
                if amount <= 0:
                    raise ValueError()
            except ValueError:
                await self.highrise.send_whisper(user.id, "❌ الكمية غير صحيحة.")
                return

            # 🔍 محاولة إيجاد المستخدم بالاسم
            target_user = await self.get_user_by_username(self.highrise, name)
            if target_user:
                await self.highrise.tip_user(target_user.id, amount_to_gold_bar(amount))
                await self.highrise.chat(f"🎁 @{user.username} أرسل {amount} جولد إلى @{name}")
            else:
                await self.highrise.send_whisper(user.id, f"❌ المستخدم @{name} غير موجود.")
            return
        
        if msg.startswith("tipauto"):
            if not is_owner(user.username):
                await self.highrise.chat("❌ هذا الأمر مخصص للمالكين فقط.")
                return

            parts = msg.split()

            # tipauto on [amount] [delay]
            if len(parts) >= 4 and parts[1] == "on":
                global auto_tip_enabled, auto_tip_amount, auto_tip_delay
                try:
                    auto_tip_amount = int(parts[2])
                    auto_tip_delay = int(parts[3])
                except:
                    await self.highrise.chat("❌ الصيغة الصحيحة: tipauto on [جولد] [ثواني]")
                    return

                auto_tip_enabled = True
                await self.highrise.chat(f"🔁 تم تشغيل أوتو تيب — كل {auto_tip_delay}s مقدار {auto_tip_amount} جولد.")
                return

            # tipauto off
            if len(parts) >= 2 and parts[1] == "off":
                auto_tip_enabled = False
                await self.highrise.chat("⛔ تم إيقاف أوتو تيب.")
                return



      
        


        # ----------------------------------------------------
        # 💰 أمر TIP — بجميع أنواعه
        # ----------------------------------------------------
        if msg.startswith("tip "):

            if not is_owner(user.username):
                await self.highrise.chat("❌ هذا الأمر مخصص للمالكين فقط.")
                return

            parts = msg.split()
            if len(parts) < 3:
                await self.highrise.chat(
                    "💵 طرق استخدام tip:\n"
                    "1️⃣ tip @user [amount]\n"
                    "2️⃣ tip [num_people] [amount]\n"
                    "3️⃣ tip all [amount]"
                )
                return

            # الحالة 3: tip all
            if parts[1] == "all":
                try:
                    amount = int(parts[2])
                except:
                    await self.highrise.chat("❌ أدخل رقم صحيح.")
                    return

                room_users_response = await self.highrise.get_room_users()
                room_users = room_users_response.content
                sent = 0

                for u, _ in room_users:
                    if u.id == self.my_user_id: continue
                    if "bot" in u.username.lower(): continue

                    try:
                        await self.highrise.tip_user(u.id, amount_to_gold_bar(amount))
                        sent += 1
                    except Exception as e:
                        if "not enough" in str(e).lower():
                            await self.highrise.chat("❌ البوت لا يملك جولد كافي!")
                            return

                await self.highrise.chat(f"💰 تم إرسال {amount} جولد إلى {sent} شخص.")
                return

            # الحالة 1: tip @user amount
            if parts[1].startswith("@"):
                target = parts[1][1:]
                try:
                    amount = int(parts[2])
                except:
                    await self.highrise.chat("❌ أدخل رقم صحيح.")
                    return

                target_user = await self.get_user_by_username(self.highrise, target)
                if not target_user:
                    await self.highrise.chat(f"❌ @{target} غير موجود.")
                    return

                try:
                    await self.highrise.tip_user(target_user.id, amount_to_gold_bar(amount))
                    await self.highrise.chat(f"💵 تم إرسال {amount} جولد إلى @{target}")
                except Exception as e:
                    if "not enough" in str(e).lower():
                        await self.highrise.chat("❌ البوت لا يملك جولد كافي!")
                    else:
                        await self.highrise.chat(f"⚠️ خطأ: {e}")
                return

            # الحالة 2: tip [num_people] [amount]
            try:
                num = int(parts[1])
                amount = int(parts[2])
            except:
                await self.highrise.chat("❌ الصيغة غير صحيحة.")
                return

            room_users_response = await self.highrise.get_room_users()
            room_users = room_users_response.content
            users = [u for u, _ in room_users if u.id != self.my_user_id and "bot" not in u.username.lower()]

            if not users:
                await self.highrise.chat("❌ لا يوجد أشخاص في الروم.")
                return

            import random
            selected = random.sample(users, min(num, len(users)))
            sent = 0

            for u in selected:
                try:
                    await self.highrise.tip_user(u.id, amount_to_gold_bar(amount))
                    sent += 1
                except:
                    await self.highrise.chat("❌ البوت لا يملك جولد كافي!")
                    return

            await self.highrise.chat(f"💰 تم توزيع {amount} جولد على {sent} شخص.")
            return

        
        
        

        # 🧾 users
        if msg == "users":
            users_response = await self.highrise.get_room_users()
            users = users_response.content
            names = [f"@{u.username}" for u, _ in users]
            await self.highrise.send_whisper(user.id, "👥 الموجودين الآن:\n" + ", ".join(names))
            return

        # 💰 tipme amount
        if msg.startswith("tipme "):
            clean_user = user.username.lower()

            # 🔐 السماح للمالكين فقط
            if clean_user not in owners:
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للمالكين فقط.")
                return

            parts = msg.split()
            if len(parts) < 2:
                await self.highrise.send_whisper(user.id, "❌ الصيغة: tipme [الكمية]")
                return

            try:
                amount = int(parts[1])
            except:
                await self.highrise.send_whisper(user.id, "❌ الكمية غير صحيحة.")
                return

            # 🪙 جلب رصيد البوت
            me = await self.highrise.get_me()
            inventory = (await self.highrise.get_inventory(me.id))

            # 🔍 حساب عدد الذهب المتاح
            gold_available = 0
            for item in inventory.items:
                if item.type.startswith("gold_bar_"):
                    try:
                        bar_value = int(item.type.split("_")[2])
                        gold_available += bar_value * item.amount
                    except:
                        pass

            # ⚠️ رصيد غير كافي
            if gold_available < amount:
                await self.highrise.send_whisper(
                    user.id,
                    f"⚠️ البوت معهوش {amount} جولد. الرصيد الحالي: {gold_available}."
                )
                return

            # ✅ إرسال الذهب
            try:
                await self.highrise.tip_user(user.id, amount_to_gold_bar(amount))
                await self.highrise.chat(f"💰 تم إرسال {amount} ذهب إلى @{user.username}")
            except Exception as e:
                await self.highrise.send_whisper(user.id, f"❌ خطأ أثناء إرسال الجولد: {e}")

            return



       
        if msg.startswith("add vip "):
            # السماح فقط للأونرز
            if user.username.lower() not in owners:
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للأونرز فقط.")
                return

            parts = message.split()
            if len(parts) < 3:
                await self.highrise.send_whisper(user.id, "❌ الصيغة: add vip @username")
                return

            target_username = parts[2].lstrip("@").lower()

            users_response = await self.highrise.get_room_users()
            users = users_response.content
            target_user = next((u for u, _ in users if u.username.lower() == target_username), None)

            if not target_user:
                await self.highrise.send_whisper(user.id, f"❌ لم يتم العثور على @{target_username} في الروم.")
                return

            vip_users.add(target_username)
            save_vip_users()
            await self.highrise.chat(f"✅ تم إعطاء صلاحية VIP للمستخدم @{target_username}.")
            return


        # ✅ إضافة شخص لقائمة المصرح لهم باستخدام "allow vip"
        if msg.startswith("allow vip "):
            if not is_owner(user.username):
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للمالكين فقط.")
                return

            parts = msg.split()
            if len(parts) < 3:
                await self.highrise.send_whisper(user.id, "❌ الصيغة: allow vip @username")
                return

            new_user = parts[2].lstrip("@").lower()
            if new_user not in allowed_vip_users:
                allowed_vip_users.append(new_user)
                save_allowed_vip_users()
                await self.highrise.chat(f"✅ @{new_user} أصبح مصرح له باستخدام أمر add vip.")
            else:
                await self.highrise.send_whisper(user.id, f"⚠️ @{new_user} عنده الصلاحية بالفعل.")
            return


        # ✅ إزالة شخص من قائمة المصرح لهم باستخدام "remove allow vip"
        if msg.startswith("remove allow vip "):
            if not is_owner(user.username):
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للمالكين فقط.")
                return

            parts = msg.split()
            if len(parts) < 4:
                await self.highrise.send_whisper(user.id, "❌ الصيغة: remove allow vip @username")
                return

            remove_user = parts[3].lstrip("@").lower()
            if remove_user in allowed_vip_users:
                allowed_vip_users.remove(remove_user)
                save_allowed_vip_users()
                await self.highrise.chat(f"🗑️ @{remove_user} تم إزالة صلاحياته من استخدام add vip.")
            else:
                await self.highrise.send_whisper(user.id, f"⚠️ @{remove_user} مش موجود في قائمة المصرح لهم.")
            return


        # ✅ عرض قائمة المصرح لهم "list allow vip"
        if msg == "list allow vip":
            if not is_owner(user.username):
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للمالكين فقط.")
                return

            if not allowed_vip_users:
                await self.highrise.send_whisper(user.id, "📋 لا يوجد أي شخص لديه صلاحية add vip.")
                return

            users_list = "\n".join([f"- @{u}" for u in allowed_vip_users])
            await self.highrise.send_whisper(user.id, f"📋 قائمة المصرح لهم باستخدام add vip:\n{users_list}")
            return


        # ✅ أمر إزالة VIP
        if msg.startswith("remove vip "):
            if not is_owner(user.username):
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للمالكين فقط.")
                return

            parts = msg.split()
            if len(parts) < 3:
                await self.highrise.send_whisper(user.id, "❌ الصيغة: remove vip @username")
                return

            target_username = parts[2].lstrip("@").lower()
            if target_username not in vip_users:
                await self.highrise.send_whisper(user.id, f"⚠️ @{target_username} لا يملك VIP.")
                return

            vip_users.remove(target_username)
            save_vip_users()
            await self.highrise.chat(f"🗑️ تم إزالة صلاحية VIP من @{target_username}.")
            return

        # 🧹 مسح جميع VIP
        if msg == "clear vip":
            if not is_owner(user.username):
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للمالكين فقط.")
                return

            vip_users.clear()
            save_vip_users()
            await self.highrise.chat("🧹 تم مسح جميع مستخدمين VIP.")
            return
    

        if msg == "banlist":
            if not is_owner(user.username):  # 🔒 مخصص للمالكين فقط
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للمالكين فقط.")
                return

            if not banned_users:
                await self.highrise.send_whisper(user.id, "✅ لا يوجد أي شخص محظور حاليًا.")
                return

            ban_list = "\n".join(f"- @{uname}" for uname in banned_users.values())
            message_text = f"📛 قائمة المحظورين:\n{ban_list}"

            chunks = split_message(message_text)
            for chunk in chunks:
                await self.highrise.send_whisper(user.id, chunk)

            return


       
        

        

        if message.startswith(("هات", "b")):
            # ✅ تحقق من الصلاحية
            if not await self.is_user_allowed(user):
                await self.highrise.send_whisper(user.id, "❌ مالكش صلاحية تستعمل الأمر.")
                return

            parts = message.split()
            if len(parts) < 2:
                await self.highrise.send_whisper(user.id, "❌ اكتب: هات @user أو اسم مباشر.")
                return

            targets = [p.lstrip("@").lower() for p in parts[1:] if p.strip()]
            if not targets:
                await self.highrise.send_whisper(user.id, "❌ لم يتم تحديد أي اسم.")
                return

            room_users_response = await self.highrise.get_room_users()
            room_users = room_users_response.content
            found = False

            for name in targets:
                if name == user.username.lower():
                    continue  # ما يسحبش نفسه

                if name == self.bot_username:
                    await self.highrise.send_whisper(user.id, "❌ لا يمكن سحب البوت.")
                    continue

                target_user = next((u for u, _ in room_users if u.username.lower() == name), None)

                if target_user:
                    await self.teleport_user_next_to(target_user.id, user)
                    await self.highrise.send_whisper(user.id, f"✅ تم نقل @{target_user.username}")
                    found = True
                else:
                    await self.highrise.send_whisper(user.id, f"❌ @{name} مش موجود في الروم.")

            if not found:
                await self.highrise.send_whisper(user.id, "❌ لم يتم سحب أي شخص.")
            return
        if msg.startswith(("عند ", "go ")):
            # ✅ تحقق من الصلاحية
            if not await self.is_user_allowed(user):
                await self.highrise.send_whisper(user.id, "❌ مالكش صلاحية تستعمل الأمر.")
                return

            parts = msg.split('@')
            if len(parts) < 2 or not parts[1].strip():
                await self.highrise.send_whisper(user.id, "❌ اكتب: عند @username أو go @username")
                return

            target_username = parts[1].strip().lower()
            await self.teleport_to_user(user, target_username)
            return


        elif msg.startswith(("امسك", "fix", "اسمك")) and await self.is_user_allowed(user):
            if "@" not in msg:
                await self.highrise.send_whisper(user.id, "❌ استخدم الأمر بهذا الشكل: fix @username")
                return

            target_username = msg.split("@", 1)[-1].strip().lower()
            room_users_response = await self.highrise.get_room_users()
            room_users = room_users_response.content
            target_user_info = next(
                (info for info in room_users if info[0].username.lower() == target_username),
                None
            )

            if target_user_info:
                target_user, initial_position = target_user_info
                task = asyncio.create_task(self.reset_target_position(target_user, initial_position))

                if target_user.id not in self.position_tasks:
                    self.position_tasks[target_user.id] = []
                self.position_tasks[target_user.id].append(task)

                await self.highrise.send_whisper(user.id, f"✅ تم تثبيت @{target_username} في مكانه.")
            else:
                await self.highrise.send_whisper(user.id, f"❌ لم يتم العثور على المستخدم @{target_username} في الغرفة.")
            return

        elif msg.startswith(("فك", "unfix")) and await self.is_user_allowed(user):
            if "@" not in msg:
                await self.highrise.send_whisper(user.id, "❌ استخدم الأمر بهذا الشكل: unfix @username")
                return

            target_username = msg.split("@", 1)[-1].strip().lower()
            room_users_response = await self.highrise.get_room_users()
            room_users = room_users_response.content
            target_user_obj = next(
                (user_obj for user_obj, _ in room_users if user_obj.username.lower() == target_username),
                None
            )

            if target_user_obj and target_user_obj.id in self.position_tasks:
                for task in self.position_tasks[target_user_obj.id]:
                    task.cancel()
                del self.position_tasks[target_user_obj.id]
                await self.highrise.send_whisper(user.id, f"✅ تم تحرير @{target_username}")
            else:
                await self.highrise.send_whisper(user.id, f"❌ مفيش حد مثبت اسمه @{target_username}")
            return

        
        # 👑 addowner
        if msg.startswith("addowner "):
            if not self.is_owner(user):
                await self.highrise.chat("❌ هذا الأمر مخصص للمالكين فقط.")
                return

            parts = message.split()
            if len(parts) < 2:
                await self.highrise.chat("❌ استخدم: addowner اسم_المستخدم")
                return

            target_username = parts[1]
            await self.add_owner(target_username, user)
            return

        # 👑 listowners
        if msg == "listowners":
            if len(owners) == 0:
                await self.highrise.chat("📋 لا يوجد مالكين مسجلين حالياً")
            else:
                owners_list = ", ".join([f"@{o}" for o in owners])
                await self.highrise.chat(f"👑 قائمة المالكين: {owners_list}")
            return

        # 👑 removeowner
        if msg.startswith("removeowner "):
            if not self.is_owner(user):
                await self.highrise.chat("❌ هذا الأمر مخصص للمالكين فقط.")
                return

            parts = message.split()
            if len(parts) < 2:
                await self.highrise.chat("❌ استخدم: removeowner اسم_المستخدم")
                return

            target_username = parts[1]
            await self.remove_owner(target_username, user)
            return


        
        # 📡 أمر ping - اختبار سرعة الاتصال
        if msg in ["ping", "بينج"]:
            ping_ms = await self.get_ping()
            if ping_ms is not None:
                await self.highrise.chat(f"🏓 Ping: {ping_ms}ms")
            else:
                await self.highrise.chat("❌ فشل قياس البينج")
            return
        
        # ⏰ أمر uptime - عرض مدة تشغيل البوت
        if msg in ["uptime", "وقت_التشغيل", "runtime"]:
            uptime_str = await self.get_uptime()
            await self.highrise.chat(f"⏰ Bot uptime: {uptime_str}")
            return
        
        # 🔍 أمر info - معلومات عن مستخدم
        if msg.startswith(("info ", "معلومات ")):
            parts = message.split()
            if len(parts) < 2:
                await self.highrise.chat("❌ استخدم: info @username أو info اسم_المستخدم")
                return
            
            target_username = parts[1].lstrip("@")
            user_info = await self.get_user_info(target_username)
            
            if user_info:
                info_text = (
                    f"👤 معلومات @{user_info['username']}:\n"
                    f"🆔 User ID: {user_info['user_id']}\n"
                    f"📍 Position: {user_info['position']}\n"
                    f"⭐ Role: {user_info['roles']}"
                )
                await self.highrise.chat(info_text)
            else:
                await self.highrise.chat(f"❌ لم يتم العثور على @{target_username}")
            return
        
        # 💬 أمر say - البوت يتكلم بالهمس فقط
        if msg.startswith("say "):
            if not await self.is_user_allowed(user):
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للأدمن فقط.")
                return

            say_message = message[4:].strip()  # إزالة "say " من البداية

            if say_message:
                await self.highrise.send_whisper(user.id, say_message)
            else:
                await self.highrise.send_whisper(user.id, "❌ اكتب رسالة بعد say")
            return

        
        # 📧 أمر invite - إرسال دعوة للروم
        if msg.startswith("invite"):
            if not await self.is_user_allowed(user):
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للأدمن فقط.")
                return

            # جلب معلومات الروم الحالية
            try:
                # إرسال دعوة لكل الأشخاص في contact_list
                global contact_list
                if len(contact_list) == 0:
                    await self.highrise.send_whisper(user.id, "❌ قائمة الاتصال فارغة.")
                    return

                sent_count = 0
                failed_count = 0
                
                # رسالة الدعوة
                invite_msg = msg[6:].strip() if len(msg) > 6 else "تعال انضم إلينا في الروم! 🎉"
                
                for username in contact_list:
                    try:
                        # البحث عن المستخدم في الروم
                        room_users = await self.highrise.get_room_users()
                        target_user = None
                        for u, _ in room_users.content:
                            if u.username.lower() == username.lower():
                                target_user = u
                                break
                        
                        if target_user:
                            # إرسال رسالة دعوة في الخاص
                            await self.highrise.send_whisper(target_user.id, f"📧 دعوة من الروم:\n{invite_msg}")
                            sent_count += 1
                            await asyncio.sleep(0.5)  # تجنب الضغط الزائد
                    except Exception as e:
                        print(f"⚠️ فشل إرسال دعوة إلى {username}: {e}")
                        failed_count += 1
                
                await self.highrise.chat(f"✅ تم إرسال {sent_count} دعوة من أصل {len(contact_list)}")
                if failed_count > 0:
                    await self.highrise.send_whisper(user.id, f"⚠️ فشل إرسال {failed_count} دعوة")
                    
            except Exception as e:
                await self.highrise.send_whisper(user.id, f"❌ خطأ في إرسال الدعوات: {str(e)}")
                print(f"Error in invite command: {e}")
            return

        # 📢 أمر spam - تشغيل السبام
        if msg.startswith("spam "):
            if not await self.is_user_allowed(user):
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للأدمن فقط.")
                return

            spam_text = msg[5:].strip()
            if not spam_text:
                await self.highrise.send_whisper(user.id, "❌ اكتب رسالة بعد spam")
                return

            # إيقاف سبام قديم لو موجود
            if self.spam_task:
                self.is_spamming = False
                self.spam_task.cancel()
                self.spam_task = None

            # تشغيل سبام جديد
            self.is_spamming = True
            self.spam_task = asyncio.create_task(self.spam_message(spam_text, delay=1.5))
            await self.highrise.chat(f"📢 بدأ السبام: {spam_text}")
            return


        # 🛑 أمر stop - إيقاف السبام والمتابعة
        if msg.strip().lower() in ["stop", "ستوب", "توقف", "إيقاف"]:
            stopped_something = False
            
            if self.is_spamming:
                self.is_spamming = False
                if self.spam_task:
                    self.spam_task.cancel()
                    try:
                        await asyncio.sleep(0.1)
                    except:
                        pass
                    self.spam_task = None
                await self.highrise.chat("🛑 تم إيقاف السبام")
                stopped_something = True
            
            if self.is_following:
                self.is_following = False
                if self.follow_task:
                    self.follow_task.cancel()
                    try:
                        await asyncio.sleep(0.1)
                    except:
                        pass
                    self.follow_task = None
                await self.highrise.chat("🛑 تم إيقاف المتابعة")
                stopped_something = True
            
            if not stopped_something:
                await self.highrise.chat("⚠️ لا يوجد سبام أو متابعة شغالة الآن")
            return


        
       
        
       
        # 🧭 أمر follow - متابعة مستخدم أو إيقاف المتابعة
        if msg.startswith(("الحق", "اتبع", "follow")):
            if not await self.is_user_allowed(user):
                await self.highrise.send_whisper(user.id, "❌ هذا الأمر مخصص للأدمن فقط.")
                return

            parts = message.split()

            # لو كتب "follow stop" → يوقف المتابعة
            if len(parts) >= 2 and parts[1].lower() == "stop":
                if self.is_following:
                    self.is_following = False
                    if self.follow_task:
                        self.follow_task.cancel()
                        self.follow_task = None
                    await self.highrise.chat("🛑 تم إيقاف المتابعة")
                else:
                    await self.highrise.chat("⚠️ لا يوجد متابعة شغالة")
                return

            # لو مفيش مستخدم مستهدف
            if len(parts) < 2:
                await self.highrise.chat("❌ استخدم: follow @username أو follow stop")
                return

            target_username = parts[1].lstrip("@")

            # إلغاء أي متابعة سابقة
            if self.follow_task:
                self.follow_task.cancel()
                self.is_following = False

            # بدء متابعة جديدة
            self.follow_task = asyncio.create_task(self.follow_user(target_username))
            await self.highrise.chat(f"📍 بدء متابعة @{target_username}")
            return

        
        # ❤️ أمر التفاعل بالقلوب (h أو heart)
        if msg.lower().startswith(("h", "heart", "w", "wave", "c", "clap", "k", "wink", "t", "thumbs")):
            parts = msg.split()

            # 🗺️ ربط الحروف بالأوامر
            mapping = {
                "h": "heart",
                "heart": "heart",
                "w": "wave",
                "wave": "wave",
                "c": "clap",
                "clap": "clap",
                "k": "wink",
                "wink": "wink",
                "t": "thumbs",
                "thumbs": "thumbs"
            }

            command = mapping.get(parts[0].lower(), "heart")
            target = None
            count = 3  # الافتراضي

            # 🧮 تحليل الرسالة
            if len(parts) >= 2:
                # لو الثاني رقم → عدد
                if parts[1].isdigit():
                    count = int(parts[1])
                # لو الثاني اسم مستخدم
                elif parts[1].startswith("@"):
                    target = parts[1][1:]
                    # لو الثالث رقم
                    if len(parts) >= 3 and parts[2].isdigit():
                        count = int(parts[2])

            # 🧍‍♂️ إرسال لشخص محدد
            if target:
                target_user = await self.get_user_by_username(self.highrise, target)
                if not target_user:
                    await self.highrise.send_whisper(user.id, f"❌ لم يتم العثور على المستخدم @{target}.")
                    return

                for _ in range(count):
                    await self.highrise.react(cast(Literal["clap", "heart", "thumbs", "wave", "wink"], command), target_user.id)
                    await asyncio.sleep(0.1)

                await self.highrise.chat(f"💖 تم إرسال {count} × {command} إلى @{target_user.username}")
                return

            
            # 🌍 إرسال للجميع (بدون البوت نفسه)
            users_response = await self.highrise.get_room_users()
            users = users_response.content
            sent = 0
            for u, _ in users:
                
                if "bot" in u.username.lower():
                    continue
                if u.id == self.my_user_id:  # ← يتجاهل نفسه هنا ✅
                    continue
                for _ in range(count):
                    try:
                        await self.highrise.react(cast(Literal["clap", "heart", "thumbs", "wave", "wink"], command), u.id)
                        await asyncio.sleep(0.1)
                    except Exception as e:
                        print(f"⚠️ فشل في إرسال {command} إلى {u.username}: {e}")
                sent += 1

            await self.highrise.chat(f"💞 تم إرسال {count} × {command} إلى {sent} مستخدم (بدون بوتات).")
            return





    async def on_message(self, user_id: str, conversation_id: str, is_new_conversation: bool) -> None:
        response = await self.highrise.get_messages(conversation_id)

        if isinstance(response, GetMessagesRequest.GetMessagesResponse):
            message = response.messages[0].content.strip()
            message_lower = message.lower()
            
            # 📞 إضافة المرسل إلى قائمة الاتصال
            try:
                room_users_response = await self.highrise.get_room_users()
                room_users = room_users_response.content
                sender_user = None
                for u, _ in room_users:
                    if u.id == user_id:
                        sender_user = u
                        break
                
                if sender_user:
                    global contact_list
                    is_new_contact = sender_user.username.lower() not in contact_list
                    
                    if is_new_contact:
                        contact_list.add(sender_user.username.lower())
                        save_contact_list(contact_list)
                        print(f"📞 أضيف {sender_user.username} إلى قائمة الاتصال")
                        
                        # رسالة ترحيبية للمستخدم الجديد
                        welcome_dm = (
                            f"👋 مرحباً @{sender_user.username}!\n\n"
                            "🤖 أنا بوت الروم بذكاء اصطناعي، يمكنني مساعدتك في:\n\n"
                            "📜 اكتب 'commands' أو 'اوامر' → لعرض قائمة الأوامر\n"
                            "📋 اكتب 'rules' أو 'قوانين' → لعرض قوانين الروم\n"
                            "🤖 اكتب أي سؤال وسأرد عليك بذكاء!\n\n"
                            "💡 نصيحة: يمكنك إرسال أي سؤال وسأحاول مساعدتك!\n"
                        )
                        await self.highrise.send_message(conversation_id, welcome_dm)
                        return  # عدم معالجة باقي الرسالة
                        
            except Exception as e:
                print(f"⚠️ خطأ في تحديث قائمة الاتصال: {e}")
                sender_user = None

            # 🤖 الرد الذكي على أي رسالة عادية (ليست أمر محدد)
            # تحقق أولاً من الأوامر المحددة
            if not any(message_lower.startswith(cmd) for cmd in ["say ", "1 ", "setwelcome", "outfit", "commands", "اوامر", "rules", "قوانين"]):
                # إذا كانت رسالة عادية، رد بذكاء
                sender_username = sender_user.username if sender_user else "Friend"
                ai_response = self.generate_ai_response(message, sender_username)
                await self.highrise.send_message(conversation_id, ai_response)
                return

            if message.startswith("say ") or message.startswith("1 "):
                try:
                    # التحقق أن المستخدم لديه صلاحيات
                    if not await self.is_user_allowed(sender_user):
                        if sender_user:
                            await self.highrise.send_whisper(sender_user.id, "❌ هذا الأمر مخصص للأدمن فقط.")
                        return

                    # استخراج النص
                    if message.startswith("say "):
                        say_text = message[4:].strip()
                    else:
                        say_text = message[2:].strip()

                    if not say_text:
                        if sender_user:
                            await self.highrise.send_whisper(sender_user.id, "❌ اكتب رسالة بعد say أو 1")
                        return

                    # إرسال الرسالة في الروم فقط
                    await self.highrise.chat(say_text)

                    # ❌ بدون أي رد في الهمس
                    return

                except Exception as e:
                    print(f"⚠️ خطأ في أمر say عبر الهمس: {e}")
                    # الأفضل عدم الرد حتى لو حصل error ولكن لو عايز تضيف رد حطها هنا
                    return


            

           

                # أمر تغيير اللغة
            if message.startswith("setwelcome"):
                    parts = message.split(" ")
                    if len(parts) == 2 and parts[1] in ["ar", "en"]:
                        self.welcome_lang = parts[1]
                        self.save_settings()  # نحفظ التغيير
                        lang_name = "العربية 🇪🇬" if parts[1] == "ar" else "English 🇺🇸"
                        await self.highrise.send_message(conversation_id, f"✅ تمت تغيير لغة الترحيب إلى {lang_name} وتم حفظها 💾")
                    else:
                        await self.highrise.send_message(conversation_id, "❌ استخدم: setwelcome ar أو setwelcome en")


            
            
            
            
            # 📜 قوانين وتعليمات الروم
            if message in ["قوانين", "rules", "تعليمات", "قانون"]:
                rules_text = (
                    "📜 **قوانين وتعليمات الروم** 📜\n"
                    "━━━━━━━━━━━━━━━━━━━\n\n"
                    
                    "✅ **المسموح:**\n"
                    "• الاحترام المتبادل بين الجميع\n"
                    "• استخدام الرقصات والتفاعلات\n"
                    "• المحادثات الودية واللطيفة\n"
                    "• طلب المساعدة من المشرفين\n"
                    "• الاستمتاع بالوقت مع الأصدقاء\n\n"
                    
                    "❌ **الممنوع:**\n"
                    "• التنمر أو الإساءة للآخرين\n"
                    "• السبام الزائد في الشات\n"
                    "• استخدام ألفاظ نابية أو مسيئة\n"
                    "• مضايقة الأعضاء الآخرين\n"
                    "• طلب معلومات شخصية من الآخرين\n\n"
                    
                    "⚠️ **عقوبات المخالفة:**\n"
                    "• تحذير شفوي (المرة الأولى)\n"
                    "• كتم مؤقت (المرة الثانية)\n"
                    "• طرد من الروم (المرة الثالثة)\n"
                    "• باند دائم (في حالة المخالفات الخطيرة)\n\n"
                    
                    "ℹ️ **معلومات مهمة:**\n"
                    "• اكتب 'commands' أو 'اوامر' لعرض أوامر البوت\n"
                    "• المشرفون متواجدون للمساعدة دائماً\n"
                    "• أي استفسار، تواصل مع الإدارة\n\n"
                    
                    "━━━━━━━━━━━━━━━━━━━\n"
                    "🤖 **البوت:** @q.xx\n"
                )
                await self.highrise.send_message(conversation_id, rules_text)
                return

            if message in ["اوامر", "commands"]:
                # 🔹 القائمة العربية
                help_text_ar = (
                    "🎛️ **قائمة أوامر البوت المتكاملة** 🎛️\n"
                    "━━━━━━━━━━━━━━━━━━━\n\n"

                    "💃 **أوامر الرقص:**\n"
                    "🕺 /emote → عرض جميع الرقصات\n"
                    "🔁 /loop <رقم أو اسم> → تشغيل رقصة متكررة\n"
                    "✨ /dance <رقم أو اسم> → رقصة لمرة واحدة\n"
                    "🎲 /random → رقصة عشوائية\n"
                    "👯 /loopall <رقصة> → رقصة جماعية للجميع\n"
                    "🛑 /stop → إيقاف الرقصة الحالية\n\n"

                    

                    "🧭 **أوامر التنقل (Teleport):**\n"
                    "📍 add f1/f2/f3/f4 → حفظ موقعك الحالي\n"
                    "🚶 f1/f2/f3/f4 → الانتقال للموقع المحفوظ\n"
                    "🧍‍♂️ go @user أو عند @user → الذهاب لمكان مستخدم\n"
                    "🧲 هات @user أو b @user → سحب المستخدم إليك\n"
                    "🔄 switch @user → تبديل المكان مع مستخدم\n"
                    "⚙️ settele <rank> → حفظ موقع رتبة (vip/mod/admin/owner)\n"
                    "💫 vip / mod / admin / owner → الذهاب لمكان الرتبة\n"
                    "💫 vip / mod / admin / owner @user → نقل شخص إلى موقع الرتبة\n"
                    "🗺️ add → حفظ موقعك العام\n"
                    "🗺️ go → الانتقال لموقعك المحفوظ\n\n"

                    "🧷 **أوامر التثبيت:**\n"
                    "📌 fix @user → تثبيت مستخدم\n"
                    "🔓 unfix @user → فك التثبيت\n"
                    

                    "💬 **أوامر الترحيب (Welcome):**\n"
                    "🎉 /welcome → ترحيب عشوائي\n"
                    "🪄 addswm @user <رسالة> → إضافة ترحيب مخصص\n"
                    "❌ removeaddswm @user أو remove swm @user → حذف الترحيب\n"
                    "📜 listswm → عرض الترحيبات\n"
                    "⚙️ setwelcome <رسالة> → تعيين رسالة الترحيب العامة\n\n"

                    "💸 **أوامر الجولد (Gold):**\n"
                    "💰 autotip <قيمة> <مدة> → توزيع تلقائي\n"
                    "⏹️ autotip stop → إيقاف التوزيع\n"
                    "📤 rtip @user <قيمة> → إرسال جولد لشخص\n"
                    "💎 tipme <قيمة> → إرسال جولد لصاحب البوت\n\n"

                    "🚫 **أوامر الإدارة (Moderation):**\n"
                    "⛔ kick @user → طرد مستخدم\n"
                    "🔨 ban @user [مدة] → حظر مستخدم\n"
                    "♻️ unban @user → فك الحظر\n"
                    "🔇 mute @user [مدة] → كتم مستخدم\n"
                    "🔊 unmute @user → فك الكتم\n"
                    "📋 banlist → قائمة المحظورين\n\n"

                    "⭐ **أوامر VIP:**\n"
                    "🌟 add vip @user → إضافة VIP\n"
                    "🚫 remove vip @user → إزالة VIP\n"
                    "🧹 clear vip → حذف جميع VIP\n"
                    "🔓 allow vip @user → السماح لـ VIP معين\n"
                    "🚫 remove allow vip @user → إزالة VIP المسموح\n"
                    "📜 list allow vip → عرض المسموحين\n\n"

                    "👑 **أوامر الأدمن:**\n"
                    "🧰 add_admin @user → إضافة أدمن للبوت\n"
                    "❌ remove_admin @user → إزالة أدمن\n"
                    "📜 list_admin → عرض الأدمنز\n\n"

                    "❤️ **تفاعلات سريعة:**\n"
                    "💓 h @user → قلب\n"
                    "👋 w @user → تلويحة\n"
                    "👏 c @user → تصفيق\n"
                    "😉 k @user → غمزة\n"
                    "👍 t @user → لايك\n\n"

                    "🧠 **أوامر إضافية:**\n"
                    "📧 invite [رسالة] → إرسال دعوة للروم لقائمة الاتصال\n"
                    "💬 say <رسالة> → البوت يتكلم في الروم\n"
                    "📢 spam <رسالة> → تكرار رسالة باستمرار\n"
                    "🛑 stop → إيقاف السبام/المتابعة\n"
                    "📍 follow @user → متابعة مستخدم\n"
                    "🏓 ping → فحص سرعة الاتصال\n"
                    "⏰ uptime → عرض مدة تشغيل البوت\n"
                    "ℹ️ info @user → معلومات عن مستخدم\n"
                    "👥 users → عرض الموجودين في الروم\n"
                    "🗑️ del تحت/فوق/نص → حذف مكان محفوظ\n"
                    "📜 commands أو اوامر → عرض هذه القائمة مجددًا\n"
                    "━━━━━━━━━━━━━━━━━━━\n"
                    "🤖 **تم تطوير البوت بواسطة:** @q.xx\n"
                )

                # 🔹 القائمة الإنجليزية
                help_text_en = (
                    "📋 **Bot Commands List:**\n"
                    "━━━━━━━━━━━━━━━━━━━\n\n"

                    "🕺 **Dance Commands:**\n"
                    "/emote → Show all dances\n"
                    "/loop <number or name> → Loop a dance\n"
                    "/dance <number or name> → Single dance\n"
                    "/random → Random dance\n"
                    "/loopall <dance> → Make everyone dance\n"
                    "/stop → Stop the current dance\n\n"

                    "👕 **Outfit Commands:**\n"
                    "equip @user → Copy user's outfit\n"
                    "equip goth/angel → Preset outfit\n"
                    "equip all → Apply bot outfit to all\n"
                    "delequip → Remove outfit\n"
                    "changeoutfit → Reset outfit\n\n"

                    "🧭 **Teleport Commands:**\n"
                    "add f1/f2/f3/f4 → Save position\n"
                    "go @user → Go to user\n"
                    "bring @user → Bring user to you\n"
                    "switch @user → Swap position\n"
                    "settele <rank> → Save rank spot\n"
                    "vip/mod/admin/owner → Go to rank spot\n"
                    "vip/mod/admin/owner @user → Move user to rank spot\n\n"

                    "🧷 **Fix Commands:**\n"
                    "fix @user → Fix user\n"
                    "unfix @user → Unfix user\n"
                    "fix all → Fix everyone\n"
                    "unfix all → Unfix everyone\n\n"

                    "💬 **Welcome Commands:**\n"
                    "/welcome → Random welcome\n"
                    "addswm @user <message> → Add custom welcome\n"
                    "removeaddswm @user → Remove welcome\n"
                    "listswm → Show welcomes\n"
                    "setwelcome <message> → Set global welcome\n\n"

                    "💸 **Gold Commands:**\n"
                    "autotip <amount> <delay> → Auto tipping\n"
                    "autotip stop → Stop tipping\n"
                    "rtip @user <amount> → Send gold\n"
                    "tipme <amount> → Tip the bot owner\n\n"

                    "🚫 **Moderation:**\n"
                    "kick @user → Kick user\n"
                    "ban @user → Ban user\n"
                    "unban @user → Unban user\n"
                    "mute @user → Mute user\n"
                    "unmute @user → Unmute user\n"
                    "banlist → Show banned users\n\n"

                    "⭐ **VIP Commands:**\n"
                    "add vip @user → Add VIP\n"
                    "remove vip @user → Remove VIP\n"
                    "clear vip → Clear all VIPs\n"
                    "allow vip @user → Allow VIP user\n"
                    "remove allow vip @user → Remove allowed VIP\n"
                    "list allow vip → Show allowed VIPs\n\n"

                    "👑 **Admins:**\n"
                    "add_admin @user → Add admin\n"
                    "remove_admin @user → Remove admin\n"
                    "list_admin → List admins\n\n"

                    "❤️ **Reactions:**\n"
                    "h/w/c/k/t @user → Heart, Wave, Clap, Wink, Like\n\n"

                    "🧠 **Extras:**\n"
                    "/refresh → Refresh room data\n"
                    "/refreshowner → Refresh owner\n"
                    "users → Show users\n"
                    "commands / اوامر → Show this list\n"
                    "━━━━━━━━━━━━━━━━━━━\n"
                    "🤖 **Developed by:** @q.xx\n"
                )

                # 🔹 اختيار اللغة
                help_text = help_text_ar if message == "اوامر" else help_text_en

                # ✂️ تقسيم النص إلى أجزاء صغيرة لتفادي الخطأ
                chunks = [help_text[i:i + 800] for i in range(0, len(help_text), 800)]
                for chunk in chunks:
                    await self.highrise.send_message(conversation_id, chunk)








   



        


           





    async def on_tip(self, sender: User, receiver: User, tip: CurrencyItem | Item) -> None:
        # 📞 إضافة المرسل إلى قائمة الاتصال
        try:
            global contact_list
            if sender.username.lower() not in contact_list:
                contact_list.add(sender.username.lower())
                save_contact_list(contact_list)
                print(f"📞 أضيف {sender.username} إلى قائمة الاتصال (عبر tip)")
        except Exception as e:
            print(f"⚠️ خطأ في تحديث قائمة الاتصال: {e}")
        
        if receiver.id == self.my_user_id:
            tip_amount = getattr(tip, "amount", 0)

            if tip_amount < 10:
                await self.highrise.send_whisper(sender.id, "❌ لتفعيل VIP يجب إرسال 10 جولد دفعة واحدة.")
                return

            # تفعيل VIP إذا تم الدفع 10 جولد
            if "vip" not in self.teleport_roles:
                await self.highrise.send_whisper(sender.id, "❌ لم يتم تحديد موقع VIP بعد.")
                return

            # تفعيل VIP ونقل المستخدم
            try:
                await self.highrise.teleport(sender.id, self.teleport_roles["vip"])
            except Exception as e:
                print("❌ خطأ أثناء النقل:", e)
                await self.highrise.send_whisper(sender.id, "❌ حدث خطأ أثناء نقلك لموقع VIP.")
                return

            await self.highrise.chat(f"🎉 تم تفعيل VIP لـ {sender.username} بنجاح!")
        else:
            # تبرع عادي لشخص آخر
            tip_amount = getattr(tip, "amount", 0)
            msg = f"💸 {sender.username} أرسل {tip_amount} جولد إلى {receiver.username}."
            await self.highrise.chat(msg)
        

                
    

    async def run(self):
        from highrise.__main__ import BotDefinition as HighriseBotDefinition, main as highrise_main
        
        definitions = [
            HighriseBotDefinition(
                self,
                "660f57a146d9346f3ae86670",
                "6f1c642649160120f2ad1cdf1cb2e3eaf4a1aa323860d20eae5e47fce0f51aae"
            )
        ]
        
        await highrise_main(definitions)

        



keep_alive()

if __name__ == "__main__":
        import asyncio
        import random
        import traceback
        
        bot_instance = MyBot()
        load_custom_welcomes()
        


        # 🔄 Loop مع Auto-Reconnect و Exponential Backoff
        retry_count = 0
        max_wait = 300  # 5 دقائق كحد أقصى
        
        while True:
            try:
                print(f"🚀 Starting bot (attempt {retry_count + 1})...")
                asyncio.run(bot_instance.run())
                # Reset retry count on successful run
                retry_count = 0
            except KeyboardInterrupt:
                print("\n⛔ Bot stopped by user")
                break
            except Exception as e:
                retry_count += 1
                # Exponential backoff: 5s, 10s, 20s, 40s, ... up to max_wait
                base_wait = min(5 * (2 ** (retry_count - 1)), max_wait)
                # Add jitter to avoid thundering herd
                jitter = random.uniform(0, base_wait * 0.3)
                wait_time = base_wait + jitter
                
                print(f"❌ الاتصال انقطع (المحاولة {retry_count})")
                print(f"📊 Error: {type(e).__name__}: {str(e)}")
                traceback.print_exc()
                print(f"⏳ Reconnecting in {wait_time:.1f} seconds...")
                
                time.sleep(wait_time)
                
                # Reset retry count on first successful connection after failures
                if retry_count > 5:
                    print("🔄 Reinitializing bot instance after multiple failures...")
                    bot_instance = MyBot()
                
                continue