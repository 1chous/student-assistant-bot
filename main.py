import telebot, string, random
import json
import os
import sys
import datetime
import pytz
import random
import requests
from telebot import types
from datetime import date


# для сервера
# msk = pytz.timezone("Europe/Moscow")
# cur_msk = datetime.datetime.now(msk)
# original_stdout = sys.stdout
# original_stderr = sys.stderr
# sys.stdout = open(f'./logs/log${str(cur_msk)}.txt', 'a+')
# sys.stderr = sys.stdout


def load_env(path='.env'):
    if not os.path.exists(path):
        return

    with open(path, 'r', encoding='utf-8') as env_file:
        for raw_line in env_file:
            line = raw_line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue

            key, value = line.split('=', 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")

            if key and key not in os.environ:
                os.environ[key] = value
load_env()

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is not configured in .env")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "").strip()
ADMIN_CHAT_ID = int(ADMIN_CHAT_ID) if ADMIN_CHAT_ID else None
bot = telebot.TeleBot(BOT_TOKEN)
print("Bot is online.")


homework = json.loads(open('./jsons/homeworks.json', 'r', encoding='utf-8').read())
user_state = json.loads(open('./jsons/users_states.json', 'r', encoding='utf-8').read())
helper = json.loads(open('./jsons/edithw.json', 'r', encoding='utf-8').read())
absent = json.loads(open('./jsons/absents.json', 'r', encoding='utf-8').read())
schedule = json.loads(open('./jsons/schedule.json', 'r', encoding='utf-8').read())
admin_list = json.loads(open('./jsons/admins.json', 'r', encoding='utf-8').read())
banned = json.loads(open('./jsons/banned.json', 'r', encoding='utf-8').read())
holidays = {
    "26.10.2024 04.11.2024": "Осенние каникулы!",
    "30.12.2024 08.01.2025": "Зимние каникулы!",
    "31.05.2025 31.08.2025": "Каникулы",
}



#генерация рандомного имени для фото
def randomword(length):
   letters = string.ascii_lowercase
   ans = ''.join(random.choice(letters) for i in range(length))
   return ans
#получение даты по номеру дня
def get_day_by_number(number): # 0 - вс
    current_time = datetime.datetime.today()
    weekday = current_time.weekday()
    day = ""; month = ""; year = ""
    if(weekday == 6):
        ans_time = datetime.datetime.today() + datetime.timedelta(days=number)
        year = str(ans_time.year)
        month = str(ans_time.month)
        day = str(ans_time.day)
    else:
        x = weekday - number + 1
        if(x >= 0):
            ans_time = datetime.datetime.today() - datetime.timedelta(days=x)
        else:
            ans_time = datetime.datetime.today() + datetime.timedelta(days=abs(x))
        year = str(ans_time.year)
        month = str(ans_time.month)
        day = str(ans_time.day)
    if(len(month) < 2): month = str("0" + month)
    if(len(day) < 2): day = str("0" + day)
    return str(day + "." + month + "." + year)
#получение окончания для вывода оценок
def get_ending(number):
    if(5 <= number % 10 or number % 10 == 0):
        return "ок"
    elif(11 <= number % 100 and number % 100 <= 14):
        return "ок"
    elif(2 <= number % 10 and number % 10 <= 4):
        return "ки"
    else:
        return "ка"
#получение окончания для даты
def get_day_ending(number):
    if(5 <= number % 10 or number % 10 == 0):
        return " дней"
    elif(11 <= number % 100 and number % 100 <= 14):
        return " дней"
    elif(2 <= number % 10 and number % 10 <= 4):
        return " дня"
    else:
        return " день"
#проверка даты на корректность
def is_good_date(date):
    try:
        if(len(date) != 10): return False
        if(date[2] != '.' or date[5] != '.' or len(date.split('.')) != 3): return False
        day = ""
        month = ""
        year = ""
        day = int(date.split('.')[0])
        month = int(date.split('.')[1])
        year = int(date.split('.')[2])
        date_obj = datetime.datetime(year, month, day)
        if(month == 2):
            if(year % 400 == 0 or (year % 100 != 0 and year % 4 == 0)):
                if(1 <= day and day <= 29 and date_obj.weekday() != 6): return True
                else: return False
            else:
                if(1 <= day and day <= 28 and date_obj.weekday() != 6): return True
                else: return False
        elif (month in [4, 6, 9, 11]):
            if(1 <= day and day <= 30 and date_obj.weekday() != 6): return True
            else: return False
        elif (month in [1, 3, 5, 7, 8, 10, 12]):
            if(1 <= day and day <= 31 and date_obj.weekday() != 6): return True
            else: return False
    except:
        return False
#получение номера по дате
def get_number_by_date(cur_date): # 0 - пн
    date = str(cur_date)
    year = int(date[6:10])
    month = int(date[3:5])
    day = int(date[0:2])
    date_obj = datetime.datetime(year, month, day)
    return date_obj.weekday()


@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn_start_0 = types.KeyboardButton("Когда каникулы?")
    btn_start_01 = types.KeyboardButton("Меню на сегодня🍴")
    btn_start_1 = types.KeyboardButton("Домашнее задание📚")
    btn_start_2 = types.KeyboardButton("Расписание📆")
    btn_start_3 = types.KeyboardButton("Посчитать оценки🧮")
    btn_start_4 = types.KeyboardButton("Сообщить об отсутствии📩")
    btn_start_admin_1 = types.KeyboardButton("✨Редактировать домашнее задание✨")
    btn_start_admin_2 = types.KeyboardButton("✨Редактировать расписание✨")
    btn_start_admin_3 = types.KeyboardButton("✨Сделать оповещение✨")
    btn_start_admin_4 = types.KeyboardButton("✨Посмотреть отсутствующих✨")
    markup.add(btn_start_0)
    markup.add(btn_start_01)
    markup.add(btn_start_1, btn_start_2)
    markup.add(btn_start_3, btn_start_4)
    if(str(message.from_user.id) in admin_list):
            markup.add(btn_start_admin_1, btn_start_admin_2)
            markup.add(btn_start_admin_3, btn_start_admin_4)
    user_state[str(message.chat.id)] = 'main menu'
    open('./jsons/users_states.json', 'w', encoding='utf-8').write(json.dumps(user_state, ensure_ascii=False)) 
    bot.send_message(message.chat.id, text="Привет, {0.first_name}! Я твой ассистент и могу ответить на вопросы, связанные со школой. Что тебе подсказать?".format(message.from_user), reply_markup=markup)
    if ADMIN_CHAT_ID is not None:
        bot.send_message(ADMIN_CHAT_ID, str(message.chat.id) + "/" + message.from_user.first_name + "/" + str(message.from_user.username) + ", " + user_state[str(message.chat.id)] + ": start")


@bot.message_handler(content_types=['text', 'photo'])
def func(message):
    if(str(message.chat.id) in banned):
        return
    #проверка на то, есть ли человек в состояниях
    if str(message.chat.id) not in user_state: 
        user_state[str(message.chat.id)] = 'not found'
    #перевод текста в нижний регистр
    mes_text = "-1"
    if(message.photo == None):
        mes_text = message.text
        mes_text = mes_text.lower()
    
    #вывод дз
    def print_text(day, prof, subject):
        hw = homework[day][prof]["texts"][subject]
        bot.send_message(message.chat.id, text="<b> <u>" + (json.dumps(subject, ensure_ascii=False).format(message.from_user)).strip('"') + "</u></b>" + ": " + (json.dumps(hw, ensure_ascii=False).format(message.from_user)).strip('"'),  parse_mode='HTML')
    def print_photo(day, prof, subject):
        if(subject in homework[day][prof]["im"].keys()):
                cnt = 1
                for photo in homework[day][prof]["im"][subject]:
                    bot.send_message(message.chat.id, text=str(cnt))
                    bot.send_photo(message.chat.id, photo=open("./photos/" + photo, 'rb').read())
                    cnt += 1
    def print_profile(day, prof):
        for subject in homework[day][prof]["texts"]:
            print_text(day, prof, subject)
            print_photo(day, prof, subject)
    def print_homework(day):
        if(not is_good_date(day)):
            bot.send_message(message.chat.id, text="Введена некорректная дата.", parse_mode='HTML')
        else:
            if(not (day in homework.keys())):
                homework[day] = {"both": {"texts": {},"im": {}},"inf": {"texts": {},"im": {}},"mat": {"texts": {},"im": {}}}
            if(len(homework[day]["both"]["texts"]) == 0 and len(homework[day]["inf"]["texts"]) == 0 and len(homework[day]["mat"]["texts"]) == 0):
                bot.send_message(message.chat.id, text="<b> <i>Никому ничего не задали😁</i> </b>", parse_mode='HTML')
                if(day in homework.keys()):
                    del homework[day]
            else:
                if(len(homework[day]["both"]["texts"]) != 0):
                    bot.send_message(message.chat.id, text="<b> <i>Общая домашка:</i> </b>",  parse_mode='HTML')
                    print_profile(day, "both")
                if(len(homework[day]["inf"]["texts"]) == 0):
                    if(len(homework[day]["both"]["texts"]) == 0):
                        bot.send_message(message.chat.id, text="<b> <i>Информатикам ничего не задали😁</i> </b>",  parse_mode='HTML')
                else:
                    bot.send_message(message.chat.id, text="<b> <i>Домашка информатикам:</i> </b>",  parse_mode='HTML')
                    print_profile(day, "inf")
                if(len(homework[day]["mat"]["texts"]) == 0):
                    if(len(homework[day]["both"]["texts"]) == 0):
                        bot.send_message(message.chat.id, text="<b> <i>Математикам ничего не задали😁</i> </b>",  parse_mode='HTML')
                else:
                    bot.send_message(message.chat.id, text="<b> <i>Домашка математикам:</i> </b>",  parse_mode='HTML')
                    print_profile(day, "mat")
    def print_week():
        number = datetime.datetime.today().weekday()
        if(number == 6):
            for i in range(0, 6):
                if(i == 0): bot.send_message(message.chat.id, text="<b> ДЗ НА ПОНЕДЕЛЬНИК: </b>", parse_mode='HTML'), print_homework(get_day_by_number(i + 1))
                if(i == 1): bot.send_message(message.chat.id, text="<b> ДЗ НА ВТОРНИК: </b>", parse_mode='HTML'), print_homework(get_day_by_number(i + 1))
                if(i == 2): bot.send_message(message.chat.id, text="<b> ДЗ НА СРЕДУ: </b>", parse_mode='HTML'), print_homework(get_day_by_number(i + 1))
                if(i == 3): bot.send_message(message.chat.id, text="<b> ДЗ НА ЧЕТВЕРГ: </b>", parse_mode='HTML'), print_homework(get_day_by_number(i + 1))
                if(i == 4): bot.send_message(message.chat.id, text="<b> ДЗ НА ПЯТНИЦУ: </b>", parse_mode='HTML'), print_homework(get_day_by_number(i + 1))
                if(i == 5): bot.send_message(message.chat.id, text="<b> ДЗ НА СУББОТУ: </b>", parse_mode='HTML'), print_homework(get_day_by_number(i + 1))
        for i in range(number, 6):
            if(i == 0): bot.send_message(message.chat.id, text="<b> ДЗ НА ПОНЕДЕЛЬНИК: </b>", parse_mode='HTML'), print_homework(get_day_by_number(i + 1))
            if(i == 1): bot.send_message(message.chat.id, text="<b> ДЗ НА ВТОРНИК: </b>", parse_mode='HTML'), print_homework(get_day_by_number(i + 1))
            if(i == 2): bot.send_message(message.chat.id, text="<b> ДЗ НА СРЕДУ: </b>", parse_mode='HTML'), print_homework(get_day_by_number(i + 1))
            if(i == 3): bot.send_message(message.chat.id, text="<b> ДЗ НА ЧЕТВЕРГ: </b>", parse_mode='HTML'), print_homework(get_day_by_number(i + 1))
            if(i == 4): bot.send_message(message.chat.id, text="<b> ДЗ НА ПЯТНИЦУ: </b>", parse_mode='HTML'), print_homework(get_day_by_number(i + 1))
            if(i == 5): bot.send_message(message.chat.id, text="<b> ДЗ НА СУББОТУ: </b>", parse_mode='HTML'), print_homework(get_day_by_number(i + 1))

    #вывод расписания
    def print_schedule(number):
        date = str(schedule[str(number)]["day"])
        if(len(date) != 0):
            if(get_day_by_number(number + 1) != date): # если дата не та
                bot.send_message(message.chat.id, "<b> <i>Обычное расписание:</i> </b>",  parse_mode='HTML')
                bot.send_message(message.chat.id, schedule[str(number)]["often"])
                return
        if(len(schedule[str(number)]["im"]) != 0):
            bot.send_message(message.chat.id, "<b> <i>Обычное расписание:</i> </b>",  parse_mode='HTML')
            bot.send_message(message.chat.id, schedule[str(number)]["often"])
            bot.send_message(message.chat.id, "<b> <i>Изменения:</i> </b>",  parse_mode='HTML')
            bot.send_photo(message.chat.id, photo=open("./photos/" + schedule[str(number)]["im"], 'rb').read())
        elif(len(schedule[str(number)]["today"]) != 0):
            bot.send_message(message.chat.id, "<b> <i>Обычное расписание:</i> </b>",  parse_mode='HTML')
            bot.send_message(message.chat.id, schedule[str(number)]["often"])
            bot.send_message(message.chat.id, "<b> <i>Измененное расписание:</i> </b>",  parse_mode='HTML')
            bot.send_message(message.chat.id, schedule[str(number)]["today"])
        else:
            bot.send_message(message.chat.id, "<b> <i>Обычное расписание:</i> </b>",  parse_mode='HTML')
            bot.send_message(message.chat.id, schedule[str(number)]["often"])
    def print_week_schedule():
        number = datetime.datetime.today().weekday()
        if(number == 6):
            for i in range(0, 6):
                if(i == 0): bot.send_message(message.chat.id, text="<b> РАСПИСАНИЕ НА ПОНЕДЕЛЬНИК: </b>", parse_mode='HTML'), print_schedule(i)
                if(i == 1): bot.send_message(message.chat.id, text="<b> РАСПИСАНИЕ НА ВТОРНИК: </b>", parse_mode='HTML'), print_schedule(i)
                if(i == 2): bot.send_message(message.chat.id, text="<b> РАСПИСАНИЕ НА СРЕДУ: </b>", parse_mode='HTML'), print_schedule(i)
                if(i == 3): bot.send_message(message.chat.id, text="<b> РАСПИСАНИЕ НА ЧЕТВЕРГ: </b>", parse_mode='HTML'), print_schedule(i)
                if(i == 4): bot.send_message(message.chat.id, text="<b> РАСПИСАНИЕ НА ПЯТНИЦУ: </b>", parse_mode='HTML'), print_schedule(i)
                if(i == 5): bot.send_message(message.chat.id, text="<b> РАСПИСАНИЕ НА СУББОТУ: </b>", parse_mode='HTML'), print_schedule(i)
        for i in range(number, 6):
            if(i == 0): bot.send_message(message.chat.id, text="<b> РАСПИСАНИЕ НА ПОНЕДЕЛЬНИК: </b>", parse_mode='HTML'), print_schedule(i)
            if(i == 1): bot.send_message(message.chat.id, text="<b> РАСПИСАНИЕ НА ВТОРНИК: </b>", parse_mode='HTML'), print_schedule(i)
            if(i == 2): bot.send_message(message.chat.id, text="<b> РАСПИСАНИЕ НА СРЕДУ: </b>", parse_mode='HTML'), print_schedule(i)
            if(i == 3): bot.send_message(message.chat.id, text="<b> РАСПИСАНИЕ НА ЧЕТВЕРГ: </b>", parse_mode='HTML'), print_schedule(i)
            if(i == 4): bot.send_message(message.chat.id, text="<b> РАСПИСАНИЕ НА ПЯТНИЦУ: </b>", parse_mode='HTML'), print_schedule(i)
            if(i == 5): bot.send_message(message.chat.id, text="<b> РАСПИСАНИЕ НА СУББОТУ: </b>", parse_mode='HTML'), print_schedule(i)


    # кнопка вернуться назад
    if(mes_text == "вернуться назад" or mes_text == "нет❌" or user_state[str(message.chat.id)] in "not found"):
        if(user_state[str(message.chat.id)] in ["not found", "homework", "redakt hw", "inform_about_absent", "grades", "make_a_notif", "schedule", "redakt sch"]):
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            btn_start_0 = types.KeyboardButton("Когда каникулы?")
            btn_start_01 = types.KeyboardButton("Меню на сегодня🍴")
            btn_start_1 = types.KeyboardButton("Домашнее задание📚")
            btn_start_2 = types.KeyboardButton("Расписание📆")
            btn_start_3 = types.KeyboardButton("Посчитать оценки🧮")
            btn_start_4 = types.KeyboardButton("Сообщить об отсутствии📩")
            btn_start_admin_1 = types.KeyboardButton("✨Редактировать домашнее задание✨")
            btn_start_admin_2 = types.KeyboardButton("✨Редактировать расписание✨")
            btn_start_admin_3 = types.KeyboardButton("✨Сделать оповещение✨")
            btn_start_admin_4 = types.KeyboardButton("✨Посмотреть отсутствующих✨")
            markup.add(btn_start_0)
            markup.add(btn_start_01)
            markup.add(btn_start_1, btn_start_2)
            markup.add(btn_start_3, btn_start_4)
            if(str(message.from_user.id) in admin_list):
                    markup.add(btn_start_admin_1, btn_start_admin_2)
                    markup.add(btn_start_admin_3, btn_start_admin_4)
            user_state[str(message.chat.id)] = 'main menu'
            bot.send_message(message.chat.id, text="Ты вернулся в главное меню. С чем тебе помочь?".format(message.from_user), reply_markup=markup)
        elif(user_state[str(message.chat.id)] in ["add_hw", "del_hw", "del_all_day", "del_all_hw"]):
            user_state[str(message.chat.id)] = 'redakt hw'
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            btn_hw_1 = types.KeyboardButton("Добавить дз")
            btn_hw_3 = types.KeyboardButton("Удалить дз")
            btn_hw_4 = types.KeyboardButton("Удалить все дз")
            btn_hw_5 = types.KeyboardButton("Удалить дз на день")
            markup.add(btn_hw_1, btn_hw_3)
            markup.add(btn_hw_4, btn_hw_5)
            btn_back = types.KeyboardButton("Вернуться назад")
            markup.add(btn_back)
            bot.send_message(message.chat.id, text="Выбери действие, которое ты хочешь сделать.", reply_markup=markup)
        elif(user_state[str(message.chat.id)] in ["read_add_hw"]):
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            btn_back = types.KeyboardButton("Вернуться назад")
            markup.add(btn_back)
            user_state[str(message.chat.id)] = 'add_hw'
            helper["type"] = ""
            helper["cnt"] = 0
            bot.send_message(message.chat.id, text="Напиши дату в формате ДД.ММ.ГГГГ, на который ты хочешь добавить дз.", reply_markup=markup)     
        elif(user_state[str(message.chat.id)] in ["read_del_hw"]):
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            btn_back = types.KeyboardButton("Вернуться назад")
            markup.add(btn_back)
            user_state[str(message.chat.id)] = 'del_hw'
            bot.send_message(message.chat.id, text="Напиши дату в формате ДД.ММ.ГГГГ, в который ты хочешь удалить дз.", reply_markup=markup) 
        elif(user_state[str(message.chat.id)] in ["watch_hw"]):
            user_state[str(message.chat.id)] ='homework'
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            btn_schedule_1 = types.KeyboardButton("ДЗ на понедельник")
            btn_schedule_2 = types.KeyboardButton("ДЗ на вторник")
            btn_schedule_3 = types.KeyboardButton("ДЗ на среду")
            btn_schedule_4 = types.KeyboardButton("ДЗ на четверг")
            btn_schedule_5 = types.KeyboardButton("ДЗ на пятницу")
            btn_schedule_6 = types.KeyboardButton("ДЗ на субботу")
            btn_schedule_7 = types.KeyboardButton("ДЗ на другой день")
            btn_schedule_8 = types.KeyboardButton("ДЗ до конца недели")
            back = types.KeyboardButton("Вернуться назад")
            markup.add(btn_schedule_1, btn_schedule_2)
            markup.add(btn_schedule_3, btn_schedule_4)
            markup.add(btn_schedule_5, btn_schedule_6)
            markup.add(btn_schedule_7, btn_schedule_8)
            markup.add(back)
            bot.send_message(message.chat.id, text="На какой день тебя интересует домашнее задание?", reply_markup=markup)
        elif(user_state[str(message.chat.id)] in ["del_all_day_is_correct"]):
            user_state[str(message.chat.id)] = "del_all_day"
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            btn_back = types.KeyboardButton("Вернуться назад")
            markup.add(btn_back)
            bot.send_message(message.chat.id, text="Отправь день в формате ДД.ММ.ГГГГ, дз в который ты хочешь удалить.", reply_markup=markup)
        elif(user_state[str(message.chat.id)] in ["text_sch"]):
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            btn_back = types.KeyboardButton("Вернуться назад")
            markup.add(btn_back)
            bot.send_message(message.chat.id, text="Напиши дату в формате ДД.ММ.ГГГГ, на которую ты хочешь добавить/удалить расписание.", reply_markup=markup)
            user_state[str(message.chat.id)] = "add_text_sch"
        elif(user_state[str(message.chat.id)] in ["photo_sch"]):    
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            btn_back = types.KeyboardButton("Вернуться назад")
            markup.add(btn_back)
            bot.send_message(message.chat.id, text="Напиши дату в формате ДД.ММ.ГГГГ, на которую ты хочешь добавить расписание с фото (чтобы удалить фото, вернись в удаление текста).", reply_markup=markup)
            user_state[str(message.chat.id)] = "add_photo_sch"
        elif(user_state[str(message.chat.id)] in ["add_text_sch", "add_photo_sch"]):
            user_state[str(message.chat.id)] = 'redakt sch'
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            btn_sch_1 = types.KeyboardButton("Изменить текст/удалить")
            btn_sch_2 = types.KeyboardButton("Изменить фото")
            markup.add(btn_sch_1, btn_sch_2)
            btn_back = types.KeyboardButton("Вернуться назад")
            markup.add(btn_back)
            bot.send_message(message.chat.id, text="Выбери действие, которое ты хочешь сделать.", reply_markup=markup)
    
    # кнопка меню
    elif(user_state[str(message.chat.id)] == 'main menu' and mes_text == "меню на сегодня🍴"):
        current_time = datetime.datetime.today()
        weekday = current_time.weekday()
        if(weekday == 6):
            bot.send_message(message.chat.id, "Сегодня воскресенье, меню нет.")
            return
        day = ""; month = ""; year = ""
        ans_time = datetime.datetime.today()
        year = str(ans_time.year)
        month = str(ans_time.month)
        day = str(ans_time.day)
        if(len(month) < 2): month = "0" + month
        if(len(day) < 2): day = "0" + day
        link = "https://rlc-rm.gosuslugi.ru/food/" + year + "-" + month + "-" + day + "-sm.xlsx"
        for x in holidays.keys():
            date1 = x.split()[0]
            year = int(date1[6:10])
            month = int(date1[3:5])
            day = int(date1[0:2])
            date_obj1 = datetime.datetime(year, month, day, 0, 0, 0)
            date2 = x.split()[1]
            year = int(date2[6:10])
            month = int(date2[3:5])
            day = int(date2[0:2])
            date_obj2 = datetime.datetime(year, month, day, 23, 59, 59)
            if(date_obj1 <= ans_time and ans_time <= date_obj2):
                link = "На сегодня меню нет."
                print(1)
        bot.send_message(message.chat.id, link)
        # response = fuckyouRequests()
        # try:
	    #     response = requests.get(url=link, timeout=1)
        # except (requests.exceptions.ConnectTimeout) as e:
        #     response = fuckyouRequests()
        # if str(response.status_code) != "200":
        #     bot.send_message(message.chat.id, "На сегодня меню нет.")
        #     return
        # else:
        #     bot.send_message(message.chat.id, link)
            # file_path = "./menu/" + year + "-" + month + "-" + day + "-sm.xlsx"
            # if(not bool(os.path.exists(file_path))):
            #     resp = requests.get(link)
            #     with open(file_path, 'wb') as output:
            #         output.write(resp.content)
            # with open(file_path,"rb") as misc:
            #     f = misc.read()
            # bot.send_document(message.chat.id, f, visible_file_name=file_path) 

    # кнопка каникул
    elif(user_state[str(message.chat.id)] == 'main menu' and mes_text == "когда каникулы?"):
        cur_date = datetime.datetime.today()
        near_date = cur_date
        copy_date = cur_date
        for x in holidays.keys():
            date1 = x.split()[0]
            year = int(date1[6:10])
            month = int(date1[3:5])
            day = int(date1[0:2])
            date_obj1 = datetime.datetime(year, month, day, 0, 0, 0)
            date2 = x.split()[1]
            year = int(date2[6:10])
            month = int(date2[3:5])
            day = int(date2[0:2])
            date_obj2 = datetime.datetime(year, month, day, 23, 59, 59)
            if(date_obj1 <= cur_date and cur_date <= date_obj2):
                near_date = date_obj2 - cur_date
                dif_day = near_date.days + 1
                ans = holidays[x] + "\nДо конца каникул "
                if(dif_day % 10 == 1 and dif_day % 100 != 11):
                    ans += "остался "
                else:
                    ans += "осталось "
                ans += str(dif_day) + get_day_ending(dif_day)
                bot.send_message(message.chat.id, text=ans)
                return
            elif(near_date == copy_date and cur_date < date_obj1):
                near_date = date_obj1 - cur_date
        if(near_date != cur_date):
            dif_day = near_date.days + 1
            if(dif_day % 10 == 1 and dif_day % 100 != 11):
                bot.send_message(message.chat.id, text="До каникул остался " + str(dif_day) + get_day_ending(dif_day))
            else:
                bot.send_message(message.chat.id, text="До каникул осталось " + str(dif_day) + get_day_ending(dif_day))

    # вывод дз
    elif(user_state[str(message.chat.id)] == 'homework' and mes_text == "дз на понедельник"): print_homework(get_day_by_number(1));
    elif(user_state[str(message.chat.id)] == 'homework' and mes_text == "дз на вторник"): print_homework(get_day_by_number(2));
    elif(user_state[str(message.chat.id)] == 'homework' and mes_text == "дз на среду"): print_homework(get_day_by_number(3));
    elif(user_state[str(message.chat.id)] == 'homework' and mes_text == "дз на четверг"): print_homework(get_day_by_number(4));
    elif(user_state[str(message.chat.id)] == 'homework' and mes_text == "дз на пятницу"): print_homework(get_day_by_number(5));
    elif(user_state[str(message.chat.id)] == 'homework' and mes_text == "дз на субботу"): print_homework(get_day_by_number(6));
    elif(user_state[str(message.chat.id)] == 'homework' and mes_text == "дз до конца недели"): print_week();
    elif(user_state[str(message.chat.id)] == 'watch_hw'):
        print_homework(mes_text)
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
    elif(user_state[str(message.chat.id)] == 'homework' and mes_text == "дз на другой день"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        bot.send_message(message.chat.id, text="Напиши дату в формате ДД.ММ.ГГГГ, на которую ты хочешь посмотреть дз", reply_markup=markup)
        user_state[str(message.chat.id)] = "watch_hw"

    # кнопки для вывода дз
    elif(user_state[str(message.chat.id)] == 'homework' or (user_state[str(message.chat.id)] == 'main menu' and mes_text == "домашнее задание📚")):
        user_state[str(message.chat.id)] ='homework'
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_schedule_1 = types.KeyboardButton("ДЗ на понедельник")
        btn_schedule_2 = types.KeyboardButton("ДЗ на вторник")
        btn_schedule_3 = types.KeyboardButton("ДЗ на среду")
        btn_schedule_4 = types.KeyboardButton("ДЗ на четверг")
        btn_schedule_5 = types.KeyboardButton("ДЗ на пятницу")
        btn_schedule_6 = types.KeyboardButton("ДЗ на субботу")
        btn_schedule_7 = types.KeyboardButton("ДЗ на другой день")
        btn_schedule_8 = types.KeyboardButton("ДЗ до конца недели")
        back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_schedule_1, btn_schedule_2)
        markup.add(btn_schedule_3, btn_schedule_4)
        markup.add(btn_schedule_5, btn_schedule_6)
        markup.add(btn_schedule_7, btn_schedule_8)
        markup.add(back)
        bot.send_message(message.chat.id, text="На какой день тебя интересует домашнее задание?", reply_markup=markup)
    

    # вывод расписания
    elif(user_state[str(message.chat.id)] == 'schedule' and mes_text == "на понедельник"): print_schedule(0);
    elif(user_state[str(message.chat.id)] == 'schedule' and mes_text == "на вторник"): print_schedule(1);
    elif(user_state[str(message.chat.id)] == 'schedule' and mes_text == "на среду"): print_schedule(2);
    elif(user_state[str(message.chat.id)] == 'schedule' and mes_text == "на четверг"): print_schedule(3);
    elif(user_state[str(message.chat.id)] == 'schedule' and mes_text == "на пятницу"): print_schedule(4);
    elif(user_state[str(message.chat.id)] == 'schedule' and mes_text == "на субботу"): print_schedule(5);
    elif(user_state[str(message.chat.id)] == 'schedule' and mes_text == "расписание до конца недели"): print_week_schedule();

    # кнопки для вывода расписания
    elif(user_state[str(message.chat.id)] == 'schedule' or (user_state[str(message.chat.id)] == 'main menu' and mes_text == "расписание📆")):
        user_state[str(message.chat.id)] = 'schedule'
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_schedule_1 = types.KeyboardButton("На понедельник")
        btn_schedule_2 = types.KeyboardButton("На вторник")
        btn_schedule_3 = types.KeyboardButton("На среду")
        btn_schedule_4 = types.KeyboardButton("На четверг")
        btn_schedule_5 = types.KeyboardButton("На пятницу")
        btn_schedule_6 = types.KeyboardButton("На субботу")
        btn_schedule_7 = types.KeyboardButton("Расписание до конца недели")
        back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_schedule_1, btn_schedule_2)
        markup.add(btn_schedule_3, btn_schedule_4)
        markup.add(btn_schedule_5, btn_schedule_6)
        markup.add(btn_schedule_7)
        markup.add(back)
        bot.send_message(message.chat.id, text="На какой день тебя интересует расписание?", reply_markup=markup)


    # добавить дз
    elif (user_state[str(message.chat.id)] == 'redakt hw' and mes_text == "добавить дз"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        bot.send_message(message.chat.id, text="Напиши дату в формате ДД.ММ.ГГГГ, на которую ты хочешь добавить дз.", reply_markup=markup)
        user_state[str(message.chat.id)] = "add_hw"
    # считывание фото для дз
    elif (helper["type"] == "add" and user_state[str(message.chat.id)] == "read_add_hw"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        fileID = message.photo[-1].file_id   
        file_info = bot.get_file(fileID)
        downloaded_file = bot.download_file(file_info.file_path)
        name_of_new_file = randomword(20) + ".jpg"
        src = './photos/' + name_of_new_file
        with open(src, 'wb') as new_file:
            new_file.write(downloaded_file)
        if(not (helper["sub"] in homework[helper["day"]][helper["profile"]]["im"].keys())):
            homework[helper["day"]][helper["profile"]]["im"][helper["sub"]] = []
        homework[helper["day"]][helper["profile"]]["im"][helper["sub"]].append(name_of_new_file)
        helper["cnt"] = (helper["cnt"] - 1)
        if(helper["cnt"] == 0):
            bot.send_message(message.chat.id, text="Домашнее задание успешно добавлено!", reply_markup=markup)
            helper["type"] = ""
    # вывод дз для добавления
    elif(user_state[str(message.chat.id)] == "add_hw"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        if(not is_good_date(mes_text)):
            bot.send_message(message.chat.id, text="Ты ввел дату не в том формате. Пожалуйста, повтори попытку.")
        else:
            print_homework(mes_text)
            helper["day"] = mes_text
            user_state[str(message.chat.id)] = "read_add_hw"
            bot.send_message(message.chat.id, text="Напиши запрос в формате: *предмет* *кому* с *фото* фото и само дз.\n*предмет* - предмет, записанный одним словом в именительном падеже.\n*кому* - подгруппе или всем.\n*фото* - с х фото, где х - кол-во фото дз на этот предмет (Если фото есть, то отправь его(их) следуюущим(-и) сообщением. Если есть только фото, то напиши текстом, что всё задание на фото.)\nНапример: алгебра информатикам c 0 фото решить номера 372-374.", reply_markup=markup)
        #алгебра информатикам c 0 фото: решить номера 372-374
    # считывание дз для добавления
    elif(user_state[str(message.chat.id)] == "read_add_hw"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        sub = mes_text.split()[0]
        profile = "both"
        if(mes_text.split()[1][0:2] == "ин"): profile = "inf"
        if(mes_text.split()[1][0:2] == "ма"): profile = "mat"
        cnt = int(mes_text.split()[3])
        type = "add"
        hw = ""
        for x in message.text.split()[5::]:
            hw = hw + x + " "
        if(not (helper["day"] in homework.keys())):
            homework[helper["day"]] = { "both": { "texts": {}, "im": {}},"inf": {    "texts": {},    "im": {}},"mat": {    "texts": {},    "im": {}}}
        else:
            if(len(homework[helper["day"]][profile]["texts"]) != 0 and sub in homework[helper["day"]][profile]["texts"].keys()):
                del homework[helper["day"]][profile]["texts"][sub]
            if(len(homework[helper["day"]][profile]["im"]) != 0 and sub in homework[helper["day"]][profile]["im"].keys()):
                for x in homework[helper["day"]][profile]["im"][sub]:
                    os.remove("./photos/" + x)
                del homework[helper["day"]][profile]["im"][sub]
        homework[helper["day"]][profile]["texts"][sub] = hw
        if(cnt == 0):
            bot.send_message(message.chat.id, text="Домашнее задание успешно добавлено!", reply_markup=markup)
            helper["type"] = ""
        else:
            helper["type"] = type
            helper["profile"] = profile
            helper["sub"] = sub
            helper["cnt"] = cnt

    # удалить дз
    elif (user_state[str(message.chat.id)] == 'redakt hw' and mes_text == "удалить дз"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        bot.send_message(message.chat.id, text="Напиши дату в формате ДД.ММ.ГГГГ, в которую ты хочешь удалить дз.", reply_markup=markup) 
        user_state[str(message.chat.id)] = "del_hw"
    # вывод дз для удаления
    elif(user_state[str(message.chat.id)] == "del_hw"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        day = mes_text
        if(not is_good_date(mes_text)):
            bot.send_message(message.chat.id, text="Ты ввел дату не в том формате. Пожалуйста, повтори попытку.")
        else:
            print_homework(day)
            helper["day"] = day
            bot.send_message(message.chat.id, text='Напиши запрос в формате: *предмет* *кому* *что удалить*\n*предмет* - предмет так, как он записан выше.\n*кому* - подгруппе или всем.\n*что удалить* - текст/фото и перечесление номеров фото через пробел, которые надо удалить(или просто "фото" для удаления всех фото/все\nНапример: алгебра информатикам все.', reply_markup=markup)
            user_state[str(message.chat.id)] = "read_del_hw"
    # считывание дз для удаления
    elif(user_state[str(message.chat.id)] == "read_del_hw"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        sub = mes_text.split()[0]
        profile = "both"
        if(mes_text.split()[1][0:2] == "ин"): profile = "inf"
        if(mes_text.split()[1][0:2] == "ма"): profile = "mat"
        day = helper["day"]
        if(mes_text.split()[2] == "все"):
            if(not sub in homework[day][profile]["texts"].keys()):
                bot.send_message(message.chat.id, text="Такого предмета нет. Пожалуйста, повтори запрос.", reply_markup=markup)
            else:
                helper["type"] = ""
                if(len(homework[day][profile]["texts"]) != 0):
                    del homework[day][profile]["texts"][sub]
                if(len(homework[day][profile]["im"]) != 0):
                    for x in homework[day][profile]["im"][sub]:
                        os.remove("./photos/" + x)
                bot.send_message(message.chat.id, text="Домашнее задание успешно удалено!", reply_markup=markup)
        elif (mes_text.split()[2] == "текст"):
            if(not sub in homework[day][profile]["texts"].keys()):
                bot.send_message(message.chat.id, text="Такого предмета нет. Пожалуйста, повтори запрос.", reply_markup=markup)
            else:
                del homework[day][profile]["texts"][sub]
                bot.send_message(message.chat.id, text="Домашнее задание успешно удалено! Не забудь добавить текстовое домашнее задание!", reply_markup=markup)
        else:
            if(not sub in homework[day][profile]["im"].keys()):
                bot.send_message(message.chat.id, text="Такого предмета нет. Пожалуйста, повтори запрос.", reply_markup=markup)
            else:
                if(mes_text.split()[-1] == "фото"):
                    for x in homework[day][profile]["im"][sub]:
                        os.remove("./photos/" + x)
                    del homework[day][profile]["im"][sub]
                else:
                    new_photos = []
                    for i in range(0, len(homework[day][profile]["im"][sub])):
                        if(not(str(i + 1) in mes_text)):
                            new_photos.append(homework[day][profile]["im"][sub][i])
                    for x in homework[day][profile]["im"][sub]:
                        if(not x in new_photos):
                            os.remove("./photos/" + x)
                    homework[day][profile]["im"][sub] = new_photos
                bot.send_message(message.chat.id, text="Домашнее задание успешно удалено!", reply_markup=markup)
        ch = 1 - 1
        for profile in homework[day]:
            if(len(homework[day][profile]["texts"]) != 0):
                ch += 1
        if(ch == 0):
            del homework[day]

    # очистка всего дз
    elif(user_state[str(message.chat.id)] == 'redakt hw' and mes_text == "удалить все дз"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_yes = types.KeyboardButton("Да✅")
        btn_no = types.KeyboardButton("Нет❌")
        markup.add(btn_yes, btn_no)
        bot.send_message(message.chat.id, text="Ты уверен?", reply_markup=markup)
        user_state[str(message.chat.id)] = "del_all_hw"
    elif(mes_text == "да✅" and user_state[str(message.chat.id)] == "del_all_hw"):
        texts = []
        days = []
        for day in homework:
            days.append(day)
            for profile in homework[day]:
                if(len(homework[day][profile]["texts"]) != 0):
                    for subject in homework[day][profile]["texts"]:
                        texts.append(day + " " + profile + " " + subject + " texts")
                if(len(homework[day][profile]["im"]) != 0):
                    for subject in homework[day][profile]["im"]:
                       texts.append(day + " " + profile + " " + subject + " im")
        for x in texts:
            day = x.split()[0]
            profile = x.split()[1]
            subject = x.split()[2]
            wh = x.split()[3]
            if(wh == "texts"):
                del homework[day][profile]["texts"][subject]
            else:
                if(len(homework[day][profile]["im"]) != 0):
                    if(subject in homework[day][profile]["im"].keys()):
                        for y in homework[day][profile]["im"][subject]:
                            os.remove("./photos/" + y)
                    del homework[day][profile]["im"][subject]
        for cur_day in days:
            del homework[cur_day]
        bot.send_message(message.chat.id, text="Домашнее задание успешно удалено.")
    
    # очистка одного дня
    elif(user_state[str(message.chat.id)] == 'redakt hw' and mes_text == "удалить дз на день"):
        user_state[str(message.chat.id)] = "del_all_day"
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        bot.send_message(message.chat.id, text="Отправь день в формате ДД.ММ.ГГГГ, дз в который ты хочешь удалить.", reply_markup=markup)
    elif(user_state[str(message.chat.id)] == "del_all_day"):
        if(not is_good_date(mes_text)):
            bot.send_message(message.chat.id, text="Ты ввел дату не в том формате. Пожалуйста, повтори попытку.")
        else:
            print_homework(mes_text)
            if((not (mes_text in homework.keys())) or (len(homework[mes_text]["both"]["texts"]) == 0 and len(homework[mes_text]["inf"]["texts"]) == 0 and len(homework[mes_text]["mat"]["texts"]) == 0)):
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                btn_back = types.KeyboardButton("Вернуться назад")
                markup.add(btn_back)
                return
            user_state[str(message.chat.id)] = "del_all_day_is_correct"
            helper["day"] = mes_text
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            btn_yes = types.KeyboardButton("Да✅")
            btn_no = types.KeyboardButton("Нет❌")
            markup.add(btn_yes, btn_no)
            bot.send_message(message.chat.id, text="Ты уверен?", reply_markup=markup)
    elif(mes_text == "да✅" and user_state[str(message.chat.id)] == "del_all_day_is_correct"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        texts = []
        cur_date = helper["day"]
        helper["day"] = ""
        if(not (cur_date in homework.keys())):
            bot.send_message(message.chat.id, text="На этот день ничего не задали, выбери другой день.", reply_markup=markup)
            user_state[str(message.chat.id)] = "del_all_day"
        else:
            for profile in homework[cur_date]:
                if(len(homework[cur_date][profile]["texts"]) != 0):
                    for subject in homework[cur_date][profile]["texts"]:
                        texts.append(cur_date + " " + profile + " " + subject + " texts")
                if(len(homework[cur_date][profile]["im"]) != 0):
                    for subject in homework[cur_date][profile]["im"]:
                        texts.append(cur_date + " " + profile + " " + subject + " im")
            for x in texts:
                day = x.split()[0]
                profile = x.split()[1]
                subject = x.split()[2]
                wh = x.split()[3]
                if(wh == "texts"):
                    del homework[day][profile]["texts"][subject]
                else:
                    if(len(homework[day][profile]["im"]) != 0):
                        if(subject in homework[day][profile]["im"].keys()):
                            for y in homework[day][profile]["im"][subject]:
                                os.remove("./photos/" + y)
                        del homework[day][profile]["im"][subject]
            del homework[day]
            bot.send_message(message.chat.id, text="Домашнее задание успешно удалено.", reply_markup=markup)


    # кнопки редактирования дз
    elif (user_state[str(message.chat.id)] == 'redakt hw' or (user_state[str(message.chat.id)] == 'main menu' and str(message.from_user.id) in admin_list and mes_text == "✨редактировать домашнее задание✨")):
        user_state[str(message.chat.id)] ='redakt hw'
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_hw_1 = types.KeyboardButton("Добавить дз")
        # btn_hw_2 = types.KeyboardButton("Изменить дз")
        btn_hw_3 = types.KeyboardButton("Удалить дз")
        btn_hw_4 = types.KeyboardButton("Удалить все дз")
        btn_hw_5 = types.KeyboardButton("Удалить дз на день")
        markup.add(btn_hw_1, btn_hw_3)
        markup.add(btn_hw_4, btn_hw_5)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        bot.send_message(message.chat.id, text="Выбери действие, которое ты хочешь сделать.", reply_markup=markup)
    

    # добавление расписания текстом
    elif (user_state[str(message.chat.id)] == 'redakt sch' and mes_text == "изменить текст/удалить"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        bot.send_message(message.chat.id, text="Напиши дату в формате ДД.ММ.ГГГГ, на которую ты хочешь добавить/удалить расписание.", reply_markup=markup)
        user_state[str(message.chat.id)] = "add_text_sch"
    elif (user_state[str(message.chat.id)] == 'add_text_sch'):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        if(not is_good_date(mes_text)):
            bot.send_message(message.chat.id, text="Ты ввел дату не в том формате. Пожалуйста, повтори попытку.")
        else:
            helper["day"] = mes_text
            print_schedule(get_number_by_date(mes_text))
            user_state[str(message.chat.id)] = "text_sch"
            bot.send_message(message.chat.id, text="Отправь мне измененное расписание текстом (удалить все/фото, чтобы удалить измененное расписание).", reply_markup=markup)
    elif (user_state[str(message.chat.id)] == 'text_sch'):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        number = get_number_by_date(helper["day"])
        if(len(schedule[str(number)]["im"]) != 0):
            os.remove('./photos/' + schedule[str(number)]["im"])
        sch = schedule[str(number)]["often"]
        schedule[str(number)] = { "often": sch, "today": "", "im": "", "day": "" }
        if(mes_text == "удалить все" or mes_text == "удалить фото"):
            bot.send_message(message.chat.id, text="Расписание успешно удалено!")
        else:
            schedule[str(number)]["today"] = message.text
            schedule[str(number)]["day"] = helper["day"]
            bot.send_message(message.chat.id, text="Расписание успешно добавлено!")
        open('./jsons/schedule.json', 'w', encoding='utf-8').write(json.dumps(schedule, ensure_ascii=False)) 
        helper["day"] = ""

    # добавление расписания фото
    elif (user_state[str(message.chat.id)] == 'redakt sch' and mes_text == "изменить фото"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        bot.send_message(message.chat.id, text="Напиши дату в формате ДД.ММ.ГГГГ, на которую ты хочешь добавить расписание с фото (чтобы удалить фото, вернись в удаление текста).", reply_markup=markup)
        user_state[str(message.chat.id)] = "add_photo_sch"
    elif (user_state[str(message.chat.id)] == 'add_photo_sch'):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        if(not is_good_date(mes_text)):
            bot.send_message(message.chat.id, text="Ты ввел дату не в том формате. Пожалуйста, повтори попытку.")
        else:
            helper["day"] = mes_text
            print_schedule(get_number_by_date(mes_text))
            user_state[str(message.chat.id)] = "photo_sch"
            bot.send_message(message.chat.id, text="Отправь мне фото измененного расписания.", reply_markup=markup)
    elif (user_state[str(message.chat.id)] == 'photo_sch'):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        fileID = message.photo[-1].file_id   
        file_info = bot.get_file(fileID)
        downloaded_file = bot.download_file(file_info.file_path)
        name_of_new_file = randomword(20) + ".jpg"
        src = './photos/' + name_of_new_file
        with open(src, 'wb') as new_file:
            new_file.write(downloaded_file)
        number = get_number_by_date(helper["day"])
        if(len(schedule[str(number)]["im"]) != 0):
            im = schedule[str(number)]["im"]
            os.remove("./photos/" + im)
        sch = schedule[str(number)]["often"]
        schedule[str(number)] = { "often": sch, "today": "", "im": "", "day": "" }
        schedule[str(number)]["im"] = name_of_new_file
        schedule[str(number)]["day"] = helper["day"]
        helper["day"] = ""
        bot.send_message(message.chat.id, text="Расписание успешно добавлено!")
        open('./jsons/schedule.json', 'w', encoding='utf-8').write(json.dumps(schedule, ensure_ascii=False)) 

    # кнопки редактирования расписания
    elif (user_state[str(message.chat.id)] == 'redakt sch' or (user_state[str(message.chat.id)] == 'main menu' and str(message.from_user.id) in admin_list and mes_text == "✨редактировать расписание✨")):
        user_state[str(message.chat.id)] = 'redakt sch'
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_sch_1 = types.KeyboardButton("Изменить текст/удалить")
        btn_sch_2 = types.KeyboardButton("Изменить фото")
        markup.add(btn_sch_1, btn_sch_2)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        bot.send_message(message.chat.id, text="Выбери действие, которое ты хочешь сделать.", reply_markup=markup)


    #кнопка сообщить об отсутствии
    elif (user_state[str(message.chat.id)] == 'main menu' and mes_text == "сообщить об отсутствии📩"):
        user_state[str(message.chat.id)] = "inform_about_absent"
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        bot.send_message(message.chat.id, text="Напиши дату в формате ДД.ММ.ГГГГ, свое имя и фамилию, а также причину и время своего отсутствия. Например: 12.02.2024 Иван Иванов иду в больницу на 1-3 уроках.", reply_markup=markup)
    #считывание ифнормации об отсутствии
    elif (user_state[str(message.chat.id)] == "inform_about_absent"):
        cur_date = mes_text.split()[0]
        if(not is_good_date(cur_date)):
            bot.send_message(message.chat.id, text="Ты ввел дату не в том формате. Пожалуйста, повтори попытку.")
        else:
            if(len(message.text.split()) <= 3):
                bot.send_message(message.chat.id, text="Ты ввел текст не в том формате. Пожалуйста, повтори попытку.")
                return
            name = message.text.split()[1] + " " + message.text.split()[2]
            reason = ""
            for i in range (3, len(mes_text.split())):
                reason = reason + mes_text.split()[i] + " "
            if(not (cur_date in absent.keys())):
                absent[cur_date] = []
            absent[cur_date].append(name + ": " + reason)   
            open('./jsons/absents.json', 'w', encoding='utf-8').write(json.dumps(absent, ensure_ascii=False))   
            bot.send_message(message.chat.id, text="Я сообщу о твоём отсутствии😉")
    # просмотр отсутствующих
    elif (user_state[str(message.chat.id)] == 'main menu' and  str(message.from_user.id) in admin_list and mes_text == "✨посмотреть отсутствующих✨"):
        current_time = datetime.datetime.today()
        year = str(current_time.year)
        month = str(current_time.month)
        day = str(current_time.day)
        if(len(day) < 2): day = "0" + day
        if(len(month) < 2): month = "0" + month
        cur_date = day + "." + month + "." + year
        if(not (cur_date in absent.keys())):
            bot.send_message(message.chat.id, text="Сегодня все присутствуют!!!🎉🎉🎉🎉🎉")
        else:
            ans = ""
            for x in absent[cur_date]:
                ans = ans + str(x) + "\n"
            bot.send_message(message.chat.id, text=ans)
    
    # кнопка посчитать оценки
    elif (user_state[str(message.chat.id)] == 'main menu' and mes_text == "посчитать оценки🧮"):
        user_state[str(message.chat.id)] = "grades"
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        bot.send_message(message.chat.id, text="Напиши свои оценки по предмету через пробел, а я посчитаю, сколько оценок тебе нужно до 4 и 5😉", reply_markup=markup)
    elif (user_state[str(message.chat.id)] == "grades"):
        cnt = 0
        sum = 0
        rounding = 0.5
        was_incorrect = 0
        spaces = 0
        for i in mes_text:
            if (str(i) == "1" or str(i) == "2" or str(i) == "3" or str(i) == "4" or str(i) == "5"):
                cnt += 1
                sum += int(i)
            elif(i != " "):
                was_incorrect = 1
            elif(i == " "):
                spaces += 1
                
        if(was_incorrect == 1 or spaces * 2 + 1 != len(mes_text)):
            bot.send_message(message.chat.id, text="Ты ввел свои оценки неправильно. Пожалуйста, повтори ввод.")
        else:
            cur_grade = sum / cnt
            grade = cur_grade
            if (grade < 4 + rounding):
                ans14 = []
                ans15 = []
                if(cur_grade < 3 + rounding):
                    for i in range(0, 4):
                        grade = (sum + i * 4) / (cnt + i)
                        cnt5 = 0
                        while (grade < 3 + rounding):
                            cnt5 += 1
                            grade = (sum + i * 4 + cnt5 * 5) / (cnt + i + cnt5)
                        ans14.append(i)
                        ans15.append(cnt5)

                ans4 = []
                ans5 = []
                for i in range(0, 4):
                    grade = (sum + i * 4) / (cnt + i)
                    cnt5 = 0
                    while (grade < 4 + rounding):
                        cnt5 += 1
                        grade = (sum + i * 4 + cnt5 * 5) / (cnt + i + cnt5)
                    ans4.append(i)
                    ans5.append(cnt5)
                cur_grade = round(cur_grade, 2)
                if(cur_grade >= 3 + rounding):
                    bot.send_message(message.chat.id, text="Твой средний балл сейчас равен " + str(round(cur_grade, 2)) + "\nДля 5 тебе нужно:\n"\
                                + str(ans4[0]) + " четвёр" + get_ending(ans4[0]) + " и " + str(ans5[0]) + " пятёр" + get_ending(ans5[0]) + "\n"\
                                + str(ans4[1]) + " четвёр" + get_ending(ans4[1]) + " и " + str(ans5[1]) + " пятёр" + get_ending(ans5[1]) + "\n"\
                                + str(ans4[2]) + " четвёр" + get_ending(ans4[2]) + " и " + str(ans5[2]) + " пятёр" + get_ending(ans5[2]) + "\n"\
                                + str(ans4[3]) + " четвёр" + get_ending(ans4[3]) + " и " + str(ans5[3]) + " пятёр" + get_ending(ans5[3]))
                else:
                    bot.send_message(message.chat.id, text="Твой средний балл сейчас равен " + str(cur_grade) + "\nДля 5 тебе нужно:\n"\
                                + str(ans4[0]) + " четвёр" + get_ending(ans4[0]) + " и " + str(ans5[0]) + " пятёр" + get_ending(ans5[0]) + "\n"\
                                + str(ans4[1]) + " четвёр" + get_ending(ans4[1]) + " и " + str(ans5[1]) + " пятёр" + get_ending(ans5[1]) + "\n"\
                                + str(ans4[2]) + " четвёр" + get_ending(ans4[2]) + " и " + str(ans5[2]) + " пятёр" + get_ending(ans5[2]) + "\n"\
                                + str(ans4[3]) + " четвёр" + get_ending(ans4[3]) + " и " + str(ans5[3]) + " пятёр" + get_ending(ans5[3]) + "\n"\
                                "Для 4 тебе нужно:\n"\
                                + str(ans14[0]) + " четвёр" + get_ending(ans14[0]) + " и " + str(ans15[0]) + " пятёр" + get_ending(ans15[0]) + "\n"\
                                + str(ans14[1]) + " четвёр" + get_ending(ans14[1]) + " и " + str(ans15[1]) + " пятёр" + get_ending(ans15[1]) + "\n"\
                                + str(ans14[2]) + " четвёр" + get_ending(ans14[2]) + " и " + str(ans15[2]) + " пятёр" + get_ending(ans15[2]) + "\n"\
                                + str(ans14[3]) + " четвёр" + get_ending(ans14[3]) + " и " + str(ans15[3]) + " пятёр" + get_ending(ans15[3]))
            else:
                cur_grade = round(cur_grade, 2)
                bot.send_message(message.chat.id, text="Твой средний балл сейчас равен " + str(cur_grade) + ", а значит у тебя уже 5!!!👏👏👏👏")

    
    # кнопка сделать оповещение
    elif(user_state[str(message.chat.id)] == 'main menu' and str(message.from_user.id) in admin_list and mes_text == "✨сделать оповещение✨"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        bot.send_message(message.chat.id, text="Напиши текст, а я сообщу его всем ученикам.", reply_markup=markup)
        user_state[str(message.chat.id)] = "make_a_notif"
    elif(user_state[str(message.chat.id)] == 'make_a_notif'):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_back = types.KeyboardButton("Вернуться назад")
        markup.add(btn_back)
        for id in user_state:
            bot.send_message(id, text=message.text)


    elif (user_state[str(message.chat.id)] == 'main menu' and mes_text.split()[0] == 'admin_command'):
        id = str(mes_text.split()[1])
        com = ""
        for i in range(2, len(mes_text.split())):
            com = com + mes_text.split()[i] + " "
        if (com == "разбанить "):
            banned.remove(id)
            open('./jsons/banned.json', 'w', encoding='utf-8').write(json.dumps(banned, ensure_ascii=False))
            bot.send_message(message.chat.id, text="Разбанен(")
        elif (com == "забанить "):
            banned.append(id)
            open('./jsons/banned.json', 'w', encoding='utf-8').write(json.dumps(banned, ensure_ascii=False))
            bot.send_message(message.chat.id, text="Забанен!")
        elif (com == "удалить админа "):
            admin_list.remove(id)
            open('./jsons/admins.json', 'w', encoding='utf-8').write(json.dumps(admin_list, ensure_ascii=False))
            bot.send_message(message.chat.id, text="Удален")
        elif (com == "добавить админа "):
            admin_list.append(id)
            open('./jsons/admins.json', 'w', encoding='utf-8').write(json.dumps(admin_list, ensure_ascii=False))
            bot.send_message(message.chat.id, text="Добавлен")
    

    else:
        bot.send_message(message.chat.id, text="Пожалуйста, повтори вопрос.")
    
    open('./jsons/users_states.json', 'w', encoding='utf-8').write(json.dumps(user_state, ensure_ascii=False)) 
    open('./jsons/homeworks.json', 'w', encoding='utf-8').write(json.dumps(homework, ensure_ascii=False)) 
    open('./jsons/edithw.json', 'w', encoding='utf-8').write(json.dumps(helper, ensure_ascii=False)) 

    if(ADMIN_CHAT_ID is not None and mes_text != "" and str(message.chat.id) != str(ADMIN_CHAT_ID)):
        bot.send_message(ADMIN_CHAT_ID, str(message.chat.id) + "/" + message.from_user.first_name + "/" + str(message.from_user.username) + ", " + user_state[str(message.chat.id)] + ": " + str(mes_text))


# для локальных тестов
bot.polling(none_stop=True)

# для сервера:
# while(True):
#     try:
#         bot.polling(none_stop=True)
#     except (requests.exceptions.ReadTimeout, requests.exceptions.ConnectionError) as e:
#         print("Telegram bot module went out, try to relaunch...")
