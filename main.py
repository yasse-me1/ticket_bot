import asyncio
from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart , Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.state import State,StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
import asyncpg

TOKEN="8502779158:AAGP7RmBSJNfUQx4y2FrzZ8Eig6ygaZDfog"
bot=Bot(token=TOKEN)
dp=Dispatcher()

DB_USER = "postgres"
DB_PASSWORD = "20090927"
DB_NAME = "bot_db"
DB_HOST = "localhost"
DB_PORT = 5432

async def connect_db():
    global db
    db = await asyncpg.connect(
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        host=DB_HOST,
        port=DB_PORT
    )
    print("✅ Database ulandi")


inlines = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="Tadbirlar ro'yxati", callback_data="royxatlar")
        ],
          [
            InlineKeyboardButton(text="Ma'lumot", callback_data="malumot"),
            InlineKeyboardButton(text="Aloqa uchun", callback_data="aloqa")
        ]
    ]
)


ortga_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Ortga", callback_data="ortga")]
    ]
)
#Tadbirlar royxati bosilsa

tadbirlar_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🎶 Konsert", callback_data="konsert")],
        [InlineKeyboardButton(text="🎓 Seminar", callback_data="seminar")],
        [InlineKeyboardButton(text="⚽ Sport", callback_data="sport")]
    ]
)

bron_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="✅ Bron qilish", callback_data="bron")],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="bekor")]
    ]
)

phone_kb = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="📞 Telefonni yuborish", request_contact=True)
        ]
    ],resize_keyboard=True,)

@dp.message(CommandStart())
async def start_handler(msg:Message):
    await msg.answer(f"Assalomu Alaykum {msg.from_user.full_name} , Tadbir va chipta bron botiga xush kelibsiz \n 🎫Ma’lumot olish uchun quyidagi tugmalardan birini bosing 👇",reply_markup=inlines)

@dp.callback_query(F.data == "royxatlar")
async def tb_royxat(call : CallbackQuery):
    await call.message.answer(
        "🎭 Mavjud tadbirlar ro'yxati:\n\n""Kerakli tadbirni tanlang 👇", reply_markup=tadbirlar_kb
    )
    await call.answer()


@dp.callback_query(F.data == "konsert")
async def konsert_mal(call : CallbackQuery):
    await call.message.answer(
        "🎶 Konsert\n"
        "📅 Sana: 25-yanvar\n"
        "📍 Joy: Istiqlol saroyi\n"
        "💰 Narx: 100 000 so'm\n\n"
        "Bron qilishni xohlaysizmi?" ,  reply_markup = bron_kb
    )

    await call.answer()

@dp.callback_query(F.data == "seminar")
async def seminar_info(call: CallbackQuery):
    await call.message.answer(
        "🎓 Seminar\n"
        "📅 Sana: 2-fevral\n"
        "📍 Joy: Yoshlar markazi\n"
        "💰 Narx: 50 000 so'm\n\n"
        "Bron qilishni xohlaysizmi?" ,  reply_markup = bron_kb
    )
    await call.answer()

@dp.callback_query(F.data == "sport")
async def sport_info(call: CallbackQuery):
    await call.message.answer(
        "⚽ Sport o‘yini\n"
        "📅 Sana: 10-fevral\n"
        "📍 Joy: Bunyodkor stadioni\n"
        "💰 Narx: 70 000 so'm\n\n"
        "Bron qilishni xohlaysizmi?" , reply_markup = bron_kb
    )
    await call.answer()


class BronState(StatesGroup):
    name = State()
    phone = State()

@dp.callback_query(F.data == "bron")
async def bron_qil(call : CallbackQuery , state : FSMContext):
    await call.message.answer("Iltimos ismingizni kiriting: ")
    await state.set_state(BronState.name)
    await call.answer()

@dp.message(BronState.name)
async def ism_ol(msg : Message , state : FSMContext):
    await state.update_data(name = msg.text)
    await msg.answer("Iltimos telefon raqamingizni kiriting: " ,  reply_markup = phone_kb)
    await state.set_state(BronState.phone) 

@dp.message(BronState.phone, F.content_type == "contact")
async def get_phone(msg: Message, state: FSMContext):
    data = await state.get_data()
    name = data["name"]

    phone = msg.contact.phone_number 

    await msg.answer(
        f"✅ Bron muvaffaqiyatli amalga oshirildi!\n\n"
        f"👤 Ism: {name}\n"
        f"📞 Tel: {phone}",
        reply_markup=ortga_kb
    )
    await db.execute(
        """
        INSERT INTO bronlar (telegram_id, name, phone)
        VALUES ($1, $2, $3)
        ON CONFLICT (telegram_id) DO NOTHING
        """,
        msg.from_user.id,
        name,
        phone
    )

    await state.clear()

@dp.message(BronState.phone, F.content_type == "text")
async def wrong_phone(msg: Message):
    await msg.answer(
        "❌ Iltimos, telefon raqamingizni faqat 📞 tugma orqali yuboring!" , reply_markup = phone_kb
    )


@dp.callback_query(F.data == "bekor")
async def bron_bekor(callback: CallbackQuery, state: FSMContext):
    await state.clear()

    await callback.message.answer(
        "❌ Bron qilish bekor qilindi.\n\n"
        "Quyidagi menyudan foydalanishingiz mumkin 👇",reply_markup=inlines   
    )
    await callback.answer()

@dp.callback_query(F.data == "malumot")
async def malumot_un(callback: CallbackQuery):
    await callback.message.answer(
        "🤖 Bot imkoniyatlari:\n\n"
        "/tadbirlar — Tadbirlarni ko‘rish\n"
        "/orindiq — O‘rinni tanlash\n"
        "/eslatma — Eslatma olish",
        reply_markup=ortga_kb
    )
    await callback.answer()


@dp.callback_query(F.data == "aloqa")
async def aloqa_un(callback: CallbackQuery):
    await callback.message.answer(
        "📞 Savollar bo'yicha aloqa:\n"
        "☎️ +998 90 123 45 67\n"
        "📩 @admin_username",reply_markup=ortga_kb
    )


@dp.callback_query(F.data == "ortga")
async def ortga_menu(callback: CallbackQuery):
    await callback.message.answer(
        "Asosiy menyu 👇",reply_markup=inlines
    )
    await callback.answer()



@dp.message(Command("tadbirlar"))
async def cmd_tadbirlar(msg: Message):
    await msg.answer(
        "🎭 Mavjud tadbirlar:\n\nKerakli tadbirni tanlang 👇",
        reply_markup=tadbirlar_kb
    )


@dp.message(Command("orindiq"))
async def cmd_orindiq(msg: Message):
    await msg.answer(
        "💺 O‘rinni tanlash funksiyasi tez orada qo‘shiladi.\n"
        "Hozircha tadbirni tanlab bron qilishingiz mumkin 🙂"
    )

@dp.message(Command("eslatma"))
async def cmd_eslatma(msg: Message):
    await msg.answer(
        "⏰ Eslatma funksiyasi ishlab chiqilmoqda.\n"
        "Keyingi yangilanishlarda qo‘shiladi 🚀"
    )




async def main():
    print("Bot is start...")
    await connect_db()
    await dp.start_polling(bot)

if __name__=="__main__":
    asyncio.run(main())