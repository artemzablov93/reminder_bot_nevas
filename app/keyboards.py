from aiogram.types import ReplyKeyboardMarkup, KeyboardButton 

main = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Составить расписание созвона")],
                                     [KeyboardButton(text="Помощь")]],
                            resize_keyboard=True, 
                            input_field_placeholder="Что вы хотите сделать?")



