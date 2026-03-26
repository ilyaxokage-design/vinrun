from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

BTN_REGISTER = "Реєстрація"
BTN_ABOUT = "Про забіг"
BTN_HELP = "Допомога"
BTN_ROUTE = "Маршрут"

DISTANCES = [
    ("21 км (1550 грн)", "194"),
    ("10 км (1300 грн)", "195"),
    ("5 км (1150 грн)", "196"),
    ("3 км (700 грн)", "197"),
    ("1 км (650 грн)", "198"),
    ("Онлайн забіг (600 грн)", "203"),
    ("Діти 1.0 км (500 грн)", "199"),
    ("Діти 0.4 км (400 грн)", "200"),
    ("Діти 0.2 км (400 грн)", "201"),
    ("Забіг з улюбленцем 0.4 км (300 грн)", "202"),
]

GENDERS = ["Чоловік", "Жінка"]
YES_NO_OPTIONS = ["Так", "Ні"]


def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_REGISTER), KeyboardButton(text=BTN_ABOUT)],
            [KeyboardButton(text=BTN_HELP), KeyboardButton(text=BTN_ROUTE)],
        ],
        resize_keyboard=True,
    )


def get_distance_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for title, value in DISTANCES:
        builder.row(InlineKeyboardButton(text=title, callback_data=f"distance:{value}"))
    return builder.as_markup()


def get_gender_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=item)] for item in GENDERS],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def get_yes_no_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=item)] for item in YES_NO_OPTIONS],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
