from aiogram import Router, types
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder

router = Router()

@router.message(CommandStart())
async def command_start_handler(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="🚀 Testni boshlash", callback_data="start_quiz"))
    builder.row(types.InlineKeyboardButton(text="💎 VIP obuna", callback_data="buy_premium"))
    
    await message.answer(
        f"Salom, {message.from_user.full_name}! 👋\n"
        f"Sessiyaga tayyormisiz? Fanlardan test yechishni boshlaymizmi?",
        reply_markup=builder.as_markup()
    )