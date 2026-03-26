import re
from datetime import datetime

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from config import REGISTRATION_URL
from keyboards import (
    BTN_ABOUT,
    BTN_HELP,
    BTN_REGISTER,
    BTN_ROUTE,
    DISTANCES,
    get_distance_keyboard,
    get_gender_keyboard,
    get_main_menu_keyboard,
    get_yes_no_keyboard,
)

router = Router()

DISTANCE_MAP = {value: title for title, value in DISTANCES}
YES_VALUES = {"так": True, "ні": False}
GENDER_VALUES = {"чоловік": "Ч", "жінка": "Ж"}
CURRENT_YEAR = datetime.now().year
MIN_YEAR = 1920


class RegistrationStates(StatesGroup):
    discipline = State()
    first_name = State()
    last_name = State()
    dob_day = State()
    dob_month = State()
    dob_year = State()
    gender = State()
    country = State()
    territory = State()
    city = State()
    club = State()
    phone = State()
    email = State()
    additional_ato = State()
    additional_invalid1 = State()
    additional_invalid2 = State()
    additional_insurance = State()
    additional_promocode = State()
    confirm_regulations = State()
    confirm_personal = State()


@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "Вітаю на реєстрації НАПІВМАРАФОН VINNYTSYA RUN, 24.05.2026.\n"
        "Оберіть дію в меню.",
        reply_markup=get_main_menu_keyboard(),
    )


@router.message(Command("cancel"))
async def cancel_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Реєстрацію скасовано.", reply_markup=get_main_menu_keyboard())


@router.message(F.text == BTN_ABOUT)
async def about_handler(message: Message) -> None:
    await message.answer(
        "НАПІВМАРАФОН VINNYTSYA RUN, 24.05.2026\n"
        f"Деталі та офіційна реєстрація: {REGISTRATION_URL}"
    )


@router.message(F.text == BTN_HELP)
async def help_handler(message: Message) -> None:
    await message.answer(
        "Якщо потрібна допомога: напишіть організаторам або введіть /cancel для скидання анкети."
    )


@router.message(F.text == BTN_ROUTE)
async def route_handler(message: Message) -> None:
    await message.answer(f"Маршрут дивіться на офіційній сторінці: {REGISTRATION_URL}")


@router.message(F.text == BTN_REGISTER)
async def register_start_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(RegistrationStates.discipline)
    await message.answer("Крок 1/3. Оберіть дистанцію:", reply_markup=get_distance_keyboard())


@router.callback_query(F.data.startswith("distance:"))
async def distance_handler(callback: CallbackQuery, state: FSMContext) -> None:
    if await state.get_state() != RegistrationStates.discipline.state:
        await callback.answer()
        return

    discipline_id = callback.data.split("distance:", maxsplit=1)[1]
    discipline_title = DISTANCE_MAP.get(discipline_id)
    if not discipline_title:
        await callback.answer("Некоректна дистанція", show_alert=True)
        return

    await state.update_data(discipline=discipline_id, discipline_label=discipline_title)
    await state.set_state(RegistrationStates.first_name)
    await callback.message.answer("Крок 2/3. Введіть ім'я:", reply_markup=ReplyKeyboardRemove())
    await callback.answer()


@router.message(RegistrationStates.first_name)
async def first_name_handler(message: Message, state: FSMContext) -> None:
    value = normalize_text(message.text)
    if len(value) < 2:
        await message.answer("Введіть коректне ім'я.")
        return

    await state.update_data(firstName=value)
    await state.set_state(RegistrationStates.last_name)
    await message.answer("Введіть прізвище:")


@router.message(RegistrationStates.last_name)
async def last_name_handler(message: Message, state: FSMContext) -> None:
    value = normalize_text(message.text)
    if len(value) < 2:
        await message.answer("Введіть коректне прізвище.")
        return

    await state.update_data(lastName=value)
    await state.set_state(RegistrationStates.dob_day)
    await message.answer("Дата народження: день (1-31):")


@router.message(RegistrationStates.dob_day)
async def dob_day_handler(message: Message, state: FSMContext) -> None:
    value = normalize_text(message.text)
    if not value.isdigit() or not 1 <= int(value) <= 31:
        await message.answer("День має бути від 1 до 31.")
        return

    await state.update_data(dob_day=f"{int(value):02d}")
    await state.set_state(RegistrationStates.dob_month)
    await message.answer("Місяць (1-12):")


@router.message(RegistrationStates.dob_month)
async def dob_month_handler(message: Message, state: FSMContext) -> None:
    value = normalize_text(message.text)
    if not value.isdigit() or not 1 <= int(value) <= 12:
        await message.answer("Місяць має бути від 1 до 12.")
        return

    await state.update_data(dob_month=f"{int(value):02d}")
    await state.set_state(RegistrationStates.dob_year)
    await message.answer(f"Рік народження ({MIN_YEAR}-{CURRENT_YEAR}):")


@router.message(RegistrationStates.dob_year)
async def dob_year_handler(message: Message, state: FSMContext) -> None:
    value = normalize_text(message.text)
    if not value.isdigit() or not MIN_YEAR <= int(value) <= CURRENT_YEAR:
        await message.answer(f"Рік має бути від {MIN_YEAR} до {CURRENT_YEAR}.")
        return

    day_month = await state.get_data()
    day = int(day_month["dob_day"])
    month = int(day_month["dob_month"])
    year = int(value)

    if not is_valid_date(day, month, year):
        await message.answer("Такої дати не існує. Перевір день/місяць.")
        return

    await state.update_data(dob_year=value, dob=f"{year:04d}-{month:02d}-{day:02d}")
    await state.set_state(RegistrationStates.gender)
    await message.answer("Оберіть стать:", reply_markup=get_gender_keyboard())


@router.message(RegistrationStates.gender)
async def gender_handler(message: Message, state: FSMContext) -> None:
    value = normalize_text(message.text).lower()
    gender_code = GENDER_VALUES.get(value)
    if not gender_code:
        await message.answer("Оберіть: Чоловік або Жінка.")
        return

    await state.update_data(gender=gender_code)
    await state.set_state(RegistrationStates.country)
    await message.answer("Країна (наприклад: Україна):", reply_markup=ReplyKeyboardRemove())


@router.message(RegistrationStates.country)
async def country_handler(message: Message, state: FSMContext) -> None:
    value = normalize_text(message.text)
    if len(value) < 2:
        await message.answer("Введіть країну.")
        return

    await state.update_data(country=value)
    await state.set_state(RegistrationStates.territory)
    await message.answer("Область / територія:")


@router.message(RegistrationStates.territory)
async def territory_handler(message: Message, state: FSMContext) -> None:
    value = normalize_text(message.text)
    if len(value) < 2:
        await message.answer("Введіть область / територію.")
        return

    await state.update_data(territory=value)
    await state.set_state(RegistrationStates.city)
    await message.answer("Місто:")


@router.message(RegistrationStates.city)
async def city_handler(message: Message, state: FSMContext) -> None:
    value = normalize_text(message.text)
    if len(value) < 2:
        await message.answer("Введіть місто.")
        return

    await state.update_data(city=value)
    await state.set_state(RegistrationStates.club)
    await message.answer("Клуб (або '-'): ")


@router.message(RegistrationStates.club)
async def club_handler(message: Message, state: FSMContext) -> None:
    value = normalize_text(message.text)
    await state.update_data(club=value if value else "-")
    await state.set_state(RegistrationStates.phone)
    await message.answer("Телефон, приклад: +380931234567")


@router.message(RegistrationStates.phone)
async def phone_handler(message: Message, state: FSMContext) -> None:
    raw = normalize_text(message.text).replace(" ", "")
    if not re.fullmatch(r"\+?\d{10,15}", raw):
        await message.answer("Некоректний номер. Приклад: +380931234567")
        return

    if not raw.startswith("+"):
        raw = f"+{raw}"

    await state.update_data(phone=raw)
    await state.set_state(RegistrationStates.email)
    await message.answer("Email:")


@router.message(RegistrationStates.email)
async def email_handler(message: Message, state: FSMContext) -> None:
    value = normalize_text(message.text)
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
        await message.answer("Введіть коректний email.")
        return

    await state.update_data(email=value)
    await state.set_state(RegistrationStates.additional_ato)
    await message.answer("Крок 3/3. Учасник бойових дій? (-50%)", reply_markup=get_yes_no_keyboard())


@router.message(RegistrationStates.additional_ato)
async def additional_ato_handler(message: Message, state: FSMContext) -> None:
    parsed = parse_yes_no(message.text)
    if parsed is None:
        await message.answer("Оберіть Так або Ні.")
        return

    await state.update_data(additional_ato=parsed)
    await state.set_state(RegistrationStates.additional_invalid1)
    await message.answer("Людина з інвалідністю? (-20%)", reply_markup=get_yes_no_keyboard())


@router.message(RegistrationStates.additional_invalid1)
async def additional_invalid1_handler(message: Message, state: FSMContext) -> None:
    parsed = parse_yes_no(message.text)
    if parsed is None:
        await message.answer("Оберіть Так або Ні.")
        return

    await state.update_data(additional_invalid1=parsed)
    await state.set_state(RegistrationStates.additional_invalid2)
    await message.answer("Пенсіонер? (-20%)", reply_markup=get_yes_no_keyboard())


@router.message(RegistrationStates.additional_invalid2)
async def additional_invalid2_handler(message: Message, state: FSMContext) -> None:
    parsed = parse_yes_no(message.text)
    if parsed is None:
        await message.answer("Оберіть Так або Ні.")
        return

    await state.update_data(additional_invalid2=parsed)
    await state.set_state(RegistrationStates.additional_insurance)
    await message.answer("Оформити страховку (+100 грн)?", reply_markup=get_yes_no_keyboard())


@router.message(RegistrationStates.additional_insurance)
async def additional_insurance_handler(message: Message, state: FSMContext) -> None:
    parsed = parse_yes_no(message.text)
    if parsed is None:
        await message.answer("Оберіть Так або Ні.")
        return

    await state.update_data(additional_insurance=parsed)
    await state.set_state(RegistrationStates.additional_promocode)
    await message.answer("Промокод (або '-'): ", reply_markup=ReplyKeyboardRemove())


@router.message(RegistrationStates.additional_promocode)
async def additional_promocode_handler(message: Message, state: FSMContext) -> None:
    value = normalize_text(message.text)
    await state.update_data(additional_promocode="" if value == "-" else value)
    await state.set_state(RegistrationStates.confirm_regulations)
    await message.answer("Погоджуєтесь з регламентом?", reply_markup=get_yes_no_keyboard())


@router.message(RegistrationStates.confirm_regulations)
async def confirm_regulations_handler(message: Message, state: FSMContext) -> None:
    parsed = parse_yes_no(message.text)
    if parsed is None:
        await message.answer("Оберіть Так або Ні.")
        return
    if not parsed:
        await message.answer("Для завершення реєстрації потрібна згода з регламентом.")
        return

    await state.update_data(confirm_regulations=True)
    await state.set_state(RegistrationStates.confirm_personal)
    await message.answer("Погоджуєтесь на обробку персональних даних?", reply_markup=get_yes_no_keyboard())


@router.message(RegistrationStates.confirm_personal)
async def confirm_personal_handler(message: Message, state: FSMContext) -> None:
    parsed = parse_yes_no(message.text)
    if parsed is None:
        await message.answer("Оберіть Так або Ні.")
        return
    if not parsed:
        await message.answer("Для завершення реєстрації потрібна згода на обробку даних.")
        return

    await state.update_data(confirm_personal=True)
    data = await state.get_data()
    payload = build_payload(data)

    print("NEW_REGISTRATION:", payload)

    await message.answer(
        "Дякуємо. Реєстрацію збережено в боті.\n"
        "За потреби можна повторити через кнопку 'Реєстрація'.",
        reply_markup=get_main_menu_keyboard(),
    )
    await state.clear()


@router.message()
async def fallback_handler(message: Message) -> None:
    await message.answer(
        "Натисни 'Реєстрація' для старту або /cancel для скидання поточного кроку.",
        reply_markup=get_main_menu_keyboard(),
    )


def normalize_text(text: str | None) -> str:
    return (text or "").strip()


def parse_yes_no(text: str | None) -> bool | None:
    if not text:
        return None
    return YES_VALUES.get(text.strip().lower())


def is_valid_date(day: int, month: int, year: int) -> bool:
    try:
        datetime(year=year, month=month, day=day)
        return True
    except ValueError:
        return False


def build_payload(data: dict) -> dict:
    return {
        "discipline": data.get("discipline", ""),
        "firstName": data.get("firstName", ""),
        "lastName": data.get("lastName", ""),
        "dob_day": data.get("dob_day", ""),
        "dob_month": data.get("dob_month", ""),
        "dob_year": data.get("dob_year", ""),
        "dob": data.get("dob", ""),
        "gender": data.get("gender", ""),
        "country": data.get("country", ""),
        "territory": data.get("territory", ""),
        "city": data.get("city", ""),
        "club": data.get("club", ""),
        "phone": data.get("phone", ""),
        "email": data.get("email", ""),
        "additional_ato": data.get("additional_ato", False),
        "additional_invalid1": data.get("additional_invalid1", False),
        "additional_invalid2": data.get("additional_invalid2", False),
        "additional_insurance": data.get("additional_insurance", False),
        "additional_promocode": data.get("additional_promocode", ""),
        "confirm_regulations": data.get("confirm_regulations", False),
        "confirm_personal": data.get("confirm_personal", False),
    }
