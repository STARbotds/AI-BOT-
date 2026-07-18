import requests
import time
import telebot
import urllib3
import ssl
from requests.adapters import HTTPAdapter
from urllib3.poolmanager import PoolManager

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BOT_TOKEN = "8805602220:AAE_qAD5qITEVvu33FMjfaiL3sXu19tfV_E"  # Вставь СВЕЖИЙ токен!
AUTH_STRING = "MDE5Zjc0YzYtMTU2My03ZmNlLWJlN2MtZmRiNzUyZmI4NDIyOmE0MGI1YjhlLTQzMDItNDExZS04NzhiLWQwMTE4YjUyZTNmYg=="

# СОЗДАЁМ СЕССИЮ, КОТОРАЯ ИГНОРИРУЕТ SSL
class InsecureAdapter(HTTPAdapter):
    def init_poolmanager(self, *args, **kwargs):
        kwargs['ssl_version'] = ssl.PROTOCOL_TLSv1_2
        kwargs['cert_reqs'] = ssl.CERT_NONE
        kwargs['assert_hostname'] = False
        return super().init_poolmanager(*args, **kwargs)

session = requests.Session()
session.mount('https://', InsecureAdapter())

bot = telebot.TeleBot(BOT_TOKEN)

def get_token():
    url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
    headers = {
        "Authorization": f"Basic {AUTH_STRING}",
        "Content-Type": "application/x-www-form-urlencoded",
        "RqUID": "12345678-1234-1234-1234-123456789012"
    }
    data = {"scope": "GIGACHAT_API_PERS"}
    response = session.post(url, headers=headers, data=data, verify=False)
    return response.json()["access_token"]

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "👋 Отправь описание, и я нарисую картинку через Кандинский!")

@bot.message_handler(func=lambda message: True)
def gen(message):
    bot.reply_to(message, f"🎨 Рисую: {message.text}...")
    try:
        token = get_token()
        headers = {"Authorization": f"Bearer {token}"}
        payload = {
            "model": "Kandinsky",
            "prompt": message.text,
            "width": 1024,
            "height": 1024
        }
        resp = session.post("https://api.gigachat.ru/v1/images/generations", headers=headers, json=payload, verify=False)
        img_url = resp.json()["data"][0]["url"]
        img = session.get(img_url, verify=False).content
        with open("img.jpg", "wb") as f:
            f.write(img)
        bot.send_photo(message.chat.id, open("img.jpg", "rb"))
    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {e}")

print("✅ БОТ ЗАПУЩЕН (SSL ОТКЛЮЧЁН)!")
bot.polling()