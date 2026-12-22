import telebot
import requests
from telebot import types

bot = telebot.TeleBot("7095931196:AAFWpBvcQeZh_PhuEGEUlDvVTdEjrL7R77Y")


def convert(amount, from_valute, to_valute):
    url = f"https://open.er-api.com/v6/latest/{from_valute}"

    try:
        response = requests.get(url, timeout=3)
        print(response.status_code)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException:
        return "Ошибка запроса к серверу"

    if data.get("result") != "success":
        return "К сожалению, нет такой исходной валюты"

    if to_valute not in data.get("rates", {}):
        return "К сожалению, нет такой целевой валюты"

    result = round(amount * data["rates"][to_valute], 2)
    print(f"Перевод выполнен: {amount} {from_valute} = {result} {to_valute}")
    return result


special_symbols = "!@#$%^&*.,()_+\"№;%:?*\\/1234567890-"


def spec_symbols(text):
    return any(char in special_symbols for char in text)


@bot.message_handler(commands=["start", "status"])
def get_ready(message):
    bot.send_message(message.chat.id,
                     '⚡️Привет. Бот полностью работает. Доступны команды ⚡️\n' 
                     '⚡️ /convert\n' 
                     '⚡️ /ver.\n'
                     '⚡️ /cancel.\n'
                     'P.S. Если вы используете этого Телеграмм - Бота в группе, '
                     'отвечайте ему на сообщения, иначе он будет игнорировать Вас.'
            )

@bot.message_handler(func=lambda message: message.text and message.text.strip().lower() in ("пинг", "понг"))
def ping_pong_meow_ru(message):
    text = message.text.strip().lower()
    reply = "⚡️ понг :) ⚡️" if text == "пинг" else "⚡️ пинг :) ⚡️"
    bot.reply_to(message, reply)

@bot.message_handler(func=lambda message: message.text and message.text.strip().lower() in ("ping", "pong"))
def ping_pong_meow_en(message):
    text = message.text.strip().lower()
    reply = "⚡️ pong :) ⚡️" if text == "ping" else "⚡️ ping :) ⚡️"
    bot.reply_to(message, reply)


@bot.message_handler(commands=["cancel"])
def cancel(message):
    if message.text and message.text.strip().lower() == "/cancel":
        bot.clear_step_handler_by_chat_id(message.chat.id)
        bot.delete_message(message.chat.id, message.message_id)
        bot.send_message(message.chat.id,"Хорошо, конвертация отменена.\n"
        "Чтобы начать снова, введи /convert.")
        return True
    return False



@bot.message_handler(commands=["ver", "version"])
def get_version(message):
    bot.send_message(
        message.chat.id,
        "Бот Dart1k'а. Перевод валют.\n"
        "Версия: 1.7.3\n"
        "☑️ Поддержка валют через API. 🎉\n"
        "☑️ Поддержка (почти) всех валют в мире. 🎉\n" \
        "Криптовалюта - это цифровой актив, а не валюта! 🎉\n"
        "//ИСПРАВЛЕНИЕ ОШИБОК\n"
        "🎉 Исправлена ошибка, когда не работала команда /cancel 🎉\n"
        "🎉 Исправлена ошибка, когда при вводе гигансткого числа выводило ошибку 🎉\n"
        "🎉 Исправлена ошибка, что TG-бот мог сам закрыть свою сессию внезависимости от хоста 🎉\n"
        "🎉 Исправлена ошибка, когда команда 'пинг' не срабатывала должным образом 🎉\n"
        "🎉 Исправлена ошибка, что команды возврат не срабатывала 🎉\n"
        "//Будущие обновления//\n"
        "⚡️Требуется добавить криптовалюты к обычной валюте ⚡️\n"
        "⚡️Требуется привязать код валюты (буквы) к коду валюты (цифры) ⚡️\n"
    )


@bot.message_handler(commands=["convert"])
def from_valute(message):
    bot.send_message(
        message.chat.id,"Введи код исходной валюты, например USD (🇺🇸). 🪙\n"
        "P.S. Можно писать маленькими буквами, не имеет значения!")
    bot.register_next_step_handler(message, to_valute)
    return


def to_valute(message):
    if cancel(message):
        return
    
    valute_1 = message.text.strip().upper()
    if spec_symbols(valute_1):
        bot.send_message(
        message.chat.id,"❌ Ошибка! В сообщении присутствуют специальные символы! \n"
        "Давай с самого начала!")
        from_valute(message)
        return
    

    elif len(valute_1) != 3:
        bot.send_message(
            message.chat.id,"❌ Ошибка! Код валюты должен состоять ровно из 3 символов! Давай с самого начала!")
        from_valute(message)
        return

    try:
        response = requests.get(
            f"https://open.er-api.com/v6/latest/{valute_1}",
            timeout=3
        )
        data = response.json()
    except requests.RequestException:
        bot.send_message(message.chat.id, "Не удалось связаться с сервером.")
        from_valute(message)
        return

    if data.get("result") != "success":
        bot.send_message(message.chat.id, "Неизвестная валюта. Начнём сначала.")
        from_valute(message)
        return
    

    bot.send_message(message.chat.id,"Введи код валюты для перевода, например BYN (🇧🇾). 🪙\n""P.S. Можно писать маленькими буквами, не имеет значения!")
    bot.register_next_step_handler(message, amount, valute_1, data)


def amount(message, valute_1, data):
    if cancel(message):
        return
    
    valute_2 = message.text.strip().upper()

    if spec_symbols(valute_2):
        bot.send_message(message.chat.id,"❌ Ошибка! В коде валюты есть спецсимволы. Давай с самого начала!")
        from_valute(message)
        return
        

    elif len(valute_2) != 3:
        bot.send_message(message.chat.id,
        "❌ Ошибка! Код валюты должен состоять ровно из 3 символов.")
        from_valute(message)
        return

    elif valute_1 == valute_2:
        bot.send_message(message.chat.id,"❌ Ошибка! Валюты совпадают, напишите отличную от изначальной валюты. \n" \
        "Предлагаю тебе заново ввести валюты, но уже без 'повторок'.")
        from_valute(message)
        return

    elif valute_2 not in data.get("rates", {}):
        bot.send_message(message.chat.id, "Неизвестная валюта. Начнём сначала.")
        from_valute(message)
        return

    bot.send_message(message.chat.id, "И наконец, введи сумму перевода. 💵")
    bot.register_next_step_handler(message, finish_convert, valute_1, valute_2)


def finish_convert(message, valute_1, valute_2):
    if cancel(message):
            return
    
    def is_num(string: str) -> bool:
        try:
            float(string.replace(",", "."))
            return True
        except ValueError:
            return False

    if not is_num(message.text.strip()):
        bot.send_message(message.chat.id,"❌ Ошибка! Введи сумму ещё раз.")
        bot.register_next_step_handler(message, finish_convert, valute_1, valute_2)
        return
    
    total_amount = float(message.text.strip().replace(",", "."))

    if total_amount <= 0:
        bot.send_message(message.chat.id,
            "❌ Ошибка! Сумма не может быть отрицательной. Введи её ещё раз.")
        bot.register_next_step_handler(message, finish_convert, valute_1, valute_2)
        return

    elif total_amount > 1_000_000:
        bot.send_message(message.chat.id, "❌ Ошибка! Сумма слишком большая, т.к. я специально ограничил для <b><u>вашей безопасности</u></b>" \
        "Введи её ещё раз.",parse_mode="HTML")
        bot.register_next_step_handler(message, finish_convert, valute_1, valute_2)
        return
    

    result = convert(total_amount, valute_1, valute_2)
    bot.send_message(message.chat.id,f"Перевод: {total_amount} {valute_1} = {result} {valute_2}\n"
    "🪙 Спасибо, что пользуетесь услугами Дартика :) 🪙123123123")


print("Бот запущен! Готов к работе (cmd)")
bot.infinity_polling()
