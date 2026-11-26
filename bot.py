#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ====================================================================
# 🔒 Ehab Al-Houbani : @Y_20_20 | Unified Paid Host & Security Bot
# ====================================================================

import subprocess
import sys
import os
import json
import threading
import time
import random
import string
import re
import ast
import requests
import zipfile
import hashlib
import base64
import shutil
import sqlite3
import uuid
import logging
import psutil
import platform
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from html import escape
from urllib.parse import quote

# ============ التحقق التلقائي وتثبيت الحزم المطلوبة بأقصى سرعة ============
required_modules = {
    "telebot": "pyTelegramBotAPI",
    "requests": "requests",
    "Crypto": "pycryptodome",
    "bs4": "beautifulsoup4",
    "psutil": "psutil",
    "flask": "Flask",
    "werkzeug": "Werkzeug",
}
missing_packages = []

for module, package in required_modules.items():
    try:
        __import__(module)
    except ImportError:
        missing_packages.append(package)

if missing_packages:
    print(f"📦 جاري تثبيت الحزم المفقودة: {missing_packages}")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing_packages)
        print("✅ تم التثبيت بنجاح.")
    except subprocess.CalledProcessError as e:
        print(f"❌ فشل التثبيت: {e}")
        sys.exit(1)

import telebot
from telebot import types
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
from bs4 import BeautifulSoup
from flask import Flask, request, send_from_directory, jsonify

try:
    import docker
except ImportError:
    docker = None

# ============ إعدادات القنوات والمتغيرات المطلوبة ============

CHANNEL_EHAB_ME = "-1002370397883"
CHANNEL_EHAB_LINK = "https://t.me/ehabsms7"
user_bot = "T90T0BOT"

DEV_TELEGRAM = "https://t.me/Y_20_20"
WEBAPP_URL = os.environ.get("WEBAPP_URL", "https://e-10e.onrender.com").rstrip("/")
RENDER_EXTERNAL_URL = os.environ.get("RENDER_EXTERNAL_URL", "https://e-10e.onrender.com").rstrip("/")
RENDER_PORT = int(os.environ.get("PORT", "10000"))

FIRE_EFFECT_ID = "5104841245755180586"

TOKEN = os.environ.get("BOT_TOKEN", "8921078183:AAENKizzc9GisNMDf6saTaxzXdF_-WCU3qY")
BOT_TOKEN = TOKEN
ADMIN_ID = int(os.environ.get("ADMIN_ID", "1002670694"))
BANS = {}
VIP = {}
USERS = {}
STATS = {"total_consumed": 0}

# ============ المسارات والمجلدات الموحدة والمعزولة ============

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUNNING_DIR = os.path.join(BASE_DIR, "active_bots")
LOGS_DIR = os.path.join(BASE_DIR, "bot_logs")
LOGS_FOLDER = LOGS_DIR
DB_DIR = os.path.join(BASE_DIR, "database")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
STORE_DIR = os.path.join(BASE_DIR, "store_files")
THUMBS_DIR = os.path.join(ASSETS_DIR, "thumbs")
MARKET_DIR = os.path.join(BASE_DIR, "market")
ENV_DIR = os.path.join(BASE_DIR, "bot_environments")
ENCRYPTED_DIR = os.path.join(BASE_DIR, "encrypted_files")
DOWNLOAD_DIR = os.path.join(BASE_DIR, "downloads")
UPLOAD_DIR = os.path.join(BASE_DIR, "upload_bots")
UPLOAD_FOLDER = UPLOAD_DIR
SUSPICIOUS_DIR = os.path.join(BASE_DIR, "suspicious_files")
BACKUPS_DIR = os.path.join(BASE_DIR, "backups")
DEPS_CACHE_DIR = os.path.join(BASE_DIR, "deps_cache")
CACHE_FOLDER = DEPS_CACHE_DIR

# تخزين منفصل تماماً لكل نوع لغة ولكل مستخدم داخلها
ISOLATED_ROOT = os.path.join(BASE_DIR, "isolated_storage")
TYPE_STORAGE_DIRS = {
    "py": os.path.join(ISOLATED_ROOT, "py"),
    "php": os.path.join(ISOLATED_ROOT, "php"),
    "html": os.path.join(ISOLATED_ROOT, "html"),
    "js": os.path.join(ISOLATED_ROOT, "js"),
}

for _d in [
    RUNNING_DIR, LOGS_DIR, DB_DIR, ASSETS_DIR, STORE_DIR, THUMBS_DIR,
    MARKET_DIR, ENV_DIR, ENCRYPTED_DIR, DOWNLOAD_DIR, UPLOAD_DIR,
    SUSPICIOUS_DIR, BACKUPS_DIR, DEPS_CACHE_DIR, ISOLATED_ROOT,
    *TYPE_STORAGE_DIRS.values(),
]:
    os.makedirs(_d, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOGS_DIR, "host.log"), encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("ai_repair")

bot = telebot.TeleBot(TOKEN, threaded=True, num_threads=16, parse_mode="HTML")
bg_executor = ThreadPoolExecutor(max_workers=12)
web_app = Flask(__name__)

# ============ إعدادات Docker والاستضافة المعزولة والحماية ============
DOCKER_ENABLED = os.environ.get("DOCKER_ENABLED", "0").strip().lower() in ("1", "true", "yes", "on")
DOCKER_IMAGE = os.environ.get("DOCKER_IMAGE", "python:3.11-slim")
DOCKER_NODE_IMAGE = os.environ.get("DOCKER_NODE_IMAGE", "node:20-slim")
DOCKER_PHP_IMAGE = os.environ.get("DOCKER_PHP_IMAGE", "php:8.2-cli")
DOCKER_MEMORY_LIMIT = os.environ.get("DOCKER_MEMORY_LIMIT", "512m")
DOCKER_CPU_LIMIT = float(os.environ.get("DOCKER_CPU_LIMIT", "1.0"))
DOCKER_PIDS_LIMIT = int(os.environ.get("DOCKER_PIDS_LIMIT", "128"))
DOCKER_NETWORK = os.environ.get("DOCKER_NETWORK", "bridge")
DOCKER_ISOLATED_NET = os.environ.get("DOCKER_ISOLATED_NET", "ehab_isolated_net")
DOCKER_ISOLATED_SUBNET = os.environ.get("DOCKER_ISOLATED_SUBNET", "172.28.0.0/16")
DOCKER_LABEL = os.environ.get("DOCKER_LABEL", "ehab_bot_host")
PROTECTION_LEVEL = os.environ.get("PROTECTION_LEVEL", "high").lower()

E = {
    "edit": "5206607081334906820",
    "sparkles": "5260416304224936047",
    "terminal": "5258011929992802524",
    "rocket": "5282843764451195532",
    "warning": "5447644880824181073",
    "check": "5206607081334906820",
}

MAX_LOG_SIZE_KB = 512
_ipinfo = {"t": 0, "data": None}
bot_scripts = {}
running_processes = {}

USERS_DB = os.path.join(DB_DIR, "users.json")
FILES_DB = os.path.join(DB_DIR, "files.json")
SETTINGS_DB = os.path.join(DB_DIR, "settings.json")
STORE_DB = os.path.join(DB_DIR, "store.json")
ADMINS_DB = os.path.join(DB_DIR, "admins.json")
MARKET_DB = os.path.join(DB_DIR, "market.json")
SECURITY_DB = os.path.join(DB_DIR, "security.json")
ROUTES_DB = os.path.join(DB_DIR, "routes.json")
ACTIVITY_LOG_DB = os.path.join(LOGS_DIR, "activity.log")
PURCHASES_DB_PATH = os.path.join(DB_DIR, "purchases.db")

db_lock = threading.Lock()
_state_lock = threading.RLock()
cancel_states = {}
last_bot_messages = {}
active_processes = {}
admin_steps = {}
PENDING = {}
USER_STEPS = {}

# ============ إعدادات وتكامل محرك الذكاء الاصطناعي Ptero.pro المحدث ============
HOME_URL = "https://ptero.pro"
CHAT_URL = f"{HOME_URL}/wp-json/mlp/v1/chat-stream"

MODELS = {
    "1": {"id": "ling-3.0-flash",               "name": "Ling 3.0 Flash"},
    "2": {"id": "deepseek-v4.1-flash:free",     "name": "DeepSeek v4.1 Flash"},
    "3": {"id": "minimax-m3.1-flash:runware",   "name": "MiniMax M3.1 Flash"},
    "4": {"id": "glm-5.3-flash",                "name": "GLM 5.3 Flash"},
    "5": {"id": "qwen3.7-flash:minirouter",     "name": "Qwen 3.7 Flash"},
}

DEFAULT_MODEL_ID = "ling-3.0-flash"
FALLBACK_MODELS = [
    "deepseek-v4.1-flash:free",
    "minimax-m3.1-flash:runware",
    "glm-5.3-flash",
    "qwen3.7-flash:minirouter",
    "ling-3.0-flash:free",
]

MAX_SOURCE_BYTES = 20 * 1024 * 1024
MAX_OUTPUT_BYTES = 20 * 1024 * 1024

_USER_AGENT = (
    "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
)


class RepairServiceError(RuntimeError):
    """Raised when the selected external AI service cannot process a file."""


def fetch_real_session(retries=2):
    for attempt in range(retries):
        session = requests.Session()
        headers = {
            "User-Agent": _USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "ar-EG,ar;q=0.9,en-US;q=0.8,en;q=0.7",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }
        try:
            response = session.get(HOME_URL, headers=headers, timeout=25)
            if response.status_code != 200:
                if attempt < retries - 1:
                    time.sleep(1)
                    continue
                return None

            html = response.text
            nonce = None
            patterns = [
                r"var\s+nonce\s*=\s*[\"']([a-f0-9]{8,64})[\"']",
                r"[\"']nonce[\"']\s*:\s*[\"']([a-f0-9]{8,64})[\"']",
                r"data-referral-nonce=[\"']([a-f0-9]{8,64})[\"']",
                r"x-wp-nonce[\"']?\s*[:=]\s*[\"']([a-f0-9]{8,64})[\"']",
                r"wp_nonce[\"']?\s*[:=]\s*[\"']([a-f0-9]{8,64})[\"']",
                r"mlp_nonce[\"']?\s*[:=]\s*[\"']([a-f0-9]{8,64})[\"']",
                r"data-nonce=[\"']([a-f0-9]{8,64})[\"']",
            ]

            for pattern in patterns:
                match = re.search(pattern, html, re.IGNORECASE)
                if match:
                    nonce = match.group(1)
                    break

            if not nonce and BeautifulSoup:
                soup = BeautifulSoup(html, "html.parser")
                for script in soup.find_all("script"):
                    text = script.get_text() or ""
                    if "nonce" in text:
                        match = re.search(r"[\"']([a-f0-9]{10})[\"']", text)
                        if match:
                            nonce = match.group(1)
                            break

            if not nonce:
                for script in re.findall(r"<script\b[^>]*>(.*?)</script\s*>", html, re.I | re.S):
                    if "nonce" in script.lower():
                        match = re.search(r"""["']([a-f0-9]{10})["']""", script, re.I)
                        if match:
                            nonce = match.group(1)
                            break

            if not nonce:
                if attempt < retries - 1:
                    time.sleep(1)
                    continue
                return None

            guest_token = None
            for cookie in session.cookies:
                if any(k in cookie.name.lower() for k in ["mlp", "guest", "token"]):
                    guest_token = cookie.value
                    break

            if not guest_token:
                match = re.search(r"guest[_-]?token[\"']?\s*[:=]\s*[\"']([a-f0-9]+)[\"']", html, re.IGNORECASE)
                guest_token = match.group(1) if match else uuid.uuid4().hex

            return {
                "session": session,
                "nonce": nonce,
                "guest_token": guest_token,
                "conversation_id": str(uuid.uuid4()),
            }
        except Exception as ex:
            logger.warning(f"fetch_real_session error (attempt {attempt + 1}): {ex}")
            if attempt < retries - 1:
                time.sleep(1)

    return None


def chat_with_model(model_id, user_message, session_data, model_display_name="AI", stream_print=False):
    payload = {
        "message": user_message,
        "model": model_id,
        "conversation_id": session_data["conversation_id"],
        "attachments": [],
        "history": [],
        "lang": "ar",
        "github_repo": "",
        "mode": "quick",
    }

    headers = {
        "User-Agent": _USER_AGENT,
        "Accept-Encoding": "gzip, deflate",
        "Content-Type": "application/json",
        "sec-ch-ua-platform": '"Android"',
        "sec-ch-ua": '"Chromium";v="120", "Google Chrome";v="120"',
        "sec-ch-ua-mobile": "?1",
        "x-wp-nonce": session_data["nonce"],
        "x-mlp-guest-token": session_data["guest_token"],
        "x-mlp-guest-username": f"user_{session_data['conversation_id'][:6]}",
        "origin": HOME_URL,
        "sec-fetch-site": "same-origin",
        "sec-fetch-mode": "cors",
        "sec-fetch-dest": "empty",
        "referer": f"{HOME_URL}/",
        "accept-language": "ar-EG,ar;q=0.9,en-US;q=0.8,en;q=0.7",
        "priority": "u=1, i",
    }

    try:
        response = session_data["session"].post(
            CHAT_URL, json=payload, headers=headers, stream=True, timeout=(30, 240)
        )

        if response.status_code != 200:
            return None, None

        full_reply = ""
        for line in response.iter_lines():
            if not line:
                continue
            line = line.decode("utf-8", errors="replace")
            if not line.startswith("data:"):
                continue
            data_str = line[5:].strip()
            if not data_str or data_str == "keepalive":
                continue
            try:
                data = json.loads(data_str)
            except json.JSONDecodeError:
                continue

            if "token" in data and isinstance(data["token"], str):
                full_reply += data["token"]
                if stream_print:
                    print(data["token"], end="", flush=True)
            elif data.get("done"):
                if data.get("conversation_id"):
                    session_data["conversation_id"] = data["conversation_id"]
                return full_reply, data

        return full_reply, None

    except requests.exceptions.RequestException as ex:
        logger.warning(f"chat_with_model request error ({model_id}): {ex}")
        return None, None


def extract_code_from_ai_response(raw_text):
    if not raw_text:
        return ""
    text = raw_text.strip()
    blocks = re.findall(r"```(?:[a-zA-Z0-9_\-\.\+]*\n)?(.*?)(?:```|$)", text, flags=re.DOTALL)
    if blocks:
        clean_blocks = [b.strip() for b in blocks if b.strip()]
        if clean_blocks:
            best_block = max(clean_blocks, key=len)
            if len(best_block) >= 15:
                return best_block
    if text.startswith("```"):
        text = re.sub(r"^```[^\n]*\n", "", text)
        text = re.sub(r"\n```$", "", text)
        return text.strip()
    return text


def repair_source(source, instructions, file_name, model_id=None):
    source_bytes_len = len(source.encode("utf-8"))
    if source_bytes_len > MAX_SOURCE_BYTES:
        raise RepairServiceError(
            f"الملف أكبر من الحد المسموح لإرساله للخدمة ({int(MAX_SOURCE_BYTES / (1024 * 1024))} ميجابايت)."
        )

    session_data = fetch_real_session()
    if not session_data:
        raise RepairServiceError("تعذّر الاتصال بخدمة الذكاء الاصطناعي (فشل تهيئة الجلسة مع الخادم).")

    extra_rules = ""
    _stem, ext = os.path.splitext(file_name)
    ext_lower = ext.lower()

    if ext_lower == ".js":
        extra_rules = (
            "\nتوجيهات لملفات JavaScript / Node.js:\n"
            "- إذا كان الكود يستخدم مكتبة node-telegram-bot-api بالصيغة الشائعة: const TelegramBot = require('node-telegram-bot-api'); new TelegramBot(...); فلا تقم بتغييرها ولا تضع دوال فحص تنهي البرنامج بـ process.exit.\n"
            "- حافظ على بناء الجمل البرمجية الصحيحة في Node.js وتأكد من إغلاق الأقواس.\n"
        )
    elif ext_lower == ".php":
        extra_rules = (
            "\nتوجيهات لملفات PHP:\n"
            "- حافظ على علامة البداية <?php واحرص على كتابة كود PHP سليم برمجياً وإغلاق الأقواس والفواصل المنقوطة.\n"
        )
    elif ext_lower == ".py":
        extra_rules = (
            "\nتوجيهات لملفات Python:\n"
            "- تأكد من صحة الصياغة النحوية (Syntax) والمسافات البادئة (Indentation) بدقة.\n"
            "- لا تغير أسماء الدوال أو المتغيرات الأساسية غير المرتبطة بالطلب.\n"
        )

    prompt = (
        "أنت مبرمج محترف متخصص في تصحيح وإصلاح وتعديل ملفات الأكواد البرمجية. "
        "مهمتك: إصلاح الأخطاء وتنفيذ طلب المستخدم بأعلى دقة وبأقل تغييرات ممكنة.\n"
        "شروط صارمة:\n"
        "1. أعد محتوى الملف كاملاً وجاهزاً للتشغيل داخل كتلة كود واحدة فقط: ``` ... ```\n"
        "2. لا تكتب أي شرح أو مقدمات أو كلام بشري قبل أو بعد الكود نهائياً.\n"
        "3. حافظ على التوكنات والمتغيرات الأساسية ومنطق البوت الأصلي.\n"
        "4. لا تضف أي أكواد ضارة أو برمجيات خبيثة.\n\n"
        f"اسم الملف: {file_name}\n"
        f"طلب المستخدم: {instructions}\n"
        f"{extra_rules}\n"
        "محتوى الملف الحالي:\n"
        f"```text\n{source}\n```"
    )

    candidate_models = []
    if model_id:
        candidate_models.append(model_id)
    if DEFAULT_MODEL_ID not in candidate_models:
        candidate_models.append(DEFAULT_MODEL_ID)
    for fm in FALLBACK_MODELS:
        if fm not in candidate_models:
            candidate_models.append(fm)

    for candidate in candidate_models:
        try:
            logger.info(f"جاري إرسال التعديل للنموذج: {candidate}")
            reply, meta = chat_with_model(candidate, prompt, session_data)
            if not reply or not reply.strip():
                session_data = fetch_real_session() or session_data
                continue

            extracted = extract_code_from_ai_response(reply)
            if not extracted or len(extracted.strip()) < 10:
                continue

            if ext_lower == ".py":
                try:
                    ast.parse(extracted, filename=file_name)
                except SyntaxError as syn_err:
                    logger.warning(f"النموذج {candidate} أنتج كود Python به خطأ صياغة ({syn_err})؛ تجربة نموذج بديل...")
                    continue
            elif ext_lower == ".php":
                try:
                    chk = subprocess.run(["php", "-l"], input=extracted.encode("utf-8"), capture_output=True, timeout=5)
                    if chk.returncode != 0:
                        logger.warning(f"النموذج {candidate} أنتج كود PHP به خطأ صياغة؛ تجربة نموذج بديل...")
                        continue
                except Exception:
                    pass

            return extracted

        except Exception as ex:
            logger.warning(f"فشل النموذج {candidate}: {ex}")
            continue

    raise RepairServiceError("تعذّر الحصول على نسخة صالحة وخالية من الأخطاء من خدمة الذكاء الاصطناعي بعد تجربة كافة النماذج.")





def configure_bot_commands() -> None:
    try:
        bot.set_my_commands([
            types.BotCommand("start", "القائمة الرئيسية 🏡"),
            types.BotCommand("admin", "لوحة التحكم ⚙️"),
            types.BotCommand("help", "المساعدة 📖"),
        ])
    except Exception as e:
        logger.error("set_my_commands error: %s", e)

        
# ============ دوال تحليل النظام وحساب المساحات ============
def _get_ipinfo():
    if _ipinfo["data"] and time.time() - _ipinfo["t"] < 600:
        return _ipinfo["data"]
    data = None
    try:
        r = requests.get("[http://ip-api.com/json/?fields=status,country,regionName,city,isp,query](http://ip-api.com/json/?fields=status,country,regionName,city,isp,query)", timeout=4).json()
        if r.get("status") == "success":
            data = r
    except Exception:
        pass
    if not data:
        try:
            ip = requests.get("[https://api.ipify.org](https://api.ipify.org)", timeout=4).text.strip()
            data = {"query": ip}
        except Exception:
            data = {}
    _ipinfo.update(t=time.time(), data=data)
    return data


def _dir_size(path, limit=50000):
    total, n = 0, 0
    stack = [path]
    while stack and n < limit:
        try:
            with os.scandir(stack.pop()) as it:
                for ent in it:
                    n += 1
                    try:
                        if ent.is_symlink():
                            continue
                        if ent.is_dir(follow_symlinks=False):
                            stack.append(ent.path)
                        else:
                            total += ent.stat(follow_symlinks=False).st_size
                    except OSError:
                        pass
        except OSError:
            pass
    return total


def _gb(x):
    return f"{x / (1024 ** 3):.1f}"


def _mb(x):
    return f"{x / (1024 ** 2):.0f}"


def _esc(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _esc_h(text):
    return escape(str(text or ""), quote=True)


def esc(text):
    return _esc(text)


def e(key, fallback=""):
    return E.get(key, fallback)


def gen_id(length=8):
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))


def file_token(file_name):
    return hashlib.md5(str(file_name).encode("utf-8", errors="ignore")).hexdigest()[:12]


def is_safe_path(base_dir, target_path):
    base_real = os.path.realpath(base_dir)
    target_real = os.path.realpath(target_path)
    return target_real == base_real or target_real.startswith(base_real + os.sep)


def get_isolated_user_dir(file_type, user_id):
    """مجلد معزول لكل نوع ملف ولكل مستخدم على حدة"""
    ftype = (file_type or "py").lower().lstrip(".")
    base_type_dir = TYPE_STORAGE_DIRS.get(ftype, TYPE_STORAGE_DIRS["py"])
    safe_uid = re.sub(r"[^0-9_-]", "", str(user_id))
    user_dir = os.path.join(base_type_dir, f"user_{safe_uid}")
    os.makedirs(user_dir, exist_ok=True)
    return user_dir


def build_render_webhook_url(file_type, file_name, fid=None, user_id=None):
    """توليد رابط الويب هوك / السرفر من رندر تلقائياً حسب الصيغة المطلوبة"""
    stem = os.path.splitext(os.path.basename(file_name or "script"))[0]
    safe_stem = quote(stem, safe="")
    safe_name = quote(os.path.basename(file_name or "script"), safe="")
    base_url = RENDER_EXTERNAL_URL or WEBAPP_URL or ""

    ftype = (file_type or "").lower().lstrip(".")
    if ftype == "php":
        rel_path = f"/{safe_stem}/{safe_name}"
    elif ftype == "js":
        rel_path = f"/{safe_stem}/{quote('سرفر التشغيل', safe='')}"
    elif ftype == "html":
        rel_path = f"/{safe_stem}/{safe_name}"
    else:
        rel_path = f"/{safe_stem}/run"

    full_url = f"{base_url}{rel_path}" if base_url else rel_path
    if fid is not None and user_id is not None:
        routes = read_json(ROUTES_DB)
        routes[fid] = {
            "fid": fid,
            "user_id": user_id,
            "file_type": ftype,
            "file_name": os.path.basename(file_name),
            "stem": stem,
            "rel_path": rel_path,
            "full_url": full_url,
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        write_json(ROUTES_DB, routes)
    return full_url


def _style_prefix(style):
    mapping = {
        "success": "🟢 ",
        "danger": "🔴 ",
        "primary": "🔵 ",
        "warning": "🟡 ",
    }
    return mapping.get(style, "")


def btn(text, callback_data=None, url=None, style=None, icon_custom_emoji_id=None):
    kw = {}
    if callback_data is not None:
        kw["callback_data"] = str(callback_data)[:64]
    if url is not None:
        kw["url"] = str(url)
    display_text = text
    if style:
        prefix = _style_prefix(style)
        if prefix and not text.startswith(("🟢", "🔴", "🔵", "🟡")):
            display_text = f"{prefix}{text}"
    extra = {}
    if style is not None:
        extra["style"] = style
    if icon_custom_emoji_id is not None:
        extra["icon_custom_emoji_id"] = str(icon_custom_emoji_id)
    try:
        return types.InlineKeyboardButton(display_text, **kw, **extra)
    except TypeError:
        return types.InlineKeyboardButton(display_text, **kw)


def make_btn(text, callback_data=None, url=None, style=None, icon_custom_emoji_id=None):
    return btn(text, callback_data=callback_data, url=url, style=style, icon_custom_emoji_id=icon_custom_emoji_id)


def create_emoji_btn(text, callback=None, url=None, emoji_id=None, style="primary"):
    return btn(text, callback_data=callback, url=url, style=style, icon_custom_emoji_id=emoji_id)


def build_keyboard(menu_structure):
    markup = types.InlineKeyboardMarkup()
    for row in menu_structure:
        row_btns = []
        for btn_dict in row:
            row_btns.append(
                btn(
                    btn_dict.get("text"),
                    callback_data=btn_dict.get("callback_data"),
                    url=btn_dict.get("url"),
                    style=btn_dict.get("style", "primary"),
                    icon_custom_emoji_id=btn_dict.get("icon_custom_emoji_id"),
                )
            )
        markup.row(*row_btns)
    return markup


def read_json(path):
    with db_lock:
        try:
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            return {}
        except Exception:
            return {}


def write_json(path, data):
    with db_lock:
        try:
            temp_path = path + ".tmp"
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            os.replace(temp_path, path)
        except Exception as err:
            print(f"JSON write error: {err}")


def get_storage():
    return read_json(SETTINGS_DB)


def save_storage(data):
    write_json(SETTINGS_DB, data)


def get_settings():
    return read_json(SETTINGS_DB)


def save_settings(settings):
    write_json(SETTINGS_DB, settings)


def is_bot_locked():
    return get_settings().get("bot_locked", False)


def is_main_admin(user_id):
    return int(user_id) == int(ADMIN_ID)


def get_admins():
    admins_data = read_json(ADMINS_DB)
    admins = [int(x) for x in admins_data.get("admins", [ADMIN_ID])]
    if ADMIN_ID not in admins:
        admins = [ADMIN_ID] + list(admins)
    return admins


def is_admin(user_id):
    return int(user_id) in get_admins()


def add_admin(user_id):
    user_id = int(user_id)
    admins_data = read_json(ADMINS_DB)
    admins = [int(x) for x in admins_data.get("admins", [ADMIN_ID])]
    if user_id not in admins:
        admins.append(user_id)
        admins_data["admins"] = admins
        write_json(ADMINS_DB, admins_data)
        return True
    return False


def remove_admin(user_id):
    user_id = int(user_id)
    if user_id == ADMIN_ID:
        return False
    admins_data = read_json(ADMINS_DB)
    admins = [int(x) for x in admins_data.get("admins", [ADMIN_ID])]
    if user_id in admins:
        admins.remove(user_id)
        admins_data["admins"] = admins
        write_json(ADMINS_DB, admins_data)
        return True
    return False


def is_user_pro(uid):
    # الأدمن فقط مجاني بالكامل؛ جميع المستخدمين الآخرين مدفوعون
    return is_admin(uid)


def log_activity(user_id, action, details="", level="info"):
    try:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{ts}] [{level.upper()}] uid={user_id} action={action} {details}\n"
        with db_lock:
            with open(ACTIVITY_LOG_DB, "a", encoding="utf-8", errors="ignore") as f:
                f.write(line)
    except Exception:
        pass


def record_purchase_tx(uid, item, cost, status="paid"):
    try:
        con = db_conn()
        con.execute(
            "INSERT INTO purchases (uid, item, cost, status, ts) VALUES (?, ?, ?, ?, ?)",
            (int(uid), str(item), float(cost), str(status), int(time.time())),
        )
        con.commit()
        con.close()
    except Exception as ex:
        logger.warning(f"record_purchase_tx error: {ex}")


def refund_on_failure(owner_id, file_name, points_paid, reason=""):
    try:
        if is_admin(owner_id):
            return
        if not points_paid or float(points_paid) <= 0:
            return
        users = read_json(USERS_DB)
        k = str(owner_id)
        if k in users:
            users[k]["points"] = float(users[k].get("points", 0)) + float(points_paid)
            write_json(USERS_DB, users)
            record_purchase_tx(owner_id, f"refund:{file_name}", float(points_paid), status="refunded")
            log_activity(owner_id, "refund", f"file={file_name} pts={points_paid} reason={reason}")
    except Exception as ex:
        logger.warning(f"refund_on_failure error: {ex}")


def extract_bot_info_from_file_or_zip(script_path):
    try:
        if not os.path.exists(script_path) or os.path.isdir(script_path):
            return None
        with open(script_path, "r", encoding="utf-8", errors="ignore") as f:
            code = f.read(30000)
        tokens = re.findall(r"(\d{8,12}:[a-zA-Z0-9_-]{35,})", code)
        if not tokens:
            return None
        res = requests.get(f"[https://api.telegram.org/bot](https://api.telegram.org/bot){tokens[0]}/getMe", timeout=6).json()
        if res.get("ok"):
            return res.get("result")
    except Exception:
        pass
    return None


def build_bot_action_buttons(bot_info=None, webhook_url=None):
    kb = types.InlineKeyboardMarkup(row_width=2)
    if bot_info and bot_info.get("username"):
        kb.add(btn(f"🤖 فتح @{bot_info['username']}", url=f"[https://t.me/](https://t.me/){bot_info['username']}", style="success"))
    if webhook_url and webhook_url.startswith(("http://", "https://")):
        kb.add(btn("🌐 فتح رابط التشغيل / الويب هوك", url=webhook_url, style="primary"))
    kb.add(
        btn("📦 المكتبات", callback_data="lib_menu", style="primary"),
        btn("📂 ملفاتي", callback_data="nav_files", style="primary"),
        btn("🔍 فحص ملف", callback_data="scan_file", style="danger"),
    )
    return kb


def scan_with_virustotal(file_content, file_name):
    virustotal_api_key = os.environ.get("VIRUSTOTAL_API_KEY", "")
    if not virustotal_api_key:
        return True
    try:
        files = {"file": (file_name, file_content)}
        headers = {"x-apikey": virustotal_api_key}
        r = requests.post("[https://www.virustotal.com/api/v3/files](https://www.virustotal.com/api/v3/files)", files=files, headers=headers, timeout=30)
        if r.status_code == 200:
            data = r.json()
            analysis_id = data["data"]["id"]
            time.sleep(20)
            r2 = requests.get(f"[https://www.virustotal.com/api/v3/analyses/](https://www.virustotal.com/api/v3/analyses/){analysis_id}", headers=headers, timeout=30)
            if r2.status_code == 200:
                result = r2.json()
                malicious = result["data"]["attributes"]["stats"]["malicious"]
                return malicious == 0
        return True
    except Exception as ex:
        print(f"VirusTotal Error: {ex}")
        return True


def _get_ai_repair_file(call):
    data_parts = call.data.split("_")
    if len(data_parts) >= 3:
        owner_id = data_parts[1]
        token = data_parts[2]
        files = read_json(FILES_DB)
        for fid, f in files.items():
            if str(f.get("user_id")) == str(owner_id) and file_token(f.get("file_name", "")) == token:
                return owner_id, f.get("file_name"), fid
    return None


def db_conn():
    con = sqlite3.connect(PURCHASES_DB_PATH, check_same_thread=False)
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS purchases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uid INTEGER,
            item TEXT,
            cost REAL,
            status TEXT,
            ts INTEGER
        )
        """
    )
    con.commit()
    return con


def init_db():
    global USERS
    default_settings = {
        "channels": [],
        "bot_name": " ",
        "bot_image": None,
        "file_thumb": None,
        "bot_locked": False,
        "auto_approve": False,
        "maintenance_mode": False,
        "python_upload_price": 1.0,
        "php_upload_price": 1.0,
        "html_upload_price": 1.0,
        "js_upload_price": 1.0,
    }
    current_settings = read_json(SETTINGS_DB)
    for key, value in default_settings.items():
        if key not in current_settings:
            current_settings[key] = value
    write_json(SETTINGS_DB, current_settings)

    for path in [USERS_DB, FILES_DB, STORE_DB, MARKET_DB, SECURITY_DB, ROUTES_DB]:
        if not os.path.exists(path):
            write_json(path, {})

    USERS = read_json(USERS_DB)
    try:
        db_conn().close()
    except Exception:
        pass
    init_security()


def init_security():
    security = read_json(SECURITY_DB)
    if "master_key" not in security:
        master_key = base64.b64encode(get_random_bytes(32)).decode("utf-8")
        security["master_key"] = master_key
        security["file_keys"] = {}
        write_json(SECURITY_DB, security)


def get_master_key():
    security = read_json(SECURITY_DB)
    master_key = security.get("master_key")
    if not master_key:
        master_key = base64.b64encode(get_random_bytes(32)).decode("utf-8")
        security["master_key"] = master_key
        write_json(SECURITY_DB, security)
    return base64.b64decode(master_key)


def generate_file_key(fid, user_id):
    security = read_json(SECURITY_DB)
    file_keys = security.get("file_keys", {})
    if fid not in file_keys:
        combined = f"{fid}:{user_id}:{ADMIN_ID}:{TOKEN}"
        salt = hashlib.sha256(combined.encode()).digest()[:16]
        master_key = get_master_key()
        kdf = hashlib.pbkdf2_hmac("sha256", master_key, salt, 100000, dklen=32)
        file_keys[fid] = {
            "key": base64.b64encode(kdf).decode("utf-8"),
            "salt": base64.b64encode(salt).decode("utf-8"),
            "user_id": int(user_id),
        }
        security["file_keys"] = file_keys
        write_json(SECURITY_DB, security)
    return file_keys[fid]


def get_file_key(fid):
    security = read_json(SECURITY_DB)
    file_keys = security.get("file_keys", {})
    return file_keys.get(fid)


def encrypt_file_content(content, fid, user_id):
    try:
        file_key_info = generate_file_key(fid, user_id)
        key = base64.b64decode(file_key_info["key"])
        salt = base64.b64decode(file_key_info["salt"])
        cipher = AES.new(key, AES.MODE_CBC)
        ct_bytes = cipher.encrypt(pad(content.encode("utf-8"), AES.block_size))
        encrypted_data = {
            "iv": base64.b64encode(cipher.iv).decode("utf-8"),
            "ciphertext": base64.b64encode(ct_bytes).decode("utf-8"),
            "salt": base64.b64encode(salt).decode("utf-8"),
            "fid": fid,
            "user_id": int(user_id),
            "timestamp": datetime.now().isoformat(),
        }
        return json.dumps(encrypted_data)
    except Exception as err:
        print(f"Encryption error: {err}")
        return None


def decrypt_file_content(encrypted_json, fid):
    try:
        data = json.loads(encrypted_json)
        file_key_info = get_file_key(fid)
        if not file_key_info:
            return None
        key = base64.b64decode(file_key_info["key"])
        iv = base64.b64decode(data["iv"])
        ct = base64.b64decode(data["ciphertext"])
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt = unpad(cipher.decrypt(ct), AES.block_size)
        return pt.decode("utf-8")
    except Exception as err:
        print(f"Decryption error: {err}")
        return None


def save_encrypted_file(fid, content, user_id, file_type="py"):
    encrypted_content = encrypt_file_content(content, fid, user_id)
    if encrypted_content:
        encrypted_path = os.path.join(ENCRYPTED_DIR, f"{fid}.enc")
        with open(encrypted_path, "w", encoding="utf-8") as f:
            f.write(encrypted_content)
        # حفظ نسخة معزولة في مجلد النوع + مجلد المستخدم الخاص به
        user_iso_dir = get_isolated_user_dir(file_type, user_id)
        iso_enc_path = os.path.join(user_iso_dir, f"{fid}.enc")
        with open(iso_enc_path, "w", encoding="utf-8") as f2:
            f2.write(encrypted_content)
        return True
    return False


def load_encrypted_file(fid, requester_uid=None):
    files = read_json(FILES_DB)
    finfo = files.get(fid, {})
    owner_uid = finfo.get("user_id")
    ftype = finfo.get("file_type", "py")

    if requester_uid is not None and not verify_file_access(fid, requester_uid):
        return None

    encrypted_path = os.path.join(ENCRYPTED_DIR, f"{fid}.enc")
    if not os.path.exists(encrypted_path) and owner_uid is not None:
        encrypted_path = os.path.join(get_isolated_user_dir(ftype, owner_uid), f"{fid}.enc")

    if os.path.exists(encrypted_path):
        with open(encrypted_path, "r", encoding="utf-8") as f:
            encrypted_content = f.read()
        return decrypt_file_content(encrypted_content, fid)
    return None


def verify_file_access(fid, user_id):
    """عزل صارم: لا يحق لأي مستخدم الوصول لملفات مستخدم آخر"""
    files = read_json(FILES_DB)
    if fid not in files:
        return False
    file_info = files[fid]
    file_user_id = file_info.get("user_id")
    if is_admin(user_id):
        return True
    if int(file_user_id) == int(user_id):
        return True
    return False


def day_name():
    ds = ["الأحد", "الأثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت"]
    w = int(datetime.now().strftime("%w"))
    return ds[w]


def month_name():
    month_n = ["فارغ", "يناير", "فبراير", "مارس", "ابريل", "مايو", "يونيو", "يوليو", "اغسطس", "سبتمبر", "اكتوبر", "نوفمبر", "ديسمبر"]
    m = int(datetime.now().strftime("%m"))
    return month_n[m]


def get_date_strings():
    now = datetime.now()
    tim1 = now.strftime("%H:%M:%S")
    ampm = now.strftime("%p").lower()
    e_ar = "مسائاً" if ampm == "pm" else "صباحاً"
    y = now.strftime("%Y")
    m = now.strftime("%m")
    d = now.strftime("%d")
    dy = day_name()
    mh = month_name()
    day2 = f"{dy} {d} {mh} {y} | {tim1} {e_ar}"
    day3 = f"{d}-{m}-{y} | {tim1} {e_ar}"
    return day2, day3


def deco(title, content, first="مستخدم"):
    return f"<blockquote><b>{content}</b></blockquote>\n\n"


def delete_last_message(chat_id):
    if chat_id in last_bot_messages:
        try:
            bot.delete_message(chat_id, last_bot_messages[chat_id])
        except Exception:
            pass


def save_message(chat_id, msg_id):
    last_bot_messages[chat_id] = msg_id


def send_msg(chat_id, text, markup=None, effect_id=FIRE_EFFECT_ID):
    delete_last_message(chat_id)
    settings = get_settings()
    try:
        if settings.get("bot_image"):
            msg = bot.send_photo(chat_id, settings["bot_image"], caption=text, parse_mode="HTML", reply_markup=markup, message_effect_id=effect_id)
        else:
            msg = bot.send_message(chat_id, text, parse_mode="HTML", reply_markup=markup, message_effect_id=effect_id)
        save_message(chat_id, msg.message_id)
        return msg
    except Exception:
        msg = bot.send_message(chat_id, text, parse_mode="HTML", reply_markup=markup, message_effect_id=effect_id)
        save_message(chat_id, msg.message_id)
        return msg


def edit_msg(call, text, markup):
    try:
        if call.message.content_type == "photo":
            bot.edit_message_caption(text[:4096], call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=markup)
        else:
            bot.edit_message_text(text[:4096], call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=markup)
        save_message(call.message.chat.id, call.message.message_id)
    except Exception:
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        settings = get_settings()
        try:
            if settings.get("bot_image"):
                msg = bot.send_photo(call.message.chat.id, settings["bot_image"], caption=text[:4096], parse_mode="HTML", reply_markup=markup, message_effect_id=FIRE_EFFECT_ID)
            else:
                msg = bot.send_message(call.message.chat.id, text[:4096], parse_mode="HTML", reply_markup=markup, message_effect_id=FIRE_EFFECT_ID)
            save_message(call.message.chat.id, msg.message_id)
        except Exception:
            msg = bot.send_message(call.message.chat.id, text[:4096], parse_mode="HTML", reply_markup=markup, message_effect_id=FIRE_EFFECT_ID)
            save_message(call.message.chat.id, msg.message_id)


def del_msg(chat_id, *msg_ids):
    for m_id in msg_ids:
        try:
            bot.delete_message(chat_id, m_id)
        except Exception:
            pass


def check_sub(user_id):
    if is_admin(user_id):
        return True
    settings = get_settings()
    channels = settings.get("channels", [])
    if not channels:
        return True
    try:
        for ch in channels:
            member = bot.get_chat_member(ch["username"], user_id)
            if member.status in ["left", "kicked"]:
                return False
        return True
    except Exception:
        return True


def set_cancel(uid, state=True):
    cancel_states[uid] = state


def is_cancelled(uid):
    return cancel_states.get(uid, False)


def clear_cancel(uid):
    if uid in cancel_states:
        del cancel_states[uid]


def get_thumb():
    settings = get_settings()
    thumb = settings.get("file_thumb")
    if thumb and os.path.exists(thumb):
        return thumb
    return None


def locked_msg(chat_id):
    text = "🔒 <b>البوت مغلق حالياً للصيانة</b>\n\nتم إيقاف الخدمة مؤقتاً بأمر من الإدارة."
    markup = types.InlineKeyboardMarkup()
    markup.add(btn("👨‍💻 تواصل مع المطور", url=f"tg://user?id={ADMIN_ID}", style="primary"))
    send_msg(chat_id, deco("🔒 البوت مغلق", text), markup, effect_id=FIRE_EFFECT_ID)


# ═══════════════════════════════════════════════════════════════
# 🔬 أنماط التشفير/التعمية ومحلل الأكواد CodeAnalyzer
# ═══════════════════════════════════════════════════════════════

OBFUSCATION_PATTERNS = [
    (r"exec\s*\(\s*(?:compile|bytes|bytearray)\s*\(", "exec+compile", 10),
    (r"exec\s*\(\s*(?:base64|b64decode|codecs\.decode|zlib\.decompress)", "exec+encoding", 10),
    (r"exec\s*\(\s*[\"']\\x[0-9a-fA-F]", "exec+hex", 10),
    (r"exec\s*\(\s*[\"'][\"']\.join\s*\(", "exec+join", 10),
    (r"exec\s*\(\s*chr\s*\(", "exec+chr", 10),
    (r"eval\s*\(\s*(?:compile|bytes)", "eval+compile", 10),
    (r"eval\s*\(\s*(?:base64|b64decode)", "eval+encoding", 10),
    (r"(?:marshal|pickle|shelve)\.loads?\s*\(", "deserialization", 10),
    (r"getattr\s*\(\s*__builtins__", "builtins manipulation", 9),
    (r"globals\s*\(\s*\)\s*\[", "globals access", 9),
    (r"lambda\s*:\s*(?:exec|eval|__import__)", "lambda+exec", 10),
    (r"\\x[0-9a-fA-F]{2}(?:\\x[0-9a-fA-F]{2}){6,}", "hex obfuscation", 9),
    (r"(?:chr\s*\(\s*\d+\s*\)\s*\+\s*){3,}", "chr chain", 9),
    (r"base64\.(?:b64decode|b64encode)\s*\([^)]{40,}\)", "encoded payload", 8),
    (r"zlib\.decompress\s*\(", "zlib", 9),
    (r"codecs\.decode\s*\(", "codecs", 8),
    (r"while\s+True\s*:\s*(?:pass|time\.sleep\s*\(\s*0\s*\))", "infinite loop", 7),
    (r"os\.fork\s*\(", "fork", 10),
    (r"socket\.socket.*?(?:bind|listen|connect)", "raw socket", 7),
    (r"ctypes\.(?:cdll|windll|CDLL)", "ctypes", 9),
    (r"subprocess\.(?:Popen|call|run)\s*\([^)]*shell\s*=\s*True", "shell=True", 9),
    (r"os\.(?:system|popen|exec)", "os command", 9),
    (r"atob\s*\(|btoa\s*\(|String\.fromCharCode\s*\(", "js obfuscation", 9),
    (r"shell_exec\s*\(|passthru\s*\(|proc_open\s*\(|phpinfo\s*\(", "php dangerous exec", 10),
    (r"<script[^>]*>.*?(?:eval\(|document\.cookie|onerror\s*=)", "xss payload", 9),
]


class CodeAnalyzer:
    """محلل الأكواد للكشف عن التشفير والتعمية والثغرات"""

    @staticmethod
    def is_obfuscated(content):
        warnings = []
        risk = 0

        for pattern, name, score in OBFUSCATION_PATTERNS:
            matches = re.findall(pattern, content, re.MULTILINE | re.IGNORECASE | re.DOTALL)
            if matches:
                warnings.append(f"⚠️ {name} ({len(matches)}x) [risk:{score}]")
                risk += score * len(matches)

        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        if node.func.id in ("exec", "eval", "compile", "__import__"):
                            warnings.append(f"🔴 {node.func.id}() محظور")
                            risk += 12
        except SyntaxError:
            warnings.append("⚠️ خطأ نحوي")
            risk += 4
        except Exception:
            pass

        lines = content.splitlines()
        if lines:
            avg_len = sum(len(l) for l in lines) / len(lines)
            if avg_len > 180:
                warnings.append(f"⚠️ أسطر طويلة مشبوهة: {avg_len:.0f}")
                risk += 8

        return risk >= 8, warnings, risk

    @staticmethod
    def extract_imports(content):
        imports = set()
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.add(alias.name.split(".")[0])
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.add(node.module.split(".")[0])
        except Exception:
            for m in re.finditer(r"^\s*import\s+([\w.]+)", content, re.MULTILINE):
                imports.add(m.group(1).split(".")[0])
            for m in re.finditer(r"^\s*from\s+([\w.]+)", content, re.MULTILINE):
                imports.add(m.group(1).split(".")[0])
        return imports

    @staticmethod
    def validate_syntax(content):
        try:
            ast.parse(content)
            return True, ""
        except SyntaxError as ex:
            return False, f"سطر {ex.lineno}: {ex.msg}"

    @staticmethod
    def count_complexity(content):
        try:
            tree = ast.parse(content)
        except Exception:
            return {"functions": 0, "classes": 0, "lines": len(content.splitlines()), "branches": 0}
        funcs = sum(1 for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
        classes = sum(1 for n in ast.walk(tree) if isinstance(n, ast.ClassDef))
        branches = sum(1 for n in ast.walk(tree) if isinstance(n, (ast.If, ast.For, ast.While, ast.Try)))
        return {
            "functions": funcs,
            "classes": classes,
            "lines": len(content.splitlines()),
            "branches": branches,
        }


# ═══════════════════════════════════════════════════════════════
# 🛡 الفحص الأمني الصارم (مشفر أو مفكوك - أي نوع ملف)
# ═══════════════════════════════════════════════════════════════

PROTECTION_PATTERNS = {
    "low": [
        r"rm\s+-rf\s+[\"']?/",
        r"dd\s+if=",
        r":\(\)\{\s*:\|\:\s*&\s*\};:",
        r"chmod\s+-R\s+777\s+[\"']?/",
        r"shutdown\s+-h\s+now",
        r"reboot\s+-f",
    ],
    "medium": [
        r"rm\s+-rf\s+[\"']?/",
        r"dd\s+if=",
        r":\(\)\{\s*:\|\:\s*&\s*\};:",
        r"chmod\s+-R\s+777",
        r"marshal\.loads\(",
        r"zlib\.decompress\(",
        r"base64\.b64decode\(",
        r"eval\s*\(",
        r"exec\s*\(",
        r"__import__\s*\(",
    ],
    "high": [
        r"rm\s+-rf",
        r"dd\s+if=",
        r":\(\)\{\s*:\|\:\s*&\s*\};:",
        r"chmod\s+-R\s+777",
        r"shutdown\s+-h\s+now",
        r"reboot\s+-f",
        r"killall\s+-9",
        r"pkill\s+-9",
        r"useradd\s+-m",
        r"userdel\s+-r",
        r"iptables\s+-F",
        r"ufw\s+disable",
        r"import\s+marshal",
        r"import\s+zlib",
        r"import\s+base64",
        r"marshal\.loads\(",
        r"zlib\.decompress\(",
        r"base64\.b64decode\(",
        r"eval\s*\(",
        r"exec\s*\(",
        r"__import__\s*\(",
        r"subprocess\.(?:run|Popen|call|check_output)",
        r"os\.(?:system|popen|exec|spawn)",
        r"pickle\.load",
        r"__class__\.__mro__",
        r"__subclasses__",
        r"__globals__",
        r"sys\._getframe",
        r"ctypes\.(?:CDLL|cdll|windll)",
        r"open\s*\(\s*[\"']/etc/(?:passwd|shadow)",
        r"open\s*\(\s*[\"']/proc/self",
        r"/\.ssh",
        r"shell_exec\s*\(|passthru\s*\(|proc_open\s*\(",
        r"child_process",
    ],
}

SENSITIVE_FILES = {
    "low": ["/etc/passwd", "/etc/shadow", "/root"],
    "medium": ["/etc/passwd", "/etc/shadow", "/root", "/.ssh", "/.env", "/.bash_history"],
    "high": [
        "/etc/passwd", "/etc/shadow", "/root", "/.ssh", "/.env",
        "/.bash_history", "/proc/self", "/var/log", "id_rsa",
    ],
}

DANGEROUS_PATTERNS = [
    (r"__import__\(", "دالة __import__ الخطيرة"),
    (r"eval\(|exec\(", "تنفيذ كود ديناميكي خطير"),
    (r"base64\.b64decode|marshal\.loads|zlib\.decompress", "فك تشفير/تعمية مشبوه"),
]


def get_current_patterns():
    return PROTECTION_PATTERNS.get(PROTECTION_LEVEL, PROTECTION_PATTERNS["high"])


def get_current_sensitive():
    return SENSITIVE_FILES.get(PROTECTION_LEVEL, SENSITIVE_FILES["high"])


def scan_code_security(content):
    """فحص صارم لأي ملف مهما كان نوعه (مشفر أو مفكوك)"""
    if not content or not str(content).strip():
        return False, "⚠️ الملف فارغ أو غير صالح."

    # اكتشاف النصوص المشفرة/المعمّاة أو عالية العشوائية
    non_print = sum(1 for ch in content if ord(ch) < 32 and ch not in "\r\n\t")
    if non_print > 5:
        return False, "⚠️ تم حظر الملف لاحتوائه على بيانات ثنائية أو مشفرة غير مسموحة."

    dangerous_patterns = [
        r"\bos\.system\s*\(",
        r"\bos\.popen\s*\(",
        r"\bshutil\.rmtree\s*\(",
        r"\bctypes\b",
        r"open\s*\(\s*[\"'].*\/etc\/(?:passwd|shadow)",
        r"open\s*\(\s*[\"'].*\/root\/",
        r"rm\s+-rf",
        r"\bsubprocess\.(?:Popen|run|call)",
        r"\beval\s*\(",
        r"\bexec\s*\(",
        r"\bbase64\.b64decode\s*\(",
        r"\bmarshal\.loads\s*\(",
        r"\bzlib\.decompress\s*\(",
        r"\bshell_exec\s*\(|\bpassthru\s*\(|\bproc_open\s*\(",
        r"\bchild_process\b",
    ]
    for pattern in dangerous_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            return False, "⚠️ تم حظر الملف فوراً بواسطة الجدار الأمني لاحتوائه على أكواد خطيرة أو مشفرة أو محاولات اختراق."

    for pat in get_current_patterns():
        if re.search(pat, content, re.IGNORECASE):
            return False, f"⚠️ تم حظر الملف فوراً بواسطة نظام الحماية ({PROTECTION_LEVEL}) لاحتوائه على نمط محظور."

    for sens in get_current_sensitive():
        if sens in content:
            return False, f"⚠️ تم حظر الملف فوراً لمحاولته الإشارة لمسار/ملف حساس ({sens})."

    is_obf, warns, risk = CodeAnalyzer.is_obfuscated(content)
    if is_obf:
        return False, f"⚠️ تم حظر الملف فوراً لاحتوائه على تشفير أو تعمية عالية الخطورة (Risk: {risk})."

    return True, "الكود آمن"


def security_scan_content(content):
    hits = []
    for pat in get_current_patterns():
        if re.search(pat, content, re.MULTILINE | re.IGNORECASE):
            hits.append(f"نمط محظور: {pat}")
    for pat, desc in DANGEROUS_PATTERNS:
        if re.search(pat, content, re.MULTILINE):
            hits.append(f"تحذير أمني: {desc}")
    for sens in get_current_sensitive():
        if sens in content:
            hits.append(f"إشارة لملف/بيانات حساسة: {sens}")
    obf, obf_warns, risk = CodeAnalyzer.is_obfuscated(content)
    return {
        "safe": len(hits) == 0 and not obf,
        "obfuscated": obf,
        "risk": risk,
        "hits": hits,
        "obfuscation_warnings": obf_warns,
    }


def enforce_security_or_ban(uid, content, file_name, chat_id, first_name_raw):
    """فحص الملف وحظر المخالف فوراً في حال وجود أي شبهة اختراق أو تشفير"""
    if not scan_with_virustotal(content, file_name):
        try:
            with open(os.path.join(SUSPICIOUS_DIR, f"{uid}_{int(time.time())}_{os.path.basename(file_name)}"), "w", encoding="utf-8", errors="ignore") as sf:
                sf.write(content)
        except Exception:
            pass
        send_msg(chat_id, deco("🚫 رفض أمني", "تم رفض الملف بواسطة الفحص الأمني الخارجي.", first_name_raw), effect_id=FIRE_EFFECT_ID)
        return False

    is_safe, sec_msg = scan_code_security(content)
    if not is_safe:
        try:
            with open(os.path.join(SUSPICIOUS_DIR, f"{uid}_{int(time.time())}_{os.path.basename(file_name)}"), "w", encoding="utf-8", errors="ignore") as sf:
                sf.write(content)
        except Exception:
            pass

        if not is_admin(uid):
            users = read_json(USERS_DB)
            uk = str(uid)
            if uk not in users:
                users[uk] = {"points": 0, "balance": 0.0}
            users[uk]["is_banned"] = 1
            write_json(USERS_DB, users)
            log_activity(uid, "auto_ban_security", f"file={file_name} reason={sec_msg}", "warn")

        send_msg(
            chat_id,
            deco(
                "🚫 حظر فوري للمخالفة الأمنية",
                f"{sec_msg}\n\nتم حظر الحساب والآيدي الخاص بك فوراً لحماية الاستضافة.",
                first_name_raw,
            ),
            effect_id=FIRE_EFFECT_ID,
        )
        for adm in get_admins():
            try:
                bot.send_message(
                    adm,
                    f"🚨 <b>تنبيه اختراق / ملف مخالف محظور فوراً</b>\n\n"
                    f"👤 المستخدم: <code>{uid}</code>\n"
                    f"📄 الملف: <code>{_esc(file_name)}</code>\n"
                    f"🛡 السبب: {_esc(sec_msg)}",
                    parse_mode="HTML",
                    message_effect_id=FIRE_EFFECT_ID,
                )
            except Exception:
                pass
        return False

    return True


# ═══════════════════════════════════════════════════════════════
# 📚 مكاتب التشغيل الكاملة (Python, Node.js, PHP, HTML)
# ═══════════════════════════════════════════════════════════════

PIP_NAME_MAP = {
    "telegram": "python-telegram-bot",
    "telebot": "pyTelegramBotAPI",
    "telethon": "telethon",
    "aiogram": "aiogram",
    "pyrogram": "pyrogram",
    "tgcrypto": "tgcrypto",
    "discord": "discord.py",
    "cloudscraper": "cloudscraper",
    "phonenumbers": "phonenumbers",
    "pycountry": "pycountry",
    "bs4": "beautifulsoup4",
    "beautifulsoup": "beautifulsoup4",
    "cv2": "opencv-python-headless",
    "pil": "Pillow",
    "pillow": "Pillow",
    "sklearn": "scikit-learn",
    "yaml": "PyYAML",
    "dotenv": "python-dotenv",
    "requests": "requests",
    "aiohttp": "aiohttp",
    "httpx": "httpx",
    "flask": "Flask",
    "django": "Django",
    "fastapi": "fastapi",
    "uvicorn": "uvicorn",
    "pandas": "pandas",
    "numpy": "numpy",
    "psutil": "psutil",
    "cryptography": "cryptography",
    "jwt": "PyJWT",
    "crypto": "pycryptodome",
    "openpyxl": "openpyxl",
    "docx": "python-docx",
    "matplotlib": "matplotlib",
    "seaborn": "seaborn",
    "lxml": "lxml",
    "tqdm": "tqdm",
    "rich": "rich",
    "pydantic": "pydantic",
    "pytz": "pytz",
    "dateutil": "python-dateutil",
    "charset_normalizer": "charset-normalizer",
    "googleapiclient": "google-api-python-client",
    "google": "google-api-python-client",
    "serial": "pyserial",
    "nacl": "PyNaCl",
    "pymongo": "pymongo",
    "redis": "redis",
    "yt_dlp": "yt-dlp",
    "ytdlp": "yt-dlp",
    "youtube_dl": "yt-dlp",
    "pytube": "pytube",
    "ffmpeg": "ffmpeg-python",
    "ffmpy": "ffmpy",
    "gtts": "gTTS",
    "websockets": "websockets",
    "qrcode": "qrcode",
    "faker": "Faker",
    "mutagen": "mutagen",
    "setuptools": "setuptools",
    "fitz": "PyMuPDF",
    "attr": "attrs",
    "attrs": "attrs",
    "dns": "dnspython",
    "socks": "PySocks",
    "websocket": "websocket-client",
    "fake_useragent": "fake-useragent",
    "mysql": "mysql-connector-python",
    "psycopg2": "psycopg2-binary",
    "kvsqlite": "kvsqlite",
    "apscheduler": "apscheduler",
    "werkzeug": "Werkzeug",
    "gunicorn": "gunicorn",
}
PIP_MAP = PIP_NAME_MAP

PY_STDLIB_MODULES = {
    "abc", "aifc", "argparse", "array", "ast", "asynchat", "asyncio", "asyncore",
    "atexit", "audioop", "base64", "bdb", "binascii", "binhex", "bisect", "builtins",
    "bz2", "calendar", "cgi", "cgitb", "chunk", "cmath", "cmd", "code", "codecs",
    "codeop", "collections", "colorsys", "compileall", "concurrent", "configparser",
    "contextlib", "contextvars", "copy", "copyreg", "cProfile", "crypt", "csv",
    "ctypes", "curses", "dataclasses", "datetime", "dbm", "decimal", "difflib",
    "dis", "distutils", "doctest", "email", "encodings", "enum", "errno", "faulthandler",
    "fcntl", "filecmp", "fileinput", "fnmatch", "fractions", "ftplib", "functools",
    "gc", "getopt", "getpass", "gettext", "glob", "grp", "gzip", "hashlib", "heapq",
    "hmac", "html", "http", "imaplib", "imghdr", "imp", "importlib", "inspect",
    "io", "ipaddress", "itertools", "json", "keyword", "lib2to3", "linecache",
    "locale", "logging", "lzma", "mailbox", "mailcap", "marshal", "math", "mimetypes",
    "mmap", "modulefinder", "msilib", "msvcrt", "multiprocessing", "netrc", "nntplib",
    "numbers", "operator", "optparse", "os", "ossaudiodev", "parser", "pathlib",
    "pdb", "pickle", "pickletools", "pipes", "pkgutil", "platform", "plistlib",
    "poplib", "posix", "posixpath", "pprint", "profile", "pstats", "pty", "pwd",
    "py_compile", "pyclbr", "pydoc", "queue", "quopri", "random", "re", "readline",
    "reprlib", "resource", "rlcompleter", "runpy", "sched", "secrets", "select",
    "selectors", "shelve", "shlex", "shutil", "signal", "site", "smtpd", "smtplib",
    "sndhdr", "socket", "socketserver", "spwd", "sqlite3", "ssl", "stat", "statistics",
    "string", "stringprep", "struct", "subprocess", "sunau", "symbol", "symtable",
    "sys", "sysconfig", "syslog", "tabnanny", "tarfile", "telnetlib", "tempfile",
    "termios", "test", "textwrap", "threading", "time", "timeit", "tkinter",
    "token", "tokenize", "trace", "traceback", "tracemalloc", "tty", "turtle",
    "turtledemo", "types", "typing", "unicodedata", "unittest", "urllib", "uu",
    "uuid", "venv", "warnings", "wave", "weakref", "webbrowser", "winsound",
    "wsgiref", "xdrlib", "xml", "xmlrpc", "zipapp", "zipfile", "zipimport", "zlib",
    "zoneinfo", "tomllib", "graphlib", "_thread", "_tkinter", "_multiprocessing", "typing_extensions",
}
STDLIB = PY_STDLIB_MODULES

NODE_BUILTIN_MODULES = {
    "assert", "async_hooks", "buffer", "child_process", "cluster", "console",
    "constants", "crypto", "dgram", "diagnostics_channel", "dns", "domain",
    "events", "fs", "http", "http2", "https", "inspector", "module", "net",
    "os", "path", "perf_hooks", "process", "punycode", "querystring", "readline",
    "repl", "stream", "string_decoder", "timers", "tls", "trace_events", "tty",
    "url", "util", "v8", "vm", "wasi", "worker_threads", "zlib",
}

_PKG_NAME_RE = re.compile(r"^[A-Za-z0-9_.\-@/^~<>=!,\[\]]+$")


def install_pip_module(module_name, message):
    if module_name in STDLIB:
        return False
    package = PIP_MAP.get(module_name, module_name)
    if not _PKG_NAME_RE.match(package):
        bot.reply_to(message, "❌ اسم مكتبة غير صالح.")
        return False
    try:
        bot.reply_to(message, f"🐍 بنثبّت <code>{_esc(package)}</code>...", parse_mode="HTML")
        cmd = [sys.executable, "-m", "pip", "install", "--no-cache-dir", "--target", DEPS_CACHE_DIR, package]
        result = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=180, encoding="utf-8", errors="ignore")
        if result.returncode == 0:
            logger.info(f"✅ تثبيت: {package}")
            bot.reply_to(message, f"✅ اتثبّت <code>{_esc(package)}</code>", parse_mode="HTML")
            return True
        err = (result.stderr or result.stdout)[:500]
        bot.reply_to(message, f"❌ معرفناش ننزّل <code>{_esc(package)}</code>:\n<pre>{_esc(err)}</pre>", parse_mode="HTML")
        return False
    except Exception as ex:
        logger.error(f"فشل {package}: {ex}")
        bot.reply_to(message, f"❌ حصل غلط: {_esc(ex)}", parse_mode="HTML")
        return False


def install_npm_module(module_name, user_folder, message):
    if not _PKG_NAME_RE.match(module_name):
        bot.reply_to(message, "❌ اسم حزمة npm غير صالح.")
        return False
    try:
        bot.reply_to(message, f"🟠 بنثبّت npm <code>{_esc(module_name)}</code>...", parse_mode="HTML")
        cmd = ["npm", "install", "--ignore-scripts", "--no-audit", "--no-fund", module_name]
        result = subprocess.run(cmd, capture_output=True, text=True, check=False, cwd=user_folder, timeout=180, encoding="utf-8", errors="ignore")
        if result.returncode == 0:
            bot.reply_to(message, f"✅ اتثبّت <code>{_esc(module_name)}</code>", parse_mode="HTML")
            return True
        err = (result.stderr or result.stdout)[:500]
        bot.reply_to(message, f"❌ معرفناش ننزّل npm <code>{_esc(module_name)}</code>:\n<pre>{_esc(err)}</pre>", parse_mode="HTML")
        return False
    except FileNotFoundError:
        bot.reply_to(message, "❌ npm مش موجود!")
        return False
    except Exception as ex:
        bot.reply_to(message, f"❌ حصل غلط npm: {_esc(ex)}", parse_mode="HTML")
        return False


def prepare_runtime_dependencies(ftype, content, work_dir):
    """تجهيز وتثبيت مكاتب التشغيل تلقائياً لملفات PY و PHP و JS و HTML"""
    os.makedirs(work_dir, exist_ok=True)
    if ftype == "py":
        imports = CodeAnalyzer.extract_imports(content)
        for mod in imports:
            if not mod or mod.startswith("_") or mod in PY_STDLIB_MODULES:
                continue
            if os.path.exists(os.path.join(work_dir, f"{mod}.py")):
                continue
            pkg = PIP_NAME_MAP.get(mod.casefold(), mod)
            if not _PKG_NAME_RE.match(pkg):
                continue
            try:
                subprocess.run(
                    [sys.executable, "-m", "pip", "install", "--no-cache-dir", "--target", DEPS_CACHE_DIR, pkg],
                    capture_output=True,
                    text=True,
                    timeout=150,
                    check=False,
                )
            except Exception as ex:
                logger.warning(f"auto pip install warning ({pkg}): {ex}")

    elif ftype == "js":
        pkg_json = os.path.join(work_dir, "package.json")
        if not os.path.exists(pkg_json):
            with open(pkg_json, "w", encoding="utf-8") as pj:
                json.dump(
                    {
                        "name": "isolated-js-runner",
                        "version": "1.0.0",
                        "main": "index.js",
                        "dependencies": {
                            "express": "^4.19.2",
                            "axios": "^1.7.2",
                            "node-telegram-bot-api": "^0.66.0",
                            "dotenv": "^16.4.5",
                        },
                    },
                    pj,
                    indent=2,
                )
        try:
            subprocess.run(
                ["npm", "install", "--no-audit", "--no-fund"],
                cwd=work_dir,
                capture_output=True,
                text=True,
                timeout=180,
                check=False,
            )
        except Exception as ex:
            logger.warning(f"npm install warning: {ex}")

    elif ftype == "php":
        composer_json = os.path.join(work_dir, "composer.json")
        if not os.path.exists(composer_json):
            with open(composer_json, "w", encoding="utf-8") as cj:
                json.dump(
                    {
                        "name": "isolated/php-webhook",
                        "require": {"php": ">=7.4"},
                    },
                    cj,
                    indent=2,
                )


def lib_menu():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        btn("📥 تثبيت مكتبة", callback_data="install_lib", style="success"),
        btn("📤 إزالة مكتبة", callback_data="remove_lib", style="danger"),
        btn("📋 قائمة المكتبات", callback_data="list_libs", style="primary"),
        btn("🔙 رجوع", callback_data="nav_main", style="primary"),
    )
    return kb


def install_lib_step(msg):
    if not msg.text:
        return
    libs = msg.text.strip().split()
    for lib in libs:
        bg_executor.submit(install_pip_module, lib.strip(), msg)


def remove_lib_step(msg):
    if not msg.text:
        return
    for lib in msg.text.strip().split():
        lib = lib.strip()
        if not _PKG_NAME_RE.match(lib):
            continue
        try:
            res = subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", lib], capture_output=True, text=True, timeout=120)
            if res.returncode == 0:
                bot.reply_to(msg, f"✅ تمت إزالة المكتبة <code>{_esc(lib)}</code> بنجاح.", parse_mode="HTML")
            else:
                bot.reply_to(msg, f"❌ تعذّر إزالة المكتبة <code>{_esc(lib)}</code>.", parse_mode="HTML")
        except Exception as ex:
            bot.reply_to(msg, f"❌ خطأ أثناء الإزالة: {_esc(ex)}", parse_mode="HTML")


def scan_file_step(msg):
    if not msg.text:
        return
    fname = os.path.basename(msg.text.strip())
    fpath = os.path.join(UPLOAD_FOLDER, fname)
    if not is_safe_path(UPLOAD_FOLDER, fpath) or not os.path.exists(fpath):
        bot.reply_to(msg, f"❌ الملف <code>{_esc(fname)}</code> غير موجود في مجلد الرفع.", parse_mode="HTML")
        return
    with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
        code = f.read()
    ok, sec_msg = scan_code_security(code)
    comp = CodeAnalyzer.count_complexity(code)
    status = "✅ آمن" if ok else "🚫 مخالف"
    bot.reply_to(
        msg,
        f"🔍 <b>نتيجة فحص الملف:</b> <code>{_esc(fname)}</code>\n"
        f"🛡 الحالة: <b>{status}</b> ({_esc(sec_msg)})\n"
        f"📊 الأسطر: {comp['lines']} | الدوال: {comp['functions']} | الأصناف: {comp['classes']}",
        parse_mode="HTML",
    )


# ═══════════════════════════════════════════════════════════════
# 🚀 تشغيل الملفات (PY / PHP / HTML / JS) وتوليد روابط الويب هوك
# ═══════════════════════════════════════════════════════════════

def start_script(fid):
    files = read_json(FILES_DB)
    if fid not in files:
        return False
    file_info = files[fid]
    user_id = int(file_info.get("user_id"))
    if not verify_file_access(fid, user_id):
        return False

    content = load_encrypted_file(fid, requester_uid=user_id)
    if content is None:
        return False

    ftype = file_info.get("file_type") or os.path.splitext(file_info.get("file_name", ".py"))[1].lstrip(".").lower()
    fname = os.path.basename(file_info.get("file_name", f"{fid}.{ftype}"))
    user_iso_dir = get_isolated_user_dir(ftype, user_id)
    env_dir = os.path.join(user_iso_dir, f"run_{fid}")
    os.makedirs(env_dir, exist_ok=True)

    prepare_runtime_dependencies(ftype, content, env_dir)

    target_file_path = os.path.join(env_dir, fname)
    try:
        with open(target_file_path, "w", encoding="utf-8") as f:
            f.write(content)
    except Exception:
        return False

    webhook_url = build_render_webhook_url(ftype, fname, fid=fid, user_id=user_id)
    file_info["webhook_url"] = webhook_url
    files[fid] = file_info
    write_json(FILES_DB, files)

    # ملفات HTML تُستضاف وتُقدّم مباشرة عبر مسار الويب المعزول الخاص بالمستخدم
    if ftype == "html":
        with _state_lock:
            bot_scripts[fid] = {
                "process": None,
                "file_name": fname,
                "file_type": ftype,
                "owner_id": user_id,
                "webhook_url": webhook_url,
                "static_hosted": True,
            }
        return True

    if fid in active_processes and active_processes[fid].poll() is None:
        return True

    log_path = os.path.join(LOGS_DIR, f"{fid}.log")
    try:
        log_file = open(log_path, "a", encoding="utf-8")
        if ftype == "py":
            cmd = [sys.executable, "-u", target_file_path]
            proc_env = {**os.environ, "PYTHONPATH": f"{env_dir}:{DEPS_CACHE_DIR}"}
        elif ftype == "php":
            # تشغيل PHP CLI + سيرفر ويب محلي للويب هوك على منفذ مخصص
            php_port = str(20000 + (sum(ord(c) for c in fid) % 15000))
            cmd = ["php", "-S", f"0.0.0.0:{php_port}", "-t", env_dir]
            proc_env = {**os.environ, "PHP_WEBHOOK_URL": webhook_url, "WEBHOOK_URL": webhook_url}
            file_info["php_port"] = int(php_port)
            files[fid] = file_info
            write_json(FILES_DB, files)
        elif ftype == "js":
            js_port = str(35000 + (sum(ord(c) for c in fid) % 15000))
            cmd = ["node", target_file_path]
            proc_env = {
                **os.environ,
                "PORT": js_port,
                "NODE_PATH": f"{env_dir}/node_modules",
                "WEBHOOK_URL": webhook_url,
                "RENDER_SERVER_URL": webhook_url,
            }
            file_info["js_port"] = int(js_port)
            files[fid] = file_info
            write_json(FILES_DB, files)
        else:
            cmd = [sys.executable, "-u", target_file_path]
            proc_env = {**os.environ, "PYTHONPATH": f"{env_dir}:{DEPS_CACHE_DIR}"}

        proc = subprocess.Popen(
            cmd,
            stdout=log_file,
            stderr=log_file,
            stdin=subprocess.PIPE,
            cwd=env_dir,
            start_new_session=True,
            env=proc_env,
        )
        with _state_lock:
            active_processes[fid] = proc
            bot_scripts[fid] = {
                "process": proc,
                "file_name": fname,
                "file_type": ftype,
                "owner_id": user_id,
                "webhook_url": webhook_url,
            }
            running_processes[fname] = proc
        return True
    except Exception as ex:
        logger.error(f"start_script error ({fid}, {ftype}): {ex}")
        return False


def stop_script(fid):
    with _state_lock:
        if fid in active_processes:
            proc = active_processes[fid]
            try:
                os.killpg(os.getpgid(proc.pid), 9)
            except Exception:
                try:
                    proc.terminate()
                except Exception:
                    pass
            del active_processes[fid]
        if fid in bot_scripts:
            fname = bot_scripts[fid].get("file_name")
            if fname in running_processes:
                del running_processes[fname]
            del bot_scripts[fid]
            return True
    return False


def is_file_running(fid, file_info=None):
    if fid in active_processes and active_processes[fid].poll() is None:
        return True
    info = file_info or read_json(FILES_DB).get(fid, {})
    if info.get("file_type") == "html" and info.get("status") == "active":
        return True
    return False


def write_proc(fid, cmd):
    with _state_lock:
        if fid in active_processes and active_processes[fid].poll() is None:
            try:
                proc = active_processes[fid]
                if proc.stdin:
                    proc.stdin.write(cmd.encode("utf-8") + b"\n")
                    proc.stdin.flush()
                    return True
            except Exception:
                pass
    return False


def create_zip(files_list, zip_name):
    zip_path = os.path.join(BASE_DIR, zip_name)
    with zipfile.ZipFile(zip_path, "w") as zipf:
        for file_path in files_list:
            if os.path.exists(file_path):
                zipf.write(file_path, os.path.basename(file_path))
    return zip_path


# ═══════════════════════════════════════════════════════════════
# 🌐 مسارات الويب والويب هوك على Render (PHP / JS / HTML)
# ═══════════════════════════════════════════════════════════════

@web_app.route("/")
@web_app.route("/health")
def render_health():
    return jsonify({"status": "ok", "service": "Ehab Unified Paid Host", "uptime": "24/7"}), 200


@web_app.route("/<file_stem>/سرفر التشغيل", methods=["GET", "POST", "PUT", "DELETE"])
@web_app.route("/<file_stem>/<path:subpath>", methods=["GET", "POST", "PUT", "DELETE"])
def render_dynamic_router(file_stem, subpath=None):
    routes = read_json(ROUTES_DB)
    files = read_json(FILES_DB)
    matched = None
    for fid, rdata in routes.items():
        if rdata.get("stem") == file_stem and fid in files and files[fid].get("status") == "active":
            matched = (fid, rdata, files[fid])
            break

    if not matched:
        return jsonify({"error": "Not found or inactive"}), 404

    fid, rdata, finfo = matched
    ftype = rdata.get("file_type")
    uid = finfo.get("user_id")
    fname = finfo.get("file_name")
    env_dir = os.path.join(get_isolated_user_dir(ftype, uid), f"run_{fid}")
    target_path = os.path.join(env_dir, fname)

    if ftype == "html":
        if os.path.exists(target_path):
            return send_from_directory(env_dir, fname)
        return "HTML file not found", 404

    if ftype == "php":
        # تشغيل ملف PHP وتمرير بيانات الويب هوك POST/GET
        if not os.path.exists(target_path):
            return "PHP file not found", 404
        try:
            body_data = request.get_data(as_text=True) or ""
            php_runner = (
                f"$raw = getenv('WEBHOOK_BODY') ?: '';"
                f"$_POST = json_decode($raw, true) ?: $_POST;"
                f"include '{target_path}';"
            )
            res = subprocess.run(
                ["php", "-r", php_runner],
                cwd=env_dir,
                env={
                    **os.environ,
                    "WEBHOOK_BODY": body_data,
                    "REQUEST_METHOD": request.method,
                    "QUERY_STRING": request.query_string.decode("utf-8", errors="ignore"),
                },
                capture_output=True,
                text=True,
                timeout=30,
            )
            output = res.stdout if res.returncode == 0 else (res.stderr or "PHP execution error")
            return output, 200 if res.returncode == 0 else 500
        except FileNotFoundError:
            return jsonify({"status": "php_cli_missing", "file": fname, "webhook_url": rdata.get("full_url")}), 200
        except Exception as ex:
            return jsonify({"error": str(ex)}), 500

    if ftype == "js":
        # تشغيل سرفر JS مع بيانات الطلب
        if not os.path.exists(target_path):
            return "JS file not found", 404
        try:
            body_data = request.get_data(as_text=True) or ""
            res = subprocess.run(
                ["node", target_path],
                cwd=env_dir,
                env={
                    **os.environ,
                    "NODE_PATH": f"{env_dir}/node_modules",
                    "WEBHOOK_BODY": body_data,
                    "REQUEST_METHOD": request.method,
                },
                capture_output=True,
                text=True,
                timeout=30,
            )
            output = res.stdout if res.returncode == 0 else (res.stderr or "JS execution error")
            return output, 200 if res.returncode == 0 else 500
        except FileNotFoundError:
            return jsonify({"status": "node_missing", "server": f"/{file_stem}/سرفر التشغيل", "webhook_url": rdata.get("full_url")}), 200
        except Exception as ex:
            return jsonify({"error": str(ex)}), 500

    return jsonify({"status": "running", "file": fname}), 200


def run_flask_server():
    try:
        web_app.run(host="0.0.0.0", port=RENDER_PORT, debug=False, use_reloader=False, threaded=True)
    except Exception as ex:
        logger.error(f"Flask server error: {ex}")


# ═══════════════════════════════════════════════════════════════
# 🎛 القوائم الرئيسية ولوحات التحكم
# ═══════════════════════════════════════════════════════════════

def main_kb(uid):
    structure = [
        [{"text": "رفع ملفات py", "callback_data": "nav_upload_py", "style": "success"}],
        [{"text": "رفع ملفات php", "callback_data": "nav_upload_php", "style": "success"}],
        [{"text": "رفع ملفات html", "callback_data": "nav_upload_html", "style": "success"}],
        [{"text": "رفع ملفات js", "callback_data": "nav_upload_js", "style": "success"}],
        [{"text": "💻 حالة ونظام السيرفر", "callback_data": "admin_system_status", "style": "primary"}],
        [{"text": "📜 الشروط والتعليمات", "callback_data": "ehab_5_e", "style": "danger"}],
        [{"text": "ملفاتي", "callback_data": "nav_files", "style": "primary"}, {"text": "المتجر", "callback_data": "nav_store", "style": "primary"}],
        [{"text": "محفظتي", "callback_data": "nav_wallet", "style": "primary"}, {"text": "حسابي", "callback_data": "nav_stats", "style": "primary"}],
        [{"text": "تثبيت مكتبة", "callback_data": "nav_lib", "style": "primary"}, {"text": "التعليمات", "callback_data": "nav_help", "style": "primary"}],
    ]
    if is_user_pro(uid):
        structure.append([{"text": "🔧 لوحة Pro", "callback_data": "nav_pro", "style": "success"}])
    structure.append([{"text": "👨‍💻 تواصل مع المطور", "url": DEV_TELEGRAM, "style": "primary"}])
    if is_admin(uid):
        structure.append([{"text": "⚙️ لوحة الإدارة", "callback_data": "nav_admin", "style": "danger"}])
    return build_keyboard(structure)


def pro_panel_kb(uid):
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(btn("📥 تحميل جميع الملفات", callback_data="pro_download_all", style="success"))
    kb.add(btn("🔍 فحص تلقائي", callback_data="pro_auto_fix", style="primary"))
    kb.add(btn("▶️ تشغيل تجريبي", callback_data="pro_test_run", style="primary"))
    kb.add(btn("🛒 بيع في المتجر", callback_data="pro_sell", style="primary"))
    kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="nav_main", style="primary"))
    return kb


def cancel_kb(data="cancel"):
    kb = types.InlineKeyboardMarkup()
    kb.add(btn("❌ إلغاء", callback_data=data, style="danger"))
    return kb


def back_kb(data="nav_main"):
    kb = types.InlineKeyboardMarkup()
    kb.add(btn("⎙● رجـــــوع ●⎙", callback_data=data, style="primary"))
    return kb


# ============ مسارات وأحداث لوحة تحكم النظام ============
def handle_admin_system(call):
    uid = call.from_user.id
    if not is_admin(uid):
        return bot.answer_callback_query(call.id, "❌ صلاحيات مشرف فقط!", show_alert=True)

    try:
        per = psutil.cpu_percent(interval=0.2, percpu=True)
        cpu_total = sum(per) / max(1, len(per))
        cores_line = " ".join(f"{p:.0f}%" for p in per) if len(per) <= 16 else f"{len(per)} نواة"
    except Exception:
        cpu_total = 0.0
        cores_line = "غير متاح"

    logical = psutil.cpu_count(logical=True) or 1
    physical = psutil.cpu_count(logical=False) or logical

    try:
        freq = psutil.cpu_freq()
        freq_s = f"{freq.current:.0f} MHz" if freq else "—"
    except Exception:
        freq_s = "—"

    try:
        load = " / ".join(f"{x:.2f}" for x in os.getloadavg())
    except Exception:
        load = "—"

    mem = psutil.virtual_memory()
    sw = psutil.swap_memory()

    try:
        disk = psutil.disk_usage(os.path.abspath("."))
    except Exception:
        disk = psutil.disk_usage("/")

    users_size = _dir_size(ISOLATED_ROOT)
    proc = psutil.Process()
    ip = _get_ipinfo()
    place = " - ".join(x for x in (ip.get("country"), ip.get("regionName"), ip.get("city")) if x) or "غير متاح"
    uname = platform.uname()

    try:
        boot = datetime.now() - datetime.fromtimestamp(proc.create_time())
    except Exception:
        boot = "مستمر"

    text = (
        f"<blockquote>💻 <b>معلومات النظام والسيرفر</b></blockquote>\n\n"
        f"<blockquote>"
        f"🌍 <b>الموقع:</b> {_esc(place)}\n"
        f"🌐 <b>IP:</b> <code>{_esc(str(ip.get('query', 'غير متاح')))}</code>\n"
        f"🏢 <b>المزود:</b> {_esc(str(ip.get('isp', '—')))}"
        f"</blockquote>\n\n"
        f"<blockquote>"
        f"🧠 <b>CPU:</b> {cpu_total:.0f}% | {freq_s}\n"
        f"⚙️ <b>Cores:</b> {physical} فعلي / {logical} منطقي\n"
        f"📊 <b>الأنوية:</b> {cores_line}\n"
        f"📈 <b>Load:</b> {load}"
        f"</blockquote>\n\n"
        f"<blockquote>"
        f"💾 <b>RAM:</b> {_gb(mem.used)}/{_gb(mem.total)} GB ({mem.percent}%)\n"
        f"✅ <b>متاح:</b> {_gb(mem.available)} GB\n"
        f"🔁 <b>Swap:</b> {_gb(sw.used)}/{_gb(sw.total)} GB"
        f"</blockquote>\n\n"
        f"<blockquote>"
        f"💽 <b>التخزين:</b> {_gb(disk.used)}/{_gb(disk.total)} GB ({disk.percent}%)\n"
        f"🆓 <b>فاضي:</b> {_gb(disk.free)} GB\n"
        f"📁 <b>التخزين المعزول:</b> {_mb(users_size)} MB"
        f"</blockquote>\n\n"
        f"<blockquote>"
        f"🤖 <b>البوت:</b> {_mb(proc.memory_info().rss)} MB | {proc.num_threads()} thread\n"
        f"▶️ <b>سكربتات شغالة:</b> {len(bot_scripts)}\n"
        f"⏱ <b>تشغيل البوت:</b> {str(boot).split('.')[0]}\n"
        f"🖥 <b>OS:</b> {uname.system} {uname.release} | Python {platform.python_version()}"
        f"</blockquote>"
    )

    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        btn("🧹 تنظيف الرامات", callback_data="sys_clean_ram", style="success"),
        btn("🗑 تنظيف المؤقتات", callback_data="sys_clean_tmp", style="success"),
    )
    kb.add(
        btn("📜 تنظيف اللوجات", callback_data="sys_clean_logs", style="primary"),
        btn("📈 استهلاك الرامات (Top)", callback_data="sys_top", style="primary"),
    )
    kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="nav_admin", style="danger"))

    try:
        edit_msg(call, text, kb)
    except Exception:
        send_msg(call.message.chat.id, text, kb)


def handle_sys_clean_ram(call):
    uid = call.from_user.id
    if not is_admin(uid):
        return bot.answer_callback_query(call.id, "❌ صلاحيات مشرف فقط!", show_alert=True)
    for _ in range(3):
        import gc
        gc.collect()
    try:
        import ctypes
        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except Exception:
        pass
    bot.answer_callback_query(call.id, "✅ تم تنظيف الرامات بنجاح!", show_alert=True)
    handle_admin_system(call)


def handle_sys_clean_tmp(call):
    uid = call.from_user.id
    if not is_admin(uid):
        return bot.answer_callback_query(call.id, "❌ صلاحيات مشرف فقط!", show_alert=True)
    freed, count = 0, 0
    cutoff = time.time() - 3600
    tmpdir = tempfile.gettempdir()
    try:
        for name in os.listdir(tmpdir):
            p = os.path.join(tmpdir, name)
            try:
                st = os.lstat(p)
                if hasattr(os, "getuid") and st.st_uid != os.getuid():
                    continue
                if st.st_mtime > cutoff:
                    continue
                size = _dir_size(p) if os.path.isdir(p) and not os.path.islink(p) else st.st_size
                if os.path.isdir(p) and not os.path.islink(p):
                    shutil.rmtree(p, ignore_errors=True)
                else:
                    os.remove(p)
                freed += size
                count += 1
            except OSError:
                pass
    except OSError:
        pass
    bot.answer_callback_query(call.id, f"🗑 تم تحرير {_mb(freed)} MB ({count} عنصر) بنجاح!", show_alert=True)
    handle_admin_system(call)


def handle_sys_clean_logs(call):
    uid = call.from_user.id
    if not is_admin(uid):
        return bot.answer_callback_query(call.id, "❌ صلاحيات مشرف فقط!", show_alert=True)
    freed, count = 0, 0
    limit = MAX_LOG_SIZE_KB * 1024
    try:
        for name in os.listdir(LOGS_DIR):
            if not name.endswith(".log") or name == "host.log":
                continue
            p = os.path.join(LOGS_DIR, name)
            try:
                size = os.path.getsize(p)
                if size > limit:
                    os.remove(p)
                    freed += size
                    count += 1
            except OSError:
                pass
    except OSError:
        pass
    bot.answer_callback_query(call.id, f"📜 تم تنظيف {count} ملف لوج ({_mb(freed)} MB) بنجاح!", show_alert=True)
    handle_admin_system(call)


def handle_sys_top(call):
    uid = call.from_user.id
    if not is_admin(uid):
        return bot.answer_callback_query(call.id, "❌ صلاحيات مشرف فقط!", show_alert=True)
    by_pid = {}
    for info in list(bot_scripts.values()):
        p = info.get("process")
        if p is not None and hasattr(p, "pid"):
            by_pid[p.pid] = info
    rows = []
    try:
        me = psutil.Process()
        procs = [me] + me.children(recursive=True)
        for pr in procs:
            try:
                rss = pr.memory_info().rss
                cpu = pr.cpu_percent(interval=None)
                rows.append((rss, pr.pid, cpu))
            except psutil.Error:
                pass
    except Exception:
        pass
    rows.sort(reverse=True)
    lines = []
    for rss, pid, cpu in rows[:8]:
        if pid == os.getpid():
            who = "🤖 البوت نفسه"
        elif pid in by_pid:
            inf = by_pid[pid]
            who = f"📄 {_esc(str(inf.get('file_name')))} (<code>{inf.get('owner_id')}</code>)"
        else:
            who = f"⚙️ PID {pid}"
        lines.append(f"{who} — <b>{_mb(rss)} MB</b> | CPU {cpu:.0f}%")
    body = "\n".join(lines) if lines else "مفيش بيانات"
    text = f"📈 <b>أكبر استهلاك للرامات:</b>\n\n{body}"
    kb = types.InlineKeyboardMarkup()
    kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="admin_system_status", style="danger"))
    edit_msg(call, text, kb)


# ============ مسار البدء /start و /admin ============
@bot.message_handler(commands=["start", "admin"])
def start_cmd(msg):
    try:
        uid = msg.from_user.id
        if is_bot_locked() and not is_admin(uid):
            try:
                bot.delete_message(msg.chat.id, msg.message_id)
            except Exception:
                pass
            locked_msg(msg.chat.id)
            return
        users = read_json(USERS_DB)
        clear_cancel(uid)
        first_name_raw = msg.from_user.first_name or "مستخدم"
        if str(uid) not in users:
            users[str(uid)] = {
                "username": msg.from_user.username,
                "first_name": first_name_raw,
                "last_name": msg.from_user.last_name,
                "points": 0.0,
                "balance": 0.0,
                "join_date": str(datetime.now().date()),
                "is_banned": 0,
                "expiry": None,
                "notifications": True,
            }
            write_json(USERS_DB, users)
            try:
                first = esc(f"{first_name_raw} {msg.from_user.last_name or ''}")
                user = msg.from_user.username or "لا يوجد"
                day2, _ = get_date_strings()
                cap = (
                    f"➖ <b>تم دخول شخص جديد الى البوت 👤•</b>\n"
                    f"➖ <b>إسم الشخص:</b> <a href=\"tg://user?id={uid}\">{first}</a> 📝•\n"
                    f"➖ <b>الحالة :</b> تم التحقق وليس روبوت ✅️ •\n"
                    f"➖ <b>ايديه :</b> <code>{uid}</code> 🆔️•\n"
                    f"➖ <b>معرف حسابه :</b> @{esc(user)} 📮•\n\n"
                    f"        🔰\n"
                    f"➖➖➖➖➖➖\n"
                    f"📆 - {day2}"
                )
                structure = [
                    [{"text": "👤 كشف العضو", "url": f"tg://openmessage?user_id={uid}", "style": "primary"}]
                ]
                for _adm in get_admins():
                    try:
                        photos = bot.get_user_profile_photos(uid)
                        if photos.total_count > 0:
                            bot.send_photo(CHANNEL_EHAB_ME, photos.photos[0][-1].file_id, caption=cap, parse_mode="HTML", reply_markup=build_keyboard(structure), message_effect_id=FIRE_EFFECT_ID)
                        else:
                            bot.send_message(CHANNEL_EHAB_ME, cap, parse_mode="HTML", reply_markup=build_keyboard(structure), message_effect_id=FIRE_EFFECT_ID)
                        break
                    except Exception:
                        pass
            except Exception:
                pass
        users = read_json(USERS_DB)
        if users.get(str(uid), {}).get("is_banned", 0) == 1:
            return bot.send_message(msg.chat.id, deco("🚫 محظور", "عذراً، تم حظرك نهائياً من استخدام البوت.", first_name_raw), message_effect_id=FIRE_EFFECT_ID)
        if not check_sub(uid):
            return sub_msg(msg.chat.id)
        try:
            bot.delete_message(msg.chat.id, msg.message_id)
        except Exception:
            pass
        u = users.get(str(uid), {})
        plan_label = "أدمن (مجاني 👑)" if is_admin(uid) else "مدفوع 💳"

        text = (
            f"<b>▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱</b>\n"
            f"<b>   🌟 أهلاً بك عزيزي  ⦗ {esc(first_name_raw)} ⦘ 🌟   </b>\n"
            f"<b>▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱</b>\n\n"
            f"<b>💌 ︙ ايدي المستخدم : <code>{msg.chat.id}</code></b>\n"
            f"<b>💰 ︙ رصيدك المالي : <tg-spoiler>{u.get('balance', 0.0)}</tg-spoiler> ₽</b>\n"
            f"<b>💎 ︙ نقاطك : <code>{u.get('points', 0)}</code></b>\n"
            f"<b>🏷 ︙ نوع الحساب : <code>{plan_label}</code></b>\n"
            f"<b>🚀 ︙ سرعة الاستضافة : فائقة (24/7)</b>\n\n"
            f"<b>💻 ︙ تحكم الآن بكافة الأقسام عبر الأزرار أدناه 👇</b>"
        )
        send_msg(msg.chat.id, deco("🏠 القائمة الرئيسية", text, first_name_raw), main_kb(uid), effect_id=FIRE_EFFECT_ID)
    except Exception as err:
        print(f"Start Error: {err}")


def sub_msg(chat_id):
    settings = get_settings()
    channels = settings.get("channels", [])
    if not channels:
        return
    kb = types.InlineKeyboardMarkup(row_width=1)
    for ch in channels:
        ch_username = ch["username"].replace("@", "")
        kb.add(btn(f"📢 {ch['name']}", url=f"[https://t.me/](https://t.me/){ch_username}", style="primary"))
    kb.add(btn("✅ تحقق من الاشتراك", callback_data="check_sub", style="success"))
    text = "🔔 <b>اشتراك إجباري مطلوب</b>\n\nيجب عليك الاشتراك في القنوات التالية لاستخدام البوت:"
    send_msg(chat_id, deco("🔔 اشتراك مطلوب", text), kb, effect_id=FIRE_EFFECT_ID)


def _prompt_upload_by_type(call, cid, uid, first_name_raw, ftype):
    ext_map = {"py": ".py", "php": ".php", "html": ".html", "js": ".js"}
    price_key_map = {
        "py": "python_upload_price",
        "php": "php_upload_price",
        "html": "html_upload_price",
        "js": "js_upload_price",
    }
    ext = ext_map.get(ftype, ".py")
    st_settings = get_settings()
    required_price = float(st_settings.get(price_key_map.get(ftype, "python_upload_price"), 1.0))
    users = read_json(USERS_DB)
    pts = float(users.get(str(uid), {}).get("points", 0))

    if not is_admin(uid) and pts < required_price:
        return bot.answer_callback_query(
            call.id,
            f"❌ الاستضافة مدفوعة للمستخدمين! رصيدك الحالي ({pts}) أقل من السعر المطلوب ({required_price} نقطة).",
            show_alert=True,
        )

    try:
        bot.delete_message(cid, call.message.message_id)
    except Exception:
        pass

    free_note = "مجاني للأدمن 👑" if is_admin(uid) else f"سعر الساعة: {required_price} نقطة (يُخصم فقط بعد موافقة الأدمن والتشغيل)"
    m = send_msg(
        cid,
        deco(
            f"📤 رفع ملفات {ftype.upper()}",
            f"📥 أرسل ملف <code>{ext}</code> الآن.\n\n"
            f"💰 <b>النظام:</b> {free_note}\n"
            f"🛡 <b>الحماية:</b> فحص فوري وحظر تلقائي لأي كود مشفر أو مخترق، ثم تعليق للمراجعة من الأدمن.",
            first_name_raw,
        ),
        cancel_kb(),
        effect_id=FIRE_EFFECT_ID,
    )
    save_message(cid, m.message_id)
    bot.register_next_step_handler(m, upload_step, m.message_id, ftype)


# ============ موجه الاستدعاءات الموحد ============
@bot.callback_query_handler(func=lambda call: True)
def callback_router(call):
    try:
        uid = call.from_user.id
        cid = call.message.chat.id
        data = call.data or ""
        users = read_json(USERS_DB)
        first_name_raw = call.from_user.first_name or "مستخدم"

        if is_bot_locked() and not is_admin(uid):
            bot.answer_callback_query(call.id, "🔒 البوت مغلق حالياً للصيانة!", show_alert=True)
            locked_msg(cid)
            return
        if str(uid) in users and users[str(uid)].get("is_banned", 0) == 1:
            return bot.answer_callback_query(call.id, "🚫 أنت محظور نهائياً من استخدام البوت!", show_alert=True)

        if data in ("cancel", "user_home", "nav_main", "back_main"):
            set_cancel(uid, True)
            bot.answer_callback_query(call.id, "✅ تم العودة للقائمة الرئيسية.")
            u = users.get(str(uid), {})
            plan_label = "أدمن (مجاني 👑)" if is_admin(uid) else "مدفوع 💳"
            text = (
                f"<b>▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱</b>\n"
                f"<b>   🌟 أهلاً بك عزيزي  ⦗ {esc(first_name_raw)} ⦘ 🌟   </b>\n"
                f"<b>▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱</b>\n\n"
                f"<b>💌 ︙ ايدي المستخدم : <code>{cid}</code></b>\n"
                f"<b>💰 ︙ رصيدك المالي : <tg-spoiler>{u.get('balance', 0.0)}</tg-spoiler> ₽</b>\n"
                f"<b>💎 ︙ نقاطك : <code>{u.get('points', 0)}</code></b>\n"
                f"<b>🏷 ︙ نوع الحساب : <code>{plan_label}</code></b>\n"
                f"<b>🚀 ︙ سرعة الاستضافة : فائقة (24/7)</b>\n\n"
                f"<b>💻 ︙ تحكم الآن بكافة الأقسام عبر الأزرار أدناه 👇</b>"
            )
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            send_msg(cid, deco("🏠 القائمة الرئيسية", text, first_name_raw), main_kb(uid), effect_id=FIRE_EFFECT_ID)
            return

        # أزرار رفع الملفات الأربعة المخصصة والصحيحة
        if data in ("nav_upload_py", "nav_upload"):
            _prompt_upload_by_type(call, cid, uid, first_name_raw, "py")
            return
        elif data == "nav_upload_php":
            _prompt_upload_by_type(call, cid, uid, first_name_raw, "php")
            return
        elif data == "nav_upload_html":
            _prompt_upload_by_type(call, cid, uid, first_name_raw, "html")
            return
        elif data == "nav_upload_js":
            _prompt_upload_by_type(call, cid, uid, first_name_raw, "js")
            return

        if data == "lib_menu":
            bot.edit_message_text(
                "📦 <b>قائمة المكتبات</b>\nاختر الخيار المناسب:",
                cid,
                call.message.message_id,
                parse_mode="HTML",
                reply_markup=lib_menu(),
            )
            return
        elif data == "install_lib":
            msg = bot.send_message(
                cid,
                "📥 <b>تثبيت مكتبة</b>\n\nأرسل اسم المكتبة:\nمثال: <code>telebot numpy pandas</code>",
                parse_mode="HTML",
            )
            bot.register_next_step_handler(msg, install_lib_step)
            return
        elif data == "remove_lib":
            msg = bot.send_message(
                cid,
                "📤 <b>إزالة مكتبة</b>\n\nأرسل اسم المكتبة لإزالتها:",
                parse_mode="HTML",
            )
            bot.register_next_step_handler(msg, remove_lib_step)
            return
        elif data == "list_libs":
            try:
                result = subprocess.run([sys.executable, "-m", "pip", "list"], capture_output=True, text=True, timeout=30)
                libs = (result.stdout or "")[:3000]
                bot.send_message(cid, f"📋 <b>المكتبات المثبتة:</b>\n<pre><code>{_esc(libs)}</code></pre>", parse_mode="HTML")
            except Exception:
                bot.send_message(cid, "❌ تعذر جلب قائمة المكتبات")
            return
        elif data == "list_files":
            files = [f for f in os.listdir(UPLOAD_FOLDER) if f.endswith((".py", ".php", ".html", ".js"))]
            if files:
                txt = "📂 <b>ملفاتك:</b>\n\n"
                for f in files:
                    status = "🟢 نشط" if f in running_processes else "🔴 متوقف"
                    size = os.path.getsize(os.path.join(UPLOAD_FOLDER, f))
                    txt += f"• <code>{_esc(f)}</code>\n  📊 {size / 1024:.1f}KB | {status}\n\n"
                bot.send_message(cid, txt, parse_mode="HTML")
            else:
                bot.send_message(cid, "📭 لا توجد ملفات لديك")
            return
        elif data == "scan_file":
            msg = bot.send_message(
                cid,
                "🔍 <b>فحص ملف</b>\n\nأرسل اسم الملف لفحصه:",
                parse_mode="HTML",
            )
            bot.register_next_step_handler(msg, scan_file_step)
            return

        if data == "admin_system_status":
            handle_admin_system(call)
            return
        elif data == "sys_clean_ram":
            handle_sys_clean_ram(call)
            return
        elif data == "sys_clean_tmp":
            handle_sys_clean_tmp(call)
            return
        elif data == "sys_clean_logs":
            handle_sys_clean_logs(call)
            return
        elif data == "sys_top":
            handle_sys_top(call)
            return

        if data == "cancel_admin":
            set_cancel(uid, True)
            if uid in admin_steps:
                del admin_steps[uid]
            bot.answer_callback_query(call.id, "✅ تم إلغاء العملية والعودة للإدارة.")
            admin_panel(call)
            return

        if data == "check_sub":
            if check_sub(uid):
                bot.answer_callback_query(call.id, "✅ تم التحقق بنجاح!")
                u = users.get(str(uid), {})
                text = (
                    f"<b>▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱</b>\n"
                    f"<b>   🌟 أهلاً بك عزيزي  ⦗ {esc(first_name_raw)} ⦘ 🌟   </b>\n"
                    f"<b>▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱</b>\n\n"
                    f"<b>💌 ︙ ايدي المستخدم : <code>{cid}</code></b>\n"
                    f"<b>💰 ︙ رصيدك المالي : <tg-spoiler>{u.get('balance', 0.0)}</tg-spoiler> ₽</b>\n"
                    f"<b>💎 ︙ نقاطك : <code>{u.get('points', 0)}</code></b>\n"
                    f"<b>🚀 ︙ سرعة الاستضافة : فائقة (24/7)</b>\n\n"
                    f"<b>💻 ︙ تحكم الآن بكافة الأقسام عبر الأزرار أدناه 👇</b>"
                )
                try:
                    bot.delete_message(cid, call.message.message_id)
                except Exception:
                    pass
                send_msg(cid, deco("🏠 القائمة الرئيسية", text, first_name_raw), main_kb(uid), effect_id=FIRE_EFFECT_ID)
            else:
                bot.answer_callback_query(call.id, "❌ لم تقم بالاشتراك في كافة القنوات!", show_alert=True)
            return

        if not check_sub(uid) and not is_admin(uid):
            bot.answer_callback_query(call.id, "❌ يجب الاشتراك في القنوات أولاً!", show_alert=True)
            return
        clear_cancel(uid)

        if data == "ehab_5_e":
            terms_text = (
                f"📜 <b>الشروط والتعليمات الكاملة لاستخدام الاستضافة والبوت</b>\n\n"
                f"<b>🤖 ما هو البوت وما يقدمه؟</b>\n"
                f"استضافة سحابية متكاملة لملفات PY و PHP و HTML و JS على Render بتشغيل 24/7.\n\n"
                f"<b>📋 القواعد الأساسية:</b>\n"
                f"1. <b>الدفع والصلاحيات:</b> الأدمن مجاني بالكامل؛ جميع المستخدمين مدفوعون ولا يُخصم الرصيد إلا عند اعتماد الأدمن وتشغيل الملف.\n"
                f"2. <b>الحماية والفحص:</b> يُحظر فوراً أي ملف مشفر أو معمّى أو يحاول الاختراق، ولا يُقبل أي ملف إلا بعد موافقة الأدمن.\n"
                f"3. <b>عزل التخزين:</b> لكل لغة ولكل مستخدم مجلد مستقل ومعزول تماماً."
            )
            kb = types.InlineKeyboardMarkup()
            kb.add(btn("🔙 رجوع للقائمة الرئيسية", callback_data="nav_main", style="primary"))
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            send_msg(cid, deco("📜 الشروط والتعليمات", terms_text, first_name_raw), kb, effect_id=FIRE_EFFECT_ID)
            return

        if data == "nav_pro":
            if not is_user_pro(uid):
                bot.answer_callback_query(call.id, "❌ هذه اللوحة مخصصة للأدمن فقط!", show_alert=True)
                return
            text = "🔧 <b>لوحة الأدمن المميزة</b>\n\nإدارة الملفات والعمليات الكاملة."
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            send_msg(cid, deco("🔧 لوحة Pro", text, first_name_raw), pro_panel_kb(uid), effect_id=FIRE_EFFECT_ID)
        elif data == "pro_download_all":
            if not is_user_pro(uid):
                bot.answer_callback_query(call.id, "❌ للأدمن فقط!", show_alert=True)
                return
            files = read_json(FILES_DB)
            u_files = {fid: f for fid, f in files.items() if int(f.get("user_id")) == int(uid) and f.get("status") == "active"}
            if not u_files:
                bot.answer_callback_query(call.id, "📂 لا توجد ملفات نشطة لديك!", show_alert=True)
                return
            decrypted_files = []
            for fid, finfo in u_files.items():
                if verify_file_access(fid, uid):
                    content = load_encrypted_file(fid, requester_uid=uid)
                    if content is not None:
                        ext = os.path.splitext(finfo.get("file_name", ".py"))[1] or ".py"
                        temp_path = os.path.join(BASE_DIR, f"temp_{fid}_{gen_id(4)}{ext}")
                        with open(temp_path, "w", encoding="utf-8") as f:
                            f.write(content)
                        decrypted_files.append(temp_path)
            if decrypted_files:
                zip_name = f"files_{uid}_{gen_id(4)}.zip"
                zip_path = create_zip(decrypted_files, zip_name)
                try:
                    with open(zip_path, "rb") as f:
                        bot.send_document(cid, f, caption="📦 جميع ملفاتك البرمجية في أرشيف مضغوط واحد:", message_effect_id=FIRE_EFFECT_ID)
                    for temp_file in decrypted_files:
                        try:
                            os.remove(temp_file)
                        except Exception:
                            pass
                    os.remove(zip_path)
                except Exception:
                    bot.answer_callback_query(call.id, "❌ حدث خطأ أثناء إنشاء الأرشيف!", show_alert=True)
            else:
                bot.answer_callback_query(call.id, "❌ لم يتم العثور على ملفات للتحميل!", show_alert=True)
        elif data in ("pro_auto_fix", "pro_test_run", "pro_sell"):
            if not is_user_pro(uid):
                bot.answer_callback_query(call.id, "❌ للأدمن فقط!", show_alert=True)
                return
            bot.answer_callback_query(call.id, "ℹ️ اختر ملفك من قسم (ملفاتي) لتشغيله أو فحصه أو إصلاحه.", show_alert=True)
        elif data == "nav_wallet":
            u = users.get(str(uid), {})
            free_adm = is_admin(uid)
            text = (
                f"💰 رصيدك الحالي: <code>{u.get('points', 0)}</code> نقطة | 💵 الرصيد المالي: <code>{u.get('balance', 0.0)}</code> ₽\n"
                f"💎 الرتبة: {'أدمن مجاني 👑' if free_adm else 'مستخدم مدفوع 💳'}\n\n"
                f"💡 لا يُخصم الرصيد أثناء المراجعة؛ يُخصم فقط عند اعتماد الأدمن وتشغيل الملف."
            )
            kb = types.InlineKeyboardMarkup(row_width=1)
            kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="nav_main", style="primary"))
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            send_msg(cid, deco("💼 محفظتي", text, first_name_raw), kb, effect_id=FIRE_EFFECT_ID)
        elif data == "nav_help":
            text = (
                "📖 <b>دليل الاستخدام الشامل</b>\n\n"
                "1. <b>اختر نوع الملف:</b> (PY / PHP / HTML / JS) وأرسل الملف.\n"
                "2. <b>الفحص والموافقة:</b> يُفحص الملف أمنياً فوراً ثم يُعرض للأدمن للاعتماد.\n"
                "3. <b>التشغيل والويب هوك:</b> يشتغل الملف تلقائياً في تخزين معزول وتُولد روابط Render لملفات PHP و JS."
            )
            kb = types.InlineKeyboardMarkup()
            kb.add(btn("👨‍💻 تواصل مع المطور", url=f"tg://user?id={ADMIN_ID}", style="primary"))
            kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="nav_main", style="primary"))
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            send_msg(cid, deco("📖 التعليمات", text, first_name_raw), kb, effect_id=FIRE_EFFECT_ID)
        elif data == "nav_files":
            files = read_json(FILES_DB)
            u_files = {fid: f for fid, f in files.items() if int(f.get("user_id", -1)) == int(uid)}
            if not u_files:
                return bot.answer_callback_query(call.id, "📂 لا توجد ملفات مرفوعة لديك حالياً!", show_alert=True)
            kb = types.InlineKeyboardMarkup(row_width=1)
            for fid, f in u_files.items():
                status = f.get("status", "active")
                if status == "pending":
                    icon = "⏳ قيد المراجعة"
                else:
                    running = is_file_running(fid, f)
                    icon = "🟢 يعمل" if running else "🔴 متوقف"
                ftype = (f.get("file_type") or "py").upper()
                kb.add(btn(f"{icon} | [{ftype}] {f.get('file_name', '?')[:22]}", callback_data=f"manage_{fid}", style="primary"))
            if is_user_pro(uid):
                kb.add(btn("📦 تحميل كافة الملفات (ZIP)", callback_data="pro_download_all", style="success"))

            kb.add(btn("🔙 القائمة الرئيسية 🔙", callback_data="nav_main", style="danger"))

            active_count = sum(1 for fid, f in u_files.items() if f.get("status") == "active" and is_file_running(fid, f))
            text = f"📊 إجمالي ملفاتك: {len(u_files)}\n🟢 يعمل الآن: {active_count}"
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            send_msg(cid, deco("📁 ملفاتي", text, first_name_raw), kb, effect_id=FIRE_EFFECT_ID)
        elif data.startswith("manage_"):
            file_panel(call, data.split("_", 1)[1])
        elif data.startswith("toggle_"):
            toggle_file(call, data.split("_", 1)[1])
        elif data.startswith("delc_"):
            fid = data.split("_", 1)[1]
            kb = types.InlineKeyboardMarkup(row_width=2)
            kb.add(
                btn("✅ نعم، احذف", callback_data=f"del_{fid}", style="danger"),
                btn("⎙● رجـــــوع ●⎙", callback_data=f"manage_{fid}", style="primary"),
            )
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            send_msg(cid, deco("🗑️ تأكيد الحذف", "هل أنت متأكد من رغبتك في حذف هذا الملف نهائياً؟", first_name_raw), kb, effect_id=FIRE_EFFECT_ID)
        elif data.startswith("del_"):
            delete_file(call, data.split("_", 1)[1])
        elif data.startswith("dl_"):
            download_file(call, data.split("_", 1)[1])
        elif data.startswith("term_") or data.startswith("rterm_"):
            terminal(call, data.split("_", 1)[1])
        elif data.startswith("inp_"):
            fid = data.split("_", 1)[1]
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            m = send_msg(cid, deco("⌨️ إدخال أمر", "اكتب الأمر أو النص المراد إرساله للسكريبت:", first_name_raw), cancel_kb(f"term_{fid}"), effect_id=FIRE_EFFECT_ID)
            save_message(cid, m.message_id)
            bot.register_next_step_handler(m, input_step, fid, m.message_id)
        elif data.startswith("chtoken_"):
            fid = data.split("_", 1)[1]
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            m = send_msg(cid, deco("🔑 تغيير التوكن", "أرسل التوكن الجديد للروبوت:", first_name_raw), cancel_kb(f"manage_{fid}"), effect_id=FIRE_EFFECT_ID)
            save_message(cid, m.message_id)
            bot.register_next_step_handler(m, token_step, fid, m.message_id)
        elif data.startswith("tokinfo_"):
            token_info(call, data.split("_", 1)[1])
        elif data.startswith("fai_"):
            cb_ai_repair_request(call)
        elif data.startswith("faic_"):
            cb_ai_repair_confirm(call)
        elif data.startswith("faix_"):
            bot.answer_callback_query(call.id, "❌ تم إلغاء طلب الإصلاح بواسطة الذكاء الاصطناعي.")
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
        elif data.startswith("flogs_"):
            parts = data.split("_")
            if len(parts) >= 3:
                owner_id, tok = parts[1], parts[2]
                files = read_json(FILES_DB)
                matched_fid = next((fid for fid, f in files.items() if str(f.get("user_id")) == str(owner_id) and file_token(f.get("file_name", "")) == tok), None)
                if matched_fid:
                    terminal(call, matched_fid)
                else:
                    bot.answer_callback_query(call.id, "📄 راجع سجل التشغيل من قسم ملفاتي.", show_alert=True)
        elif data.startswith("frestart_"):
            parts = data.split("_")
            if len(parts) >= 3:
                owner_id, tok = parts[1], parts[2]
                files = read_json(FILES_DB)
                matched_fid = next((fid for fid, f in files.items() if str(f.get("user_id")) == str(owner_id) and file_token(f.get("file_name", "")) == tok), None)
                if matched_fid:
                    stop_script(matched_fid)
                    ok_run = start_script(matched_fid)
                    bot.answer_callback_query(call.id, "🔄 تمت إعادة التشغيل بنجاح!" if ok_run else "❌ تعذّر إعادة التشغيل!", show_alert=True)
                else:
                    bot.answer_callback_query(call.id, "❌ لم يتم العثور على الملف!", show_alert=True)
        elif data == "nav_store":
            store_view(call)
        elif data.startswith("buy_"):
            buy_confirm(call, data.split("_", 1)[1])
        elif data.startswith("ebuy_"):
            buy_exec(call, data.split("_", 1)[1])
        elif data == "nav_lib":
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            m = send_msg(cid, deco("🛠 إدارة المكتبات", "اختر من قائمة المكتبات أو أرسل اسم المكتبة البرمجية لتثبيتها عبر pip:", first_name_raw), lib_menu(), effect_id=FIRE_EFFECT_ID)
            save_message(cid, m.message_id)
            bot.register_next_step_handler(m, lib_step, m.message_id)
        elif data == "nav_stats":
            files = read_json(FILES_DB)
            u = users.get(str(uid), {})
            u_files = [f for f in files.values() if int(f.get("user_id", -1)) == int(uid)]
            running = sum(1 for fid, f in files.items() if int(f.get("user_id", -1)) == int(uid) and is_file_running(fid, f))
            free_adm = is_admin(uid)
            text = (
                f"🆔 الآيدي: <code>{uid}</code>\n"
                f"🔗 المعرف: @{esc(u.get('username') or 'لا يوجد')}\n"
                f"📅 الانضمام: {u.get('join_date', 'اليوم')}\n\n"
                f"💎 الرتبة: {'أدمن مجاني 👑' if free_adm else 'مستخدم مدفوع 💳'}\n"
                f"💰 رصيد النقاط: <code>{u.get('points', 0)}</code>\n\n"
                f"📁 ملفاتك: {len(u_files)}\n"
                f"🟢 قيد التشغيل: {running}"
            )
            kb = types.InlineKeyboardMarkup()
            kb.add(btn("💼 محفظتي", callback_data="nav_wallet", style="primary"))
            kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="nav_main", style="primary"))
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            send_msg(cid, deco("📊 حسابي", text, first_name_raw), kb, effect_id=FIRE_EFFECT_ID)

        elif data == "nav_admin" and is_admin(uid):
            admin_panel(call)
        elif data == "adm_users" and is_admin(uid):
            users_panel(call)
        elif data.startswith("userpage_") and is_admin(uid):
            page = int(data.split("_", 1)[1])
            users_panel(call, page)
        elif data.startswith("uctrl_") and is_admin(uid):
            user_panel(call, data.split("_", 1)[1])
        elif data.startswith("ban_") and is_admin(uid):
            ban_toggle(call, data.split("_", 1)[1])
        elif data.startswith("pro_") and is_admin(uid):
            tuid = data.split("_", 1)[1]
            bot.answer_callback_query(call.id, "ℹ️ الأدمن مجاني بالكامل وباقي المستخدمين يخضعون للرصيد المدفوع.", show_alert=True)
        elif data == "adm_related_files" and is_admin(uid):
            pending_list(call)
        elif data.startswith("vpend_") and is_admin(uid):
            admin_view_pending_file(call, data.split("_", 1)[1])
        elif data.startswith("vdl_") and is_admin(uid):
            admin_download_pending_file(call, data.split("_", 1)[1])
        elif data.startswith("vapprove_") and is_admin(uid):
            admin_approve_file(call, data.split("_", 1)[1])
        elif data.startswith("vdel_") and is_admin(uid):
            admin_delete_pending_file(call, data.split("_", 1)[1])
        elif data == "adm_bot_manager" and is_admin(uid):
            bot_manager_panel(call)
        elif data.startswith("botact_") and is_admin(uid):
            ex = data.split("_", 2)
            handle_bot_action(call, ex[1], ex[2])
        elif data == "adm_stats" and is_admin(uid):
            admin_stats_view(call)
        elif data == "adm_add_balance" and is_admin(uid):
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            m = send_msg(cid, deco("➕ إضافة رصيد", "أرسل آيدي المستخدم المراد إضافة الرصيد إليه:", first_name_raw), cancel_kb("cancel_admin"), effect_id=FIRE_EFFECT_ID)
            save_message(cid, m.message_id)
            bot.register_next_step_handler(m, admin_add_balance_id_step, m.message_id)
        elif data == "adm_deduct_balance" and is_admin(uid):
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            m = send_msg(cid, deco("➖ خصم رصيد", "أرسل آيدي المستخدم المراد خصم الرصيد منه:", first_name_raw), cancel_kb("cancel_admin"), effect_id=FIRE_EFFECT_ID)
            save_message(cid, m.message_id)
            bot.register_next_step_handler(m, admin_deduct_balance_id_step, m.message_id)
        elif data == "adm_ban_id" and is_admin(uid):
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            m = send_msg(cid, deco("🚫 حظر آيدي", "أرسل الآيدي (ID) المراد حظره نهائياً من استخدام البوت:", first_name_raw), cancel_kb("cancel_admin"), effect_id=FIRE_EFFECT_ID)
            save_message(cid, m.message_id)
            bot.register_next_step_handler(m, admin_ban_id_step, m.message_id)
        elif data == "adm_unban_id" and is_admin(uid):
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            m = send_msg(cid, deco("✅ إلغاء حظر آيدي", "أرسل الآيدي (ID) المراد فك الحظر عنه وإعادة تفعيل حسابه:", first_name_raw), cancel_kb("cancel_admin"), effect_id=FIRE_EFFECT_ID)
            save_message(cid, m.message_id)
            bot.register_next_step_handler(m, admin_unban_id_step, m.message_id)
        elif data == "adm_restart_all" and is_admin(uid):
            restarted_count = 0
            files = read_json(FILES_DB)
            for fid, f_info in list(files.items()):
                if f_info.get("status") == "active":
                    stop_script(fid)
                    if start_script(fid):
                        restarted_count += 1
            bot.answer_callback_query(call.id, f"🔄 تمت إعادة تشغيل جميع الملفات النشطة بنجاح ({restarted_count} ملف)!", show_alert=True)
            admin_panel(call)
        elif data == "adm_stop_all" and is_admin(uid):
            stopped_count = len(active_processes)
            for fid in list(active_processes.keys()):
                stop_script(fid)
            bot.answer_callback_query(call.id, f"⏹ تم إيقاف جميع العمليات النشطة بنجاح ({stopped_count})!", show_alert=True)
            admin_panel(call)
        elif data == "adm_sub_count" and is_admin(uid):
            bot.answer_callback_query(call.id, f"👥 عدد المشتركين الإجمالي في البوت: {len(users)} مشترك", show_alert=True)
        elif data == "adm_broadcast" and is_admin(uid):
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            m = send_msg(cid, deco("📢 إذاعة عامة", "أرسل الرسالة (نصوص، صور، ملفات) لإذاعتها لكافة المستخدمين:", first_name_raw), cancel_kb("cancel_admin"), effect_id=FIRE_EFFECT_ID)
            save_message(cid, m.message_id)
            bot.register_next_step_handler(m, broadcast_step, m.message_id)
        elif data == "adm_channels_broadcast" and is_admin(uid):
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            m = send_msg(cid, deco("📢 إذاعة للقنوات", "أرسل الرسالة للإذاعة في قنوات الاشتراك الإجباري:", first_name_raw), cancel_kb("cancel_admin"), effect_id=FIRE_EFFECT_ID)
            save_message(cid, m.message_id)
            bot.register_next_step_handler(m, channels_broadcast_step, m.message_id)

        elif data == "admin_maintenance_on" and is_admin(uid):
            settings = get_settings()
            settings["bot_locked"] = True
            save_settings(settings)
            bot.answer_callback_query(call.id, "🔒 تم تفعيل وضع الصيانة بنجاح!", show_alert=True)
            admin_panel(call)
        elif data == "admin_maintenance_off" and is_admin(uid):
            settings = get_settings()
            settings["bot_locked"] = False
            save_settings(settings)
            bot.answer_callback_query(call.id, "🔓 تم إلغاء وضع الصيانة بنجاح!", show_alert=True)
            admin_panel(call)

        elif data == "adm_clean" and is_admin(uid):
            cleaned_count = 0
            try:
                for f in os.listdir(LOGS_DIR):
                    p = os.path.join(LOGS_DIR, f)
                    if os.path.isfile(p) and f != "host.log":
                        os.remove(p)
                        cleaned_count += 1
                for f in os.listdir(DOWNLOAD_DIR):
                    p = os.path.join(DOWNLOAD_DIR, f)
                    if os.path.isfile(p):
                        os.remove(p)
                        cleaned_count += 1
            except Exception as err:
                print(f"Clean error: {err}")
            bot.answer_callback_query(call.id, f"🧹 تم تنظيف ({cleaned_count}) عنصر مؤقت.", show_alert=True)
            admin_panel(call)

        elif data == "adm_speedup" and is_admin(uid):
            import gc
            gc.collect()
            bot.answer_callback_query(call.id, "🚀 تم تسريع البوت بنجاح!", show_alert=True)
            admin_panel(call)

        elif data == "adm_admins" and is_admin(uid):
            admins_panel(call)
        elif data == "add_admin" and is_main_admin(uid):
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            m = send_msg(cid, deco("➕ إضافة أدمن", "أرسل آيدي المستخدم الجديد:", first_name_raw), cancel_kb("cancel_admin"), effect_id=FIRE_EFFECT_ID)
            save_message(cid, m.message_id)
            bot.register_next_step_handler(m, add_admin_step, m.message_id)
        elif data.startswith("rmadmin_") and is_admin(uid):
            aid = int(data.split("_", 1)[1])
            if aid == ADMIN_ID:
                bot.answer_callback_query(call.id, "❌ لا يمكن إزالة المالك الرئيسي!", show_alert=True)
            elif remove_admin(aid):
                bot.answer_callback_query(call.id, "✅ تم إزالة الأدمن بنجاح.")
                admins_panel(call)
        elif data == "adm_channels" and is_admin(uid):
            channels_panel(call)
        elif data == "add_channel" and is_admin(uid):
            try:
                bot.delete_message(cid, call.message.message_id)
            except Exception:
                pass
            m = send_msg(cid, deco("📢 إضافة قناة", "أرسل معرف القناة (مثال: @ChannelName):", first_name_raw), cancel_kb("cancel_admin"), effect_id=FIRE_EFFECT_ID)
            save_message(cid, m.message_id)
            bot.register_next_step_handler(m, add_channel_step, m.message_id)
        elif data.startswith("delch_") and is_admin(uid):
            del_channel(call, int(data.split("_", 1)[1]))
    except Exception as err:
        print(f"Callback Error: {err}")


def pro_grant_step(msg, tuid, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    send_msg(msg.chat.id, deco("ℹ️ تنبيه", "الأدمن فقط مجاني بالكامل؛ باقي المستخدمين يخضعون للرصيد المدفوع.", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)


def cb_ai_repair_request(call):
    parsed = _get_ai_repair_file(call)
    if not parsed:
        bot.answer_callback_query(call.id, "❌ الملف غير موجود أو انتهت صلاحيته!", show_alert=True)
        return
    owner_id, file_name, _ = parsed
    token = file_token(file_name)
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        btn("أوافق وأكمل", callback_data=f"faic_{owner_id}_{token}", style="success"),
        btn("إلغاء", callback_data=f"faix_{owner_id}_{token}", style="danger"),
    )
    bot.send_message(
        call.message.chat.id,
        f"<blockquote><b>إصلاح وتعديل الملف بـ AI</b></blockquote>\n\n"
        f"<blockquote>لو كملت، هيتبعت محتوى <code>{escape(file_name)}</code> إلى خدمة "
        f"<code>ptero.pro</code> الخارجية لتحليله.</blockquote>",
        parse_mode="HTML",
        reply_markup=markup,
        message_effect_id=FIRE_EFFECT_ID,
    )
    bot.answer_callback_query(call.id)


def cb_ai_repair_confirm(call):
    parsed = _get_ai_repair_file(call)
    if not parsed:
        bot.answer_callback_query(call.id, "❌ حدث خطأ، لم يتم العثور على الملف!", show_alert=True)
        return
    owner_id, file_name, fid = parsed
    content = load_encrypted_file(fid, requester_uid=call.from_user.id)
    if not content:
        bot.answer_callback_query(call.id, "❌ تعذر قراءة محتوى الملف أو لا تملك صلاحية!", show_alert=True)
        return

    bot.answer_callback_query(call.id, "⏳ جاري إرسال الكود للذكاء الاصطناعي للمعالجة...")
    msg_wait = send_msg(call.message.chat.id, deco("🤖 جاري الإصلاح", "⏳ يتم الآن تحليل الكود وإصلاح المشاكل...", call.from_user.first_name or "مستخدم"), effect_id=FIRE_EFFECT_ID)

    try:
        fixed_code = repair_source(content, "قم بفحص وإصلاح هذا السكريبت وتصحيح أي أخطاء برمجية فيه", file_name)
        if not fixed_code:
            bot.edit_message_text("❌ لم يتم استلام رد صالح من خدمة الذكاء الاصطناعي.", call.message.chat.id, msg_wait.message_id, parse_mode="HTML")
            return

        fixed_filename = f"fixed_{file_name}"
        fixed_path = os.path.join(DOWNLOAD_DIR, fixed_filename)
        with open(fixed_path, "w", encoding="utf-8") as f:
            f.write(fixed_code)

        with open(fixed_path, "rb") as f:
            bot.send_document(call.message.chat.id, f, caption=f"🛠 النسخة المصححة لملف: {file_name}", message_effect_id=FIRE_EFFECT_ID)
        try:
            os.remove(fixed_path)
            bot.delete_message(call.message.chat.id, msg_wait.message_id)
        except Exception:
            pass
    except Exception as err:
        print(f"AI Repair Error: {err}")
        bot.answer_callback_query(call.id, "❌ حدث خطأ أثناء عملية المعالجة بالذكاء الاصطناعي!", show_alert=True)


def upload_step(msg, prompt_id, expected_type="py"):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"

    ext_map = {"py": ".py", "php": ".php", "html": ".html", "js": ".js"}
    price_key_map = {
        "py": "python_upload_price",
        "php": "php_upload_price",
        "html": "html_upload_price",
        "js": "js_upload_price",
    }
    expected_ext = ext_map.get(expected_type, ".py")

    if not msg.document or not msg.document.file_name.lower().endswith(expected_ext):
        send_msg(
            msg.chat.id,
            deco("❌ خطأ في نوع الملف", f"يجب إرسال ملف بصيغة <code>{expected_ext}</code> لهذا القسم.", first_name_raw),
            back_kb(f"nav_upload_{expected_type}"),
            effect_id=FIRE_EFFECT_ID,
        )
        return

    try:
        finfo = bot.get_file(msg.document.file_id)
        raw_bytes = bot.download_file(finfo.file_path)
        file_content = raw_bytes.decode("utf-8", errors="replace")

        if not enforce_security_or_ban(uid, file_content, msg.document.file_name, msg.chat.id, first_name_raw):
            return
    except Exception as err:
        print(f"Security check error: {err}")
        send_msg(msg.chat.id, deco("❌ خطأ", "تعذر قراءة أو فحص الملف بأمان.", first_name_raw), back_kb("nav_main"), effect_id=FIRE_EFFECT_ID)
        return

    users = read_json(USERS_DB)
    pts = float(users.get(str(uid), {}).get("points", 0))
    st_settings = get_settings()
    required_price = float(st_settings.get(price_key_map.get(expected_type, "python_upload_price"), 1.0))

    if not is_admin(uid) and pts < required_price:
        send_msg(
            msg.chat.id,
            deco("❌ رصيد غير كافي", f"الاستضافة مدفوعة للمستخدمين! رصيدك الحالي ({pts}) أقل من المطلوب ({required_price} نقطة).", first_name_raw),
            back_kb("nav_wallet"),
            effect_id=FIRE_EFFECT_ID,
        )
        return

    if is_admin(uid):
        complete_upload(msg.document, uid, hours=24, total_cost=0.0, file_type=expected_type, file_content=file_content)
        return

    m = send_msg(
        msg.chat.id,
        deco(
            "⏰ تحديد الساعات",
            f"الملف: <b>{escape(msg.document.file_name)}</b> (<code>{expected_type.upper()}</code>)\n\n"
            f"💰 رصيدك المتاح: <code>{pts}</code> نقطة\n"
            f"💵 سعر الساعة: {required_price} نقطة (يُخصم فقط عند اعتماد الأدمن وتشغيل الملف)\n\n"
            f"أرسل عدد الساعات المطلوبة للتشغيل:",
            first_name_raw,
        ),
        cancel_kb(),
        effect_id=FIRE_EFFECT_ID,
    )
    save_message(msg.chat.id, m.message_id)
    bot.register_next_step_handler(m, hours_step, msg.document, m.message_id, expected_type, file_content)


def hours_step(msg, doc, prompt_id, file_type="py", file_content=None):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    if not msg.text or not msg.text.strip().isdigit():
        send_msg(msg.chat.id, deco("❌ خطأ", "أرسل رقماً صحيحاً للساعات!", first_name_raw), back_kb(f"nav_upload_{file_type}"), effect_id=FIRE_EFFECT_ID)
        return
    hours = int(msg.text.strip())
    users = read_json(USERS_DB)
    pts = float(users.get(str(uid), {}).get("points", 0))
    st_settings = get_settings()
    price_key_map = {
        "py": "python_upload_price",
        "php": "php_upload_price",
        "html": "html_upload_price",
        "js": "js_upload_price",
    }
    required_price = float(st_settings.get(price_key_map.get(file_type, "python_upload_price"), 1.0))

    if hours < 1:
        send_msg(msg.chat.id, deco("❌ خطأ", "يجب اختيار ساعة واحدة على الأقل!", first_name_raw), back_kb(f"nav_upload_{file_type}"), effect_id=FIRE_EFFECT_ID)
        return
    total_cost = required_price * hours
    if not is_admin(uid) and total_cost > pts:
        send_msg(msg.chat.id, deco("❌ رصيد غير كافي", f"تحتاج إلى {total_cost} نقطة، ورصيدك الحالي {pts} نقطة.", first_name_raw), back_kb("nav_wallet"), effect_id=FIRE_EFFECT_ID)
        return

    if file_content is None:
        finfo = bot.get_file(doc.file_id)
        file_content = bot.download_file(finfo.file_path).decode("utf-8", errors="replace")

    complete_upload(doc, uid, hours, total_cost, file_type=file_type, file_content=file_content)


def complete_upload(doc, user_id, hours, total_cost, file_type="py", file_content=None):
    fid = gen_id()
    if file_content is None:
        finfo = bot.get_file(doc.file_id)
        file_content = bot.download_file(finfo.file_path).decode("utf-8", errors="replace")

    if not save_encrypted_file(fid, file_content, user_id, file_type=file_type):
        send_msg(user_id, deco("❌ خطأ", "فشل في حفظ وتشفير الملف بأمان!"), effect_id=FIRE_EFFECT_ID)
        return

    user_iso_dir = get_isolated_user_dir(file_type, user_id)
    safe_upload_path = os.path.join(user_iso_dir, f"{fid}_{os.path.basename(doc.file_name)}")
    try:
        with open(safe_upload_path, "w", encoding="utf-8") as uf:
            uf.write(file_content)
    except Exception:
        pass

    webhook_preview = build_render_webhook_url(file_type, doc.file_name, fid=fid, user_id=user_id)

    files = read_json(FILES_DB)
    files[fid] = {
        "user_id": int(user_id),
        "file_name": doc.file_name,
        "file_type": file_type,
        "type": "admin_free" if is_admin(user_id) else "paid",
        "status": "pending",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "hours": hours,
        "cost": 0.0 if is_admin(user_id) else float(total_cost),
        "paid": False,
        "webhook_url": webhook_preview,
    }
    write_json(FILES_DB, files)

    for adm in get_admins():
        try:
            admin_kb = build_keyboard([
                [
                    {"text": "📥 تحميل الملف", "callback_data": f"vdl_{fid}", "style": "primary"},
                    {"text": "✅ موافقة وتشغيل ✅", "callback_data": f"vapprove_{fid}", "style": "success"},
                ],
                [{"text": "❌ رفض ❌", "callback_data": f"vdel_{fid}", "style": "danger"}],
            ])
            bot.send_message(
                adm,
                f"📤 <b>طلب رفع ملف جديد معلق للفحص والموافقة:</b>\n\n"
                f"📄 الملف: <code>{escape(doc.file_name)}</code> (<code>{file_type.upper()}</code>)\n"
                f"👤 الآيدي: <code>{user_id}</code>\n"
                f"⏰ الساعات: {hours}\n"
                f"💵 التكلفة عند التشغيل: {'مجاني (أدمن)' if is_admin(user_id) else f'{total_cost} نقطة'}\n"
                f"🔗 الرابط المتوقع: <code>{escape(webhook_preview)}</code>",
                parse_mode="HTML",
                reply_markup=admin_kb,
                message_effect_id=FIRE_EFFECT_ID,
            )
        except Exception as err:
            print(f"Admin pending notify error: {err}")

    text = (
        f"⏳ <b>تم استلام ملفك وهو الآن قيد الفحص والموافقة من الأدمن.</b>\n\n"
        f"📄 <code>{escape(doc.file_name)}</code> (<code>{file_type.upper()}</code>)\n"
        f"⏰ الساعات: {hours}\n"
        f"💰 لن يُخصم أي رصيد إلا بعد موافقة الأدمن وتشغيل الملف."
    )
    send_msg(user_id, deco("⏳ قيد المراجعة", text), back_kb(), effect_id=FIRE_EFFECT_ID)


def pending_list(call):
    files = read_json(FILES_DB)
    pending = {fid: f for fid, f in files.items() if f.get("status") == "pending"}
    if not pending:
        return bot.answer_callback_query(call.id, "✅ لا توجد ملفات معلقة للفحص!", show_alert=True)
    kb = types.InlineKeyboardMarkup(row_width=1)
    for fid, f in pending.items():
        kb.add(btn(f"📄 [{(f.get('file_type') or 'py').upper()}] {f.get('file_name', '?')[:22]}", callback_data=f"vpend_{fid}", style="primary"))
    kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="nav_admin", style="primary"))
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_msg(call.message.chat.id, deco("⏳ الملفات المعلقة", f"عدد الملفات المعلقة: {len(pending)}", call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def admin_view_pending_file(call, fid):
    files = read_json(FILES_DB)
    if fid not in files:
        return bot.answer_callback_query(call.id, "❌ الملف غير موجود!", show_alert=True)
    f = files[fid]
    content = load_encrypted_file(fid, requester_uid=call.from_user.id)
    preview = escape(content[:800]) if content else "تعذر قراءة المحتوى"
    text = f"⏳ <b>معاينة الملف المعلق:</b>\n\n📄 الاسم: {escape(f.get('file_name', ''))}\n👤 صاحب الآيدي: <code>{f.get('user_id')}</code>\n⏰ الساعات: {f.get('hours')}\n\n<pre><code>{preview}</code></pre>"
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        btn("📥 تحميل الملف", callback_data=f"vdl_{fid}", style="primary"),
        btn("✅ موافقة وتشغيل ✅", callback_data=f"vapprove_{fid}", style="success"),
    )
    kb.add(
        btn("❌ رفض ❌", callback_data=f"vdel_{fid}", style="danger"),
        btn("⎙● رجـــــوع ●⎙", callback_data="adm_related_files", style="primary"),
    )
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_msg(call.message.chat.id, deco("⏳ مراجعة الملف المعلق", text, call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def admin_download_pending_file(call, fid):
    files = read_json(FILES_DB)
    if fid not in files:
        return bot.answer_callback_query(call.id, "❌ الملف غير موجود!", show_alert=True)
    content = load_encrypted_file(fid, requester_uid=call.from_user.id)
    if not content:
        return bot.answer_callback_query(call.id, "❌ تعذر تحميل الملف!", show_alert=True)
    try:
        ext = os.path.splitext(files[fid].get("file_name", ".py"))[1] or ".py"
        temp_path = os.path.join(BASE_DIR, f"temp_pend_{fid}{ext}")
        with open(temp_path, "w", encoding="utf-8") as f:
            f.write(content)
        with open(temp_path, "rb") as f:
            bot.send_document(call.message.chat.id, f, caption=f"📄 {files[fid]['file_name']} (معلق)", message_effect_id=FIRE_EFFECT_ID)
        os.remove(temp_path)
        bot.answer_callback_query(call.id, "✅ تم إرسال الملف بنجاح.")
    except Exception:
        bot.answer_callback_query(call.id, "❌ حدث خطأ أثناء إرسال الملف!", show_alert=True)


def admin_approve_file(call, fid):
    files = read_json(FILES_DB)
    if fid not in files:
        return bot.answer_callback_query(call.id, "❌ الملف غير موجود!", show_alert=True)
    f = files[fid]
    user_id = int(f["user_id"])
    ftype = f.get("file_type") or os.path.splitext(f.get("file_name", ".py"))[1].lstrip(".").lower()
    total_cost = float(f.get("cost", 0.0))

    # الأدمن مجاني بالكامل؛ المستخدم العادي يُخصم منه فقط عند الاعتماد والتشغيل
    if not is_admin(user_id) and total_cost > 0 and not f.get("paid", False):
        users = read_json(USERS_DB)
        uk = str(user_id)
        if uk not in users or float(users[uk].get("points", 0)) < total_cost:
            return bot.answer_callback_query(call.id, "❌ رصيد المستخدم غير كافٍ لإتمام التشغيل!", show_alert=True)
        users[uk]["points"] = float(users[uk].get("points", 0)) - total_cost
        write_json(USERS_DB, users)
        f["paid"] = True
        record_purchase_tx(user_id, f"host:{ftype}:{f.get('file_name')}", total_cost, status="paid")

    f["status"] = "active"
    f["file_type"] = ftype
    files[fid] = f
    write_json(FILES_DB, files)

    started = start_script(fid)
    if not started and f.get("paid"):
        refund_on_failure(user_id, f.get("file_name", fid), total_cost, "فشل بدء التشغيل بعد الاعتماد")

    webhook_url = build_render_webhook_url(ftype, f.get("file_name", ""), fid=fid, user_id=user_id)
    link_line = ""
    if ftype in ("php", "js", "html"):
        label = "الويب هوك" if ftype == "php" else ("سرفر التشغيل" if ftype == "js" else "الرابط")
        link_line = f"\n🔗 <b>{label} (Render):</b> <code>{escape(webhook_url)}</code>"

    try:
        status_txt = (
            f"تمت الموافقة على ملفك <b>{escape(f['file_name'])}</b> وتشغيله تلقائياً!"
            f"{link_line}"
            if started
            else f"تمت الموافقة على ملفك <b>{escape(f['file_name'])}</b>.{link_line}"
        )
        bot.send_message(user_id, deco("✅ تم قبول الملف وتشغيله", status_txt), message_effect_id=FIRE_EFFECT_ID)
    except Exception:
        pass

    bot.answer_callback_query(call.id, "✅ تمت الموافقة وتشغيل الملف بنجاح!")
    pending_list(call)


def admin_delete_pending_file(call, fid):
    files = read_json(FILES_DB)
    if fid not in files:
        return bot.answer_callback_query(call.id, "❌ الملف غير موجود!", show_alert=True)
    f = files[fid]
    user_id = int(f["user_id"])

    if f.get("paid") and float(f.get("cost", 0)) > 0:
        refund_on_failure(user_id, f.get("file_name", fid), f.get("cost", 0), "رفض الملف من الإدارة")

    try:
        os.remove(os.path.join(ENCRYPTED_DIR, f"{fid}.enc"))
    except Exception:
        pass
    del files[fid]
    write_json(FILES_DB, files)

    try:
        bot.send_message(user_id, deco("❌ رفض الملف", f"تم رفض وحذف ملفك <b>{escape(f['file_name'])}</b> من قبل الإدارة ولم يُخصم أي رصيد."), message_effect_id=FIRE_EFFECT_ID)
    except Exception:
        pass

    bot.answer_callback_query(call.id, "❌ تم رفض وحذف الملف بنجاح.")
    pending_list(call)


def file_panel(call, fid):
    uid = call.from_user.id
    if not verify_file_access(fid, uid):
        bot.answer_callback_query(call.id, "❌ لا تملك صلاحية الوصول لهذا الملف!", show_alert=True)
        return
    files = read_json(FILES_DB)
    if fid not in files:
        return bot.answer_callback_query(call.id, "❌ الملف غير موجود!")
    f = files[fid]
    content = load_encrypted_file(fid, requester_uid=uid)
    preview = escape(content[:1000]) if content else "تعذر القراءة"
    status = f.get("status", "active")
    ftype = (f.get("file_type") or "py").lower()
    webhook_url = f.get("webhook_url") or build_render_webhook_url(ftype, f.get("file_name", ""), fid=fid, user_id=f.get("user_id"))

    if status == "pending":
        running_text = "⏳ قيد المراجعة لدى الأدمن"
    else:
        running = is_file_running(fid, f)
        running_text = "يعمل ✅" if running else "متوقف ❌"

    link_info = f"\n🔗 <b>الرابط:</b> <code>{escape(webhook_url)}</code>" if ftype in ("php", "js", "html") else ""
    text = (
        f"📄 اسم الملف: {escape(f.get('file_name', ''))} (<code>{ftype.upper()}</code>)\n"
        f"🟢 الحالة: {running_text}{link_info}\n"
        f"📅 تاريخ الرفع: {f.get('created_at')}\n\n"
        f"🔍 المعاينة:\n<pre><code>{preview}</code></pre>"
    )
    kb = types.InlineKeyboardMarkup(row_width=2)
    if status == "active":
        is_run = is_file_running(fid, f)
        kb.add(
            btn("⏸ إيقاف" if is_run else "▶️ تشغيل", callback_data=f"toggle_{fid}", style="danger" if is_run else "success"),
            btn("📟 التيرمنال", callback_data=f"term_{fid}", style="primary"),
        )
        kb.add(
            btn("🔑 تغيير التوكن", callback_data=f"chtoken_{fid}", style="primary"),
            btn("ℹ️ معلومات التوكن", callback_data=f"tokinfo_{fid}", style="primary"),
        )
    kb.add(
        btn("📥 تحميل الملف", callback_data=f"dl_{fid}", style="primary"),
        btn("🛠️ إصلاح وتعديل بـ AI", callback_data=f"fai_{f.get('user_id')}_{file_token(f.get('file_name', ''))}", style="success"),
    )
    kb.add(
        btn("🗑️ حذف 🗑️", callback_data=f"delc_{fid}", style="danger"),
        btn("⎙● رجـــــوع ●⎙", callback_data="nav_files", style="primary"),
    )
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_msg(call.message.chat.id, deco("📁 إدارة الملف", text, call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def toggle_file(call, fid):
    uid = call.from_user.id
    if not verify_file_access(fid, uid):
        bot.answer_callback_query(call.id, "❌ لا تملك صلاحية!", show_alert=True)
        return
    running = is_file_running(fid)
    if running:
        stop_script(fid)
        bot.answer_callback_query(call.id, "✅ تم إيقاف الملف.")
    else:
        if start_script(fid):
            bot.answer_callback_query(call.id, "🚀 تم تشغيل الملف بنجاح.")
        else:
            bot.answer_callback_query(call.id, "❌ فشل في تشغيل الملف!")
    file_panel(call, fid)


def delete_file(call, fid):
    uid = call.from_user.id
    if not verify_file_access(fid, uid):
        bot.answer_callback_query(call.id, "❌ لا تملك صلاحية!", show_alert=True)
        return
    stop_script(fid)
    files = read_json(FILES_DB)
    if fid in files:
        finfo = files[fid]
        owner_id = finfo.get("user_id")
        ftype = finfo.get("file_type", "py")
        try:
            os.remove(os.path.join(ENCRYPTED_DIR, f"{fid}.enc"))
        except Exception:
            pass
        try:
            os.remove(os.path.join(get_isolated_user_dir(ftype, owner_id), f"{fid}.enc"))
        except Exception:
            pass
        try:
            os.remove(os.path.join(LOGS_DIR, f"{fid}.log"))
        except Exception:
            pass
        try:
            shutil.rmtree(os.path.join(get_isolated_user_dir(ftype, owner_id), f"run_{fid}"), ignore_errors=True)
        except Exception:
            pass
        del files[fid]
        write_json(FILES_DB, files)
        bot.answer_callback_query(call.id, "🗑️ تم حذف الملف بنجاح.")

    u_files = {k: v for k, v in files.items() if int(v.get("user_id", -1)) == int(uid)}
    if not u_files:
        kb = types.InlineKeyboardMarkup()
        kb.add(
            btn("📤 رفع ملف PY", callback_data="nav_upload_py", style="success"),
            btn("🏠 الرئيسية", callback_data="nav_main", style="primary"),
        )
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        send_msg(call.message.chat.id, deco("📁 ملفاتي", "لا توجد ملفات لديك حالياً.", call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)
    else:
        kb = types.InlineKeyboardMarkup(row_width=1)
        for k_id, f_val in u_files.items():
            kb.add(btn(f"📄 {f_val.get('file_name', '?')[:25]}", callback_data=f"manage_{k_id}", style="primary"))
        kb.add(btn("🔙 القائمة الرئيسية 🔙", callback_data="nav_main", style="danger"))
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        send_msg(call.message.chat.id, deco("📁 ملفاتي", f"📊 إجمالي الملفات المتبقية: {len(u_files)}", call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def download_file(call, fid):
    uid = call.from_user.id
    if not verify_file_access(fid, uid):
        bot.answer_callback_query(call.id, "❌ لا تملك صلاحية!", show_alert=True)
        return
    files = read_json(FILES_DB)
    if fid not in files:
        return bot.answer_callback_query(call.id, "❌ الملف غير موجود!")
    content = load_encrypted_file(fid, requester_uid=uid)
    if not content:
        bot.answer_callback_query(call.id, "❌ تعذر تحميل الملف!", show_alert=True)
        return
    try:
        ext = os.path.splitext(files[fid].get("file_name", ".py"))[1] or ".py"
        temp_path = os.path.join(BASE_DIR, f"temp_{fid}_{gen_id(4)}{ext}")
        with open(temp_path, "w", encoding="utf-8") as f:
            f.write(content)
        thumb = get_thumb()
        with open(temp_path, "rb") as f:
            if thumb:
                with open(thumb, "rb") as t:
                    bot.send_document(call.message.chat.id, f, thumb=t, caption=f"📄 {files[fid]['file_name']}", parse_mode="HTML", message_effect_id=FIRE_EFFECT_ID)
            else:
                bot.send_document(call.message.chat.id, f, caption=f"📄 {files[fid]['file_name']}", parse_mode="HTML", message_effect_id=FIRE_EFFECT_ID)
        os.remove(temp_path)
        bot.answer_callback_query(call.id, "✅ تم إرسال الملف بنجاح.")
    except Exception:
        bot.answer_callback_query(call.id, "❌ حدث خطأ أثناء التحميل!", show_alert=True)


def terminal(call, fid):
    uid = call.from_user.id
    if not verify_file_access(fid, uid):
        bot.answer_callback_query(call.id, "❌ لا تملك صلاحية!", show_alert=True)
        return
    files = read_json(FILES_DB)
    if fid not in files:
        return bot.answer_callback_query(call.id, "❌ الملف غير موجود!")
    running = is_file_running(fid, files[fid])
    output = get_logs(fid, 40)
    text = f"📄 الملف: {escape(files[fid]['file_name'])}\n🟢 الحالة: {'يعمل' if running else 'متوقف'}\n\n📺 <b>مخرجات التيرمنال:</b>\n{output}"
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        btn("🔄 تحديث السجل", callback_data=f"rterm_{fid}", style="primary"),
        btn("⌨️ إجابة / إدخال", callback_data=f"inp_{fid}", style="primary"),
    )
    kb.add(btn("⎙● رجـــــوع ●⎙", callback_data=f"manage_{fid}", style="primary"))
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_msg(call.message.chat.id, deco("📟 التيرمنال", text, call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def get_logs(fid, lines=40):
    log_path = os.path.join(LOGS_DIR, f"{fid}.log")
    try:
        if os.path.exists(log_path) and os.path.getsize(log_path) > 0:
            with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
                all_lines = f.readlines()
                last = all_lines[-lines:] if len(all_lines) > lines else all_lines
                output = "".join(last)
                safe = escape(output)
                if len(safe) > 3000:
                    safe = safe[:3000] + "\n..."
                return f"<pre><code>{safe}</code></pre>"
        return "📝 لا توجد سجلات مخرجات حتى الآن."
    except Exception:
        return "❌ خطأ في قراءة السجلات."


def input_step(msg, fid, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    if not msg.text:
        return
    if write_proc(fid, msg.text):
        text = f"✅ تم إرسال الأمر بنجاح:\n<code>{escape(msg.text)}</code>"
    else:
        text = "❌ السكريبت لا يعمل حالياً لتلقي الأوامر!"
    send_msg(msg.chat.id, deco("⌨️ إدخال", text, first_name_raw), back_kb(f"term_{fid}"), effect_id=FIRE_EFFECT_ID)


def token_step(msg, fid, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    if not msg.text:
        return
    token_val = msg.text.strip()
    content = load_encrypted_file(fid, requester_uid=uid)
    if not content:
        send_msg(msg.chat.id, deco("❌ خطأ", "تعذر تحميل الملف المشفر!", first_name_raw), back_kb(f"manage_{fid}"), effect_id=FIRE_EFFECT_ID)
        return
    keywords = ["TOKEN", "bot_token", "api_key", "tok", "TKN", "BOT_TKN", "API_TOKEN"]
    pattern = r"([\"'])\d{8,12}:[a-zA-Z0-9_-]{35,}([\"'])"
    new_content = re.sub(pattern, f"\\1{token_val}\\2", content)
    for kw in keywords:
        kw_pattern = rf"{kw}\s*=\s*([\"'][^\"']+[\"'])"
        new_content = re.sub(kw_pattern, f"{kw} = '{token_val}'", new_content)

    files = read_json(FILES_DB)
    if fid in files:
        user_id = files[fid].get("user_id")
        ftype = files[fid].get("file_type", "py")
        if save_encrypted_file(fid, new_content, user_id, file_type=ftype):
            text = "✅ تم تحديث التوكن بنجاح!\n\n⚠️ يرجى إعادة تشغيل السكريبت لتطبيق التغييرات."
        else:
            text = "❌ فشل في حفظ التغييرات!"
    else:
        text = "❌ الملف غير مسجل!"
    send_msg(msg.chat.id, deco("🔑 تغيير التوكن", text, first_name_raw), back_kb(f"manage_{fid}"), effect_id=FIRE_EFFECT_ID)


def token_info(call, fid):
    uid = call.from_user.id
    if not verify_file_access(fid, uid):
        bot.answer_callback_query(call.id, "❌ لا تملك صلاحية!", show_alert=True)
        return
    content = load_encrypted_file(fid, requester_uid=uid)
    if not content:
        bot.answer_callback_query(call.id, "❌ تعذر تحميل محتوى الملف!", show_alert=True)
        return
    try:
        tokens = re.findall(r"(\d{8,12}:[a-zA-Z0-9_-]{35,})", content)
        if not tokens:
            return bot.answer_callback_query(call.id, "🔍 لم يتم العثور على توكن بداخل الكود!", show_alert=True)
        token_val = tokens[0]
        url = f"[https://api.telegram.org/bot](https://api.telegram.org/bot){token_val}/getMe"
        res = requests.get(url, timeout=15).json()
        if res.get("ok"):
            info = res["result"]
            text = f"✅ التوكن صالح ويعمل بنجاح!\n\n🤖 اسم البوت: {escape(info.get('first_name', ''))}\n👤 معرف البوت: @{info.get('username')}\n🆔 آيدي البوت: <code>{info.get('id')}</code>"
        else:
            text = "❌ التوكن غير صالح أو منتهي الصلاحية."
        kb = types.InlineKeyboardMarkup()
        kb.add(btn("⎙● رجـــــوع ●⎙", callback_data=f"manage_{fid}", style="primary"))
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        send_msg(call.message.chat.id, deco("ℹ️ معلومات التوكن", text, call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)
    except Exception:
        bot.answer_callback_query(call.id, "❌ حدث خطأ أثناء فحص التوكن!", show_alert=True)


def lib_step(msg, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    if not msg.text:
        return
    lib = msg.text.strip()
    m = send_msg(msg.chat.id, deco("⏳ جاري التثبيت", f"جاري تثبيت المكتبة: <b>{escape(lib)}</b>...", first_name_raw), effect_id=FIRE_EFFECT_ID)
    save_message(msg.chat.id, m.message_id)
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--target", DEPS_CACHE_DIR, lib], timeout=120)
        text = f"✅ تم تثبيت المكتبة بنجاح: <b>{escape(lib)}</b>"
    except Exception:
        text = f"❌ فشل في تثبيت المكتبة: <b>{escape(lib)}</b>"
    try:
        bot.delete_message(msg.chat.id, m.message_id)
    except Exception:
        pass
    send_msg(msg.chat.id, deco("🛠 تثبيت مكتبة", text, first_name_raw), back_kb(), effect_id=FIRE_EFFECT_ID)


def broadcast_step(msg, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    users = read_json(USERS_DB)
    uids = list(users.keys())
    success, failed = 0, 0
    wait = send_msg(msg.chat.id, deco("📢 إذاعة عامة", f"⏳ جاري الإرسال إلى {len(uids)} مستخدم...", first_name_raw), effect_id=FIRE_EFFECT_ID)
    save_message(msg.chat.id, wait.message_id)

    markup = build_keyboard([[{"text": "👨‍💻 مراسلة المطور", "url": DEV_TELEGRAM, "style": "primary"}]])

    for user_id in uids:
        try:
            txt = f"<b>{escape(msg.text or msg.caption or '')}</b>\n\n<blockquote>إذاعة خاصة من إدارة البوت</blockquote>"
            if msg.content_type == "text":
                bot.send_message(user_id, txt, parse_mode="HTML", reply_markup=markup, message_effect_id=FIRE_EFFECT_ID)
            elif msg.content_type == "photo":
                bot.send_photo(user_id, msg.photo[-1].file_id, caption=txt, parse_mode="HTML", reply_markup=markup, message_effect_id=FIRE_EFFECT_ID)
            elif msg.content_type == "document":
                bot.send_document(user_id, msg.document.file_id, caption=txt, parse_mode="HTML", reply_markup=markup, message_effect_id=FIRE_EFFECT_ID)
            success += 1
            time.sleep(0.02)
        except Exception:
            failed += 1
    text = f"✅ اكتملت الإذاعة العامة بنجاح\n\n📫 تم الإرسال بنجاح: {success}\n❌ فشل الإرسال: {failed}\n📊 إجمالي المستخدمين: {len(uids)}"
    try:
        bot.delete_message(msg.chat.id, wait.message_id)
    except Exception:
        pass
    send_msg(msg.chat.id, deco("📢 إذاعة عامة", text, first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)


def channels_broadcast_step(msg, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    settings = get_settings()
    channels = settings.get("channels", [])
    if not channels:
        send_msg(msg.chat.id, deco("❌ خطأ", "لا توجد قنوات اشتراك إجباري مسجلة للإذاعة فيها!", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
        return

    success, failed = 0, 0
    wait = send_msg(msg.chat.id, deco("📢 إذاعة للقنوات", f"⏳ جاري الإرسال إلى {len(channels)} قناة...", first_name_raw), effect_id=FIRE_EFFECT_ID)
    save_message(msg.chat.id, wait.message_id)

    markup = build_keyboard([
        [{"text": "👨‍💻 مراسلة المطور", "url": DEV_TELEGRAM, "style": "primary"}],
        [{"text": "📢 قناة التحديث", "url": CHANNEL_EHAB_LINK, "style": "success"}],
        [{"text": "🔙 العودة إلى البوت", "url": f"[https://t.me/](https://t.me/){user_bot}", "style": "danger"}],
    ])

    txt = f"<b>{escape(msg.text or msg.caption or '')}</b>\n\n<blockquote>إذاعة إدارية للقنوات الرسمية</blockquote>"

    for ch in channels:
        try:
            bot.send_message(ch["username"], txt, parse_mode="HTML", reply_markup=markup, message_effect_id=FIRE_EFFECT_ID)
            success += 1
            time.sleep(0.05)
        except Exception:
            failed += 1

    text = f"✅ اكتملت إذاعة القنوات بنجاح\n\n📫 تم النشر في قنوات: {success}\n❌ فشل النشر: {failed}"
    try:
        bot.delete_message(msg.chat.id, wait.message_id)
    except Exception:
        pass
    send_msg(msg.chat.id, deco("📢 إذاعة للقنوات", text, first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)


def admin_ban_id_step(msg, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    if not msg.text or not msg.text.strip().isdigit():
        send_msg(msg.chat.id, deco("❌ خطأ", "آيدي غير صحيح!", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
        return
    target_id = msg.text.strip()
    users = read_json(USERS_DB)
    if target_id in users:
        users[target_id]["is_banned"] = 1
        write_json(USERS_DB, users)
        try:
            bot.send_message(int(target_id), deco("🚫 حظر آيدي", "تم حظرك نهائياً من استخدام البوت بواسطة الإدارة."), message_effect_id=FIRE_EFFECT_ID)
        except Exception:
            pass
        send_msg(msg.chat.id, deco("✅ تم الحظر بنجاح", f"تم حظر الآيدي <code>{target_id}</code> نهائياً بنجاح.", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
    else:
        users[target_id] = {"is_banned": 1, "points": 0, "balance": 0.0}
        write_json(USERS_DB, users)
        send_msg(msg.chat.id, deco("✅ تم الحظر بنجاح", f"تم حظر الآيدي <code>{target_id}</code> وإضافته لقائمة المحظورين بنجاح.", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)


def admin_unban_id_step(msg, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    if not msg.text or not msg.text.strip().isdigit():
        send_msg(msg.chat.id, deco("❌ خطأ", "آيدي غير صحيح!", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
        return
    target_id = msg.text.strip()
    users = read_json(USERS_DB)
    if target_id in users:
        users[target_id]["is_banned"] = 0
        write_json(USERS_DB, users)
        try:
            bot.send_message(int(target_id), deco("✅ إلغاء حظر آيدي", "تم فك الحظر عن حسابك وإعادة تفعيل صلاحياتك بنجاح."), message_effect_id=FIRE_EFFECT_ID)
        except Exception:
            pass
        send_msg(msg.chat.id, deco("✅ تم فك الحظر بنجاح", f"تم فك الحظر عن الآيدي <code>{target_id}</code> وإعادة تفعيله بنجاح.", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
    else:
        send_msg(msg.chat.id, deco("❌ خطأ", "هذا الآيدي غير موجود في قاعدة بيانات المستخدمين المحظورين!", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)


def bot_manager_panel(call):
    files = read_json(FILES_DB)
    if not files:
        return bot.answer_callback_query(call.id, "🤖 لا توجد بوتات مسجلة في الاستضافة!", show_alert=True)
    kb = types.InlineKeyboardMarkup(row_width=1)
    for fid, f in files.items():
        running = is_file_running(fid, f)
        status_icon = "🟢 يعمل" if running else "🔴 موقوف"
        kb.add(btn(f"{status_icon} - {f.get('file_name', '?')[:20]}", callback_data=f"botact_menu_{fid}", style="primary"))
    kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="nav_admin", style="primary"))
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_msg(call.message.chat.id, deco("🤖 إدارة وحذف بوتات الاستضافة", f"إجمالي البوتات والملفات: {len(files)}\nاختر بوت للتحكم به:", call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def handle_bot_action(call, action, fid):
    files = read_json(FILES_DB)
    f = files.get(fid)
    if not f:
        return bot.answer_callback_query(call.id, "❌ البوت غير موجود!")

    if action == "menu":
        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(
            btn("▶️ تشغيل", callback_data=f"botact_run_{fid}", style="success"),
            btn("⏸ إيقاف", callback_data=f"botact_stop_{fid}", style="danger"),
        )
        kb.add(
            btn("📥 تحميل", callback_data=f"botact_dl_{fid}", style="primary"),
            btn("🗑️ حذف 🗑️", callback_data=f"botact_del_{fid}", style="danger"),
        )
        kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="adm_bot_manager", style="primary"))
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        send_msg(call.message.chat.id, deco("🤖 إدارة البوت", f"اسم الملف: <b>{escape(f.get('file_name', ''))}</b>\nصاحب الآيدي: <code>{f.get('user_id')}</code>", call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)
    elif action == "run":
        start_script(fid)
        bot.answer_callback_query(call.id, "✅ تم تشغيل البوت بنجاح.")
        bot_manager_panel(call)
    elif action == "stop":
        stop_script(fid)
        bot.answer_callback_query(call.id, "⏸ تم إيقاف البوت بنجاح.")
        bot_manager_panel(call)
    elif action == "dl":
        download_file(call, fid)
    elif action == "del":
        stop_script(fid)
        try:
            os.remove(os.path.join(ENCRYPTED_DIR, f"{fid}.enc"))
        except Exception:
            pass
        if fid in files:
            del files[fid]
            write_json(FILES_DB, files)
        bot.answer_callback_query(call.id, "🗑️ تم حذف البوت نهائياً من الاستضافة.")
        bot_manager_panel(call)


def admin_stats_view(call):
    users = read_json(USERS_DB)
    files = read_json(FILES_DB)
    active_bots_count = sum(1 for fid, f in files.items() if f.get("status") == "active" and is_file_running(fid, f))
    total_balance = sum(u.get("balance", 0.0) for u in users.values())
    total_points = sum(u.get("points", 0) for u in users.values())

    text = (
        f"📊 <b>إحصائيات العمل الكاملة للبوت:</b>\n\n"
        f"👥 إجمالي المستخدمين: <code>{len(users)}</code>\n"
        f"💰 مجموع أرصدة المستخدمين: <code>{total_balance:.2f} ₽</code>\n"
        f"💎 مجموع نقاط المستخدمين: <code>{total_points}</code>\n"
        f"📁 إجمالي الملفات المرفوعة: <code>{len(files)}</code>\n"
        f"🟢 الملفات النشطة الآن: <code>{active_bots_count}</code>\n"
        f"⚙️ حالة السيرفر والاستضافة: <b>مستقرة وآمنة 100%</b>"
    )
    kb = types.InlineKeyboardMarkup()
    kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="nav_admin", style="primary"))
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_msg(call.message.chat.id, deco("📊 الإحصائيات الشاملة", text, call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def admin_panel(call):
    users = read_json(USERS_DB)
    files = read_json(FILES_DB)
    pending = [f for f in files.values() if f.get("status") == "pending"]
    active = sum(1 for fid, f in files.items() if f.get("status") == "active" and is_file_running(fid, f))
    settings = get_settings()
    locked = settings.get("bot_locked", False)
    current_upload_price = settings.get("python_upload_price", 1.0)

    text = (
        f"⚙️ <b>لوحة تحكم الإدارة العليا والشاملة</b>\n\n"
        f"👥 المستخدمين: {len(users)}\n"
        f"📁 إجمالي الملفات: {len(files)}\n"
        f"⏳ طلبات معلقة: {len(pending)}\n"
        f"🟢 الملفات النشطة: {active}\n"
        f"💵 سعر الساعة للمستخدمين: {current_upload_price} نقطة (الأدمن مجاني)\n\n"
        f"🔐 حالة البوت: {'مغلق للصيانة 🔒' if locked else 'مفتوح للعمل 🔓'}"
    )

    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.row(btn("💻 حالة ونظام السيرفر", callback_data="admin_system_status", style="primary"))
    kb.row(
        btn("🔒 تفعيل وضع الصيانة", callback_data="admin_maintenance_on", style="danger"),
        btn("🔓 إلغاء وضع الصيانة", callback_data="admin_maintenance_off", style="success"),
    )
    kb.row(
        btn("🔄 إعادة تشغيل البوتات", callback_data="adm_restart_all", style="success"),
        btn("⏹ إيقاف كل البوتات", callback_data="adm_stop_all", style="danger"),
    )
    kb.row(
        btn("🚫 حظر آيدي", callback_data="adm_ban_id", style="danger"),
        btn("✅ إلغاء حظر آيدي", callback_data="adm_unban_id", style="success"),
    )
    kb.row(
        btn("👥 معرفة المشتركين", callback_data="adm_sub_count", style="primary"),
        btn("📢 إذاعة عامة", callback_data="adm_broadcast", style="success"),
    )
    kb.row(
        btn("📢 إذاعة للقنوات", callback_data="adm_channels_broadcast", style="primary"),
        btn("📢 اشتراك إجباري", callback_data="adm_channels", style="primary"),
    )
    kb.row(
        btn("👥 إدارة المستخدمين", callback_data="adm_users", style="primary"),
        btn("👮 إدارة المشرفين", callback_data="adm_admins", style="primary"),
    )
    kb.row(
        btn("📁 الملفات المعلقة", callback_data="adm_related_files", style="primary"),
        btn("📊 الاحصائيات", callback_data="adm_stats", style="primary"),
    )
    kb.row(
        btn("🤖 حذف بوتات ", callback_data="adm_bot_manager", style="danger"),
        btn("⚡ تسريع البوت", callback_data="adm_speedup", style="success"),
    )
    kb.row(
        btn("🧹 تنظيف مخلفات ", callback_data="adm_clean", style="danger"),
        btn("➕ إضافة رصيد", callback_data="adm_add_balance", style="success"),
    )
    kb.row(
        btn("➖ خصم رصيد", callback_data="adm_deduct_balance", style="danger"),
        btn("⎙● رجـــــوع ●⎙", callback_data="nav_main", style="primary"),
    )
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_msg(call.message.chat.id, deco("⚙️ لوحة الإدارة", text, call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def users_panel(call, page=0):
    users = read_json(USERS_DB)
    user_ids = list(users.keys())
    items_per_page = 10
    total_pages = max(1, (len(user_ids) + items_per_page - 1) // items_per_page)
    start_idx = page * items_per_page
    end_idx = start_idx + items_per_page
    page_users = user_ids[start_idx:end_idx]
    kb = types.InlineKeyboardMarkup(row_width=2)
    for uid in page_users:
        u = users[uid]
        name = u.get("first_name", "مستخدم")
        kb.add(btn(f"👤 {name[:10]}", callback_data=f"uctrl_{uid}", style="primary"))
    nav_buttons = []
    if page > 0:
        nav_buttons.append(btn("◀️ السابق", callback_data=f"userpage_{page - 1}", style="primary"))
    if page < total_pages - 1:
        nav_buttons.append(btn("التالي ▶️", callback_data=f"userpage_{page + 1}", style="primary"))
    if nav_buttons:
        kb.row(*nav_buttons)
    kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="nav_admin", style="primary"))
    text = f"📊 الصفحة {page + 1} من {total_pages}\n👥 إجمالي المستخدمين: {len(users)}"
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_msg(call.message.chat.id, deco("👤 إدارة المستخدمين", text, call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def user_panel(call, tuid):
    users = read_json(USERS_DB)
    u = users.get(str(tuid))
    if not u:
        return
    banned = u.get("is_banned", 0) == 1
    free_adm = is_admin(int(tuid))
    files = read_json(FILES_DB)
    u_files = [f for f in files.values() if int(f.get("user_id", -1)) == int(tuid)]
    text = (
        f"🆔 الآيدي: <code>{tuid}</code>\n"
        f"🔗 المعرف: @{esc(u.get('username') or 'لا يوجد')}\n"
        f"📅 الانضمام: {u.get('join_date', 'اليوم')}\n\n"
        f"💰 النقاط: <code>{u.get('points', 0)}</code>\n"
        f"💎 الرتبة: {'أدمن مجاني 👑' if free_adm else 'مستخدم مدفوع 💳'}\n\n"
        f"📁 إجمالي ملفاته: {len(u_files)}\n"
        f"🚫 حالة الحظر: {'محظور ❌' if banned else 'نشط ✅'}"
    )
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        btn("🔓 فك الحظر" if banned else "🚫 حظر المستخدم", callback_data=f"ban_{tuid}", style="success" if banned else "danger"),
        btn("⎙● رجـــــوع ●⎙", callback_data="adm_users", style="primary"),
    )
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_msg(call.message.chat.id, deco("👤 تحكم بالمستخدم", text, call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def ban_toggle(call, tuid):
    users = read_json(USERS_DB)
    if str(tuid) in users:
        curr = users[str(tuid)].get("is_banned", 0)
        users[str(tuid)]["is_banned"] = 0 if curr == 1 else 1
        write_json(USERS_DB, users)
        try:
            if users[str(tuid)]["is_banned"] == 1:
                bot.send_message(int(tuid), deco("🚫 حظر", "تم حظرك نهائياً من استخدام البوت."), message_effect_id=FIRE_EFFECT_ID)
            else:
                bot.send_message(int(tuid), deco("✅ فك الحظر", "تم فك الحظر عن حسابك بنجاح."), message_effect_id=FIRE_EFFECT_ID)
        except Exception:
            pass
        bot.answer_callback_query(call.id, "✅ تم تغيير حالة الحظر بنجاح.")
        user_panel(call, tuid)


def store_view(call):
    store = read_json(STORE_DB)
    if not store:
        return bot.answer_callback_query(call.id, "🛒 المتجر فارغ حالياً!", show_alert=True)
    kb = types.InlineKeyboardMarkup(row_width=2)
    for sid, item in store.items():
        kb.add(btn(f"📦 {item['name'][:15]} • {item['price']}pt", callback_data=f"buy_{sid}", style="primary"))
    kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="nav_main", style="primary"))
    users = read_json(USERS_DB)
    text = f"🛒 <b>متجر الملفات الجاهزة والاستضافات</b>\n\n💰 رصيدك: <code>{users.get(str(call.from_user.id), {}).get('points', 0)}</code> نقطة"
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_msg(call.message.chat.id, deco("🛒 المتجر", text, call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def buy_confirm(call, sid):
    store = read_json(STORE_DB)
    item = store.get(sid)
    if not item:
        return
    users = read_json(USERS_DB)
    pts = users.get(str(call.from_user.id), {}).get("points", 0)
    text = f"📦 الملف: {escape(item['name'])}\n💰 السعر المطلوب: {item['price']} نقطة\n💵 رصيدك الحالي: <code>{pts}</code> نقطة\n\n{'✅ رصيدك يكفي لإتمام الشراء!' if pts >= item['price'] else '❌ رصيدك لا يكفي لشراء هذا الملف!'}"
    kb = types.InlineKeyboardMarkup(row_width=2)
    if pts >= item["price"]:
        kb.add(
            btn("✅ تأكيد الشراء", callback_data=f"ebuy_{sid}", style="success"),
            btn("⎙● رجـــــوع ●⎙", callback_data="nav_store", style="primary"),
        )
    else:
        kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="nav_store", style="primary"))
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_msg(call.message.chat.id, deco("🛒 تأكيد الشراء", text, call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def buy_exec(call, sid):
    uid = call.from_user.id
    users = read_json(USERS_DB)
    store = read_json(STORE_DB)
    item = store.get(sid)
    if not item:
        return bot.answer_callback_query(call.id, "❌ العنصر غير موجود!", show_alert=True)
    if not is_admin(uid) and users.get(str(uid), {}).get("points", 0) < item["price"]:
        return bot.answer_callback_query(call.id, "❌ نقاطك غير كافية!", show_alert=True)
    path = os.path.join(STORE_DIR, f"{sid}.py")
    if not os.path.exists(path):
        return bot.answer_callback_query(call.id, "❌ ملف العنصر غير متوفر حالياً؛ لم يُخصم رصيدك.", show_alert=True)
    try:
        thumb = get_thumb()
        with open(path, "rb") as f:
            if thumb:
                with open(thumb, "rb") as t:
                    bot.send_document(uid, f, thumb=t, caption=f"✅ تم شراء واستلام الملف بنجاح: {item['name']}", parse_mode="HTML", message_effect_id=FIRE_EFFECT_ID)
            else:
                bot.send_document(uid, f, caption=f"✅ تم شراء واستلام الملف بنجاح: {item['name']}", parse_mode="HTML", message_effect_id=FIRE_EFFECT_ID)
        if not is_admin(uid):
            users[str(uid)]["points"] -= item["price"]
            write_json(USERS_DB, users)
        record_purchase_tx(uid, f"store:{item['name']}", 0 if is_admin(uid) else item["price"], status="delivered")
        bot.answer_callback_query(call.id, "✅ تم تسليم الملف بنجاح!")
        store_view(call)
    except Exception:
        bot.answer_callback_query(call.id, "❌ تعذّر تسليم الملف؛ لم يُخصم أي رصيد!", show_alert=True)


def admins_panel(call):
    uid = call.from_user.id
    admins = get_admins()
    text = f"👮 قائمة المشرفين ({len(admins)}):\n\n"
    kb = types.InlineKeyboardMarkup(row_width=1)
    if is_main_admin(uid):
        kb.add(btn("➕ إضافة مشرف جديد", callback_data="add_admin", style="success"))
    for aid in admins:
        try:
            user = bot.get_chat(aid)
            name = user.first_name
            owner = "👑" if aid == ADMIN_ID else "👮"
            text += f"{owner} {escape(name)} - <code>{aid}</code>\n"
            if aid != ADMIN_ID and is_main_admin(uid):
                kb.add(btn(f"🗑️ إزالة {name[:10]}", callback_data=f"rmadmin_{aid}", style="danger"))
        except Exception:
            text += f"👮 <code>{aid}</code>\n"
            if aid != ADMIN_ID and is_main_admin(uid):
                kb.add(btn(f"🗑️ إزالة {aid}", callback_data=f"rmadmin_{aid}", style="danger"))
    kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="nav_admin", style="primary"))
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_msg(call.message.chat.id, deco("👮 المشرفين", text, call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def add_admin_step(msg, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    if not is_main_admin(uid):
        send_msg(msg.chat.id, deco("❌ خطأ", "هذا الأمر مخصص للمالك الرئيسي فقط!", first_name_raw), back_kb("adm_admins"), effect_id=FIRE_EFFECT_ID)
        return
    if not msg.text or not msg.text.strip().isdigit():
        send_msg(msg.chat.id, deco("❌ خطأ", "آيدي غير صحيح! أرسل أرقاماً فقط.", first_name_raw), back_kb("adm_admins"), effect_id=FIRE_EFFECT_ID)
        return
    new_id = int(msg.text.strip())
    if add_admin(new_id):
        try:
            bot.send_message(new_id, deco("🎉 مبارك", "تم تعيينك مشرفاً جديداً في البوت!"), message_effect_id=FIRE_EFFECT_ID)
        except Exception:
            pass
        text = f"✅ تم إضافة المشرف بنجاح:\n<code>{new_id}</code>"
    else:
        text = "❌ هذا المستخدم مشرف مسبقاً!"
    send_msg(msg.chat.id, deco("👮 إضافة مشرف", text, first_name_raw), back_kb("adm_admins"), effect_id=FIRE_EFFECT_ID)


def channels_panel(call):
    settings = get_settings()
    channels = settings.get("channels", [])
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(btn("➕ إضافة قناة اشتراك", callback_data="add_channel", style="success"))
    for i, ch in enumerate(channels):
        kb.add(btn(f"🗑️ حذف {ch['name']}", callback_data=f"delch_{i}", style="danger"))
    kb.add(btn("⎙● رجـــــوع ●⎙", callback_data="nav_admin", style="primary"))
    text = f"📊 القنوات الإجبارية المفعلة: {len(channels)}"
    if channels:
        text += "\n\n"
        for ch in channels:
            text += f"📢 {escape(ch['name'])} ({escape(ch['username'])})\n"
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_msg(call.message.chat.id, deco("📢 قنوات الاشتراك الإجباري", text, call.from_user.first_name or "مستخدم"), kb, effect_id=FIRE_EFFECT_ID)


def add_channel_step(msg, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    if not msg.text:
        return
    username = msg.text.strip()
    if not username.startswith("@"):
        send_msg(msg.chat.id, deco("❌ خطأ", "يجب أن تبدأ معرف القناة بـ @", first_name_raw), back_kb("adm_channels"), effect_id=FIRE_EFFECT_ID)
        return
    try:
        chat = bot.get_chat(username)
        settings = get_settings()
        settings["channels"] = settings.get("channels", []) + [{"username": username, "name": chat.title}]
        save_settings(settings)
        send_msg(msg.chat.id, deco("✅ تم بنجاح", f"تم إضافة القناة: {escape(chat.title)}", first_name_raw), back_kb("adm_channels"), effect_id=FIRE_EFFECT_ID)
    except Exception:
        send_msg(msg.chat.id, deco("❌ خطأ", "تعذر العثور على القناة!", first_name_raw), back_kb("adm_channels"), effect_id=FIRE_EFFECT_ID)


def del_channel(call, index):
    settings = get_settings()
    try:
        channels = settings.get("channels", [])
        if 0 <= index < len(channels):
            name = channels[index]["name"]
            del channels[index]
            settings["channels"] = channels
            save_settings(settings)
            bot.answer_callback_query(call.id, f"✅ تم حذف القناة: {name}")
        channels_panel(call)
    except Exception:
        bot.answer_callback_query(call.id, "❌ حدث خطأ!")


def admin_add_balance_id_step(msg, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    if not msg.text or not msg.text.strip().isdigit():
        send_msg(msg.chat.id, deco("❌ خطأ", "آيدي غير صحيح!", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
        return
    target_id = msg.text.strip()
    admin_steps[uid] = {"target_id": target_id}
    m = send_msg(msg.chat.id, deco("➕ إضافة رصيد", f"المستخدم المستهدف: <code>{target_id}</code>\n\nكم تريد رصيد إضافي لهذا الشخص؟ (أرسل النقاط):", first_name_raw), cancel_kb("cancel_admin"), effect_id=FIRE_EFFECT_ID)
    save_message(msg.chat.id, m.message_id)
    bot.register_next_step_handler(m, admin_add_balance_amount_step, m.message_id)


def admin_add_balance_amount_step(msg, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    if not msg.text or not msg.text.strip().isdigit():
        send_msg(msg.chat.id, deco("❌ خطأ", "كمية رصيد غير صحيحة!", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
        return
    amount = int(msg.text.strip())
    target_id = admin_steps.get(uid, {}).get("target_id")
    if not target_id:
        send_msg(msg.chat.id, deco("❌ خطأ", "حدث خطأ في استرجاع الآيدي!", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
        return
    users = read_json(USERS_DB)
    if target_id in users:
        users[target_id]["points"] = users[target_id].get("points", 0) + amount
        users[target_id]["balance"] = users[target_id].get("balance", 0.0) + float(amount)
        write_json(USERS_DB, users)
        try:
            bot.send_message(int(target_id), deco("💰 إضافة رصيد", f"تم إضافة <b>{amount}</b> رصيد ونقاط إلى حسابك من قبل الإدارة!"), message_effect_id=FIRE_EFFECT_ID)
        except Exception:
            pass
        send_msg(msg.chat.id, deco("✅ تم بنجاح", f"تم إضافة {amount} للمستخدم <code>{target_id}</code> وتم إشعاره تلقائياً.", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
    else:
        send_msg(msg.chat.id, deco("❌ خطأ", "المستخدم غير موجود!", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
    if uid in admin_steps:
        del admin_steps[uid]


def admin_deduct_balance_id_step(msg, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    if not msg.text or not msg.text.strip().isdigit():
        send_msg(msg.chat.id, deco("❌ خطأ", "آيدي غير صحيح!", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
        return
    target_id = msg.text.strip()
    admin_steps[uid] = {"target_id": target_id}
    m = send_msg(msg.chat.id, deco("➖ خصم رصيد", f"المستخدم المستهدف: <code>{target_id}</code>\n\nكم تريد خصم رصيد من هذا الشخص؟", first_name_raw), cancel_kb("cancel_admin"), effect_id=FIRE_EFFECT_ID)
    save_message(msg.chat.id, m.message_id)
    bot.register_next_step_handler(m, admin_deduct_balance_amount_step, m.message_id)


def admin_deduct_balance_amount_step(msg, prompt_id):
    uid = msg.from_user.id
    if is_cancelled(uid):
        clear_cancel(uid)
        return
    del_msg(msg.chat.id, prompt_id, msg.message_id)
    first_name_raw = msg.from_user.first_name or "مستخدم"
    if not msg.text or not msg.text.strip().isdigit():
        send_msg(msg.chat.id, deco("❌ خطأ", "كمية غير صحيحة!", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
        return
    amount = int(msg.text.strip())
    target_id = admin_steps.get(uid, {}).get("target_id")
    if not target_id:
        send_msg(msg.chat.id, deco("❌ خطأ", "خطأ في استرجاع الآيدي!", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
        return
    users = read_json(USERS_DB)
    if target_id in users:
        curr = users[target_id].get("points", 0)
        users[target_id]["points"] = max(0, curr - amount)
        users[target_id]["balance"] = max(0.0, users[target_id].get("balance", 0.0) - float(amount))
        write_json(USERS_DB, users)
        try:
            bot.send_message(int(target_id), deco("➖ خصم رصيد", f"تم خصم <b>{amount}</b> من حسابك من قبل الإدارة!"), message_effect_id=FIRE_EFFECT_ID)
        except Exception:
            pass
        send_msg(msg.chat.id, deco("✅ تم بنجاح", f"تم خصم {amount} من المستخدم <code>{target_id}</code> بنجاح.", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
    else:
        send_msg(msg.chat.id, deco("❌ خطأ", "المستخدم غير موجود!", first_name_raw), back_kb("nav_admin"), effect_id=FIRE_EFFECT_ID)
    if uid in admin_steps:
        del admin_steps[uid]


# ============ مراقبة العمليات 24/7 وإطلاق البوت + سيرفر Render ============
def monitor():
    while True:
        try:
            files = read_json(FILES_DB)
            with _state_lock:
                for fid in list(active_processes.keys()):
                    proc = active_processes.get(fid)
                    if not proc or proc.poll() is not None:
                        if fid in active_processes:
                            del active_processes[fid]
                        if fid in bot_scripts:
                            fname = bot_scripts[fid].get("file_name")
                            if fname in running_processes:
                                del running_processes[fname]
                            del bot_scripts[fid]
            # إعادة تشغيل الملفات النشطة تلقائياً لضمان عملها 24 ساعة
            for fid, finfo in list(files.items()):
                if finfo.get("status") == "active" and finfo.get("file_type") in ("py", "php", "js"):
                    if fid not in active_processes or active_processes[fid].poll() is not None:
                        start_script(fid)
        except Exception as err:
            print(f"Monitor Error: {err}")
        time.sleep(30)


init_db()

threading.Thread(target=run_flask_server, daemon=True).start()
threading.Thread(target=monitor, daemon=True).start()

print("=" * 60)
print("𝗘𝗛𝗔𝗕 𝗔𝗟-𝗛𝗢𝗨𝗕𝗔𝗡𝗜 BOT — UNIFIED PAID HOST & SECURITY (24/7)")
print("=" * 60)



if __name__ == "__main__":
    configure_bot_commands()
    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=60, long_polling_timeout=60)
        except Exception as err:
            print(f"Polling Error: {err}")
            time.sleep(3)

