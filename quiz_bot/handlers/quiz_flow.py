from aiogram import Router, types, F
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from quiz_bot.utils.content_loader import get_questions
from quiz_bot.key_boards.builders import build_question_keyboard
from quiz_bot.database.queries import save_result

from quiz_bot.utils.notifications import notify_admin, edit_admin_message
import asyncio
from datetime import datetime

router = Router()

class QuizState(StatesGroup):
    taking_test = State()
    completed = State()

@router.callback_query(F.data == "start_test")
async def start_quiz(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(QuizState.taking_test)
    await state.update_data(score=0, current_index=0)
    
    
    
    # Notify admin (Start Live Message)
    start_time = datetime.now().strftime("%H:%M:%S")
    user_info = f"@{callback.from_user.username}" if callback.from_user.username else f"ID: {callback.from_user.id}"
    msg = await notify_admin(callback.bot, f"📝 <b>Test Started</b>\nUser: {user_info}\nStatus: Started\nStart Time: {start_time}\nProgress: 0/...")
    
    if msg:
        await state.update_data(admin_message_id=msg.message_id, start_time=start_time)
    
    await send_question(callback.message, 0)

async def send_question(message: types.Message, index: int):
    config = get_questions()
    question = config['questions'][index]
    
    msgs = config.get('messages', {})
    progress_tmpl = msgs.get('progress_template', 'Question {current}/{total}')
    progress_text = progress_tmpl.format(current=index + 1, total=len(config['questions']))
    
    text = f"{progress_text}\n\n{question['text']}"
    keyboard = build_question_keyboard(question['options'])
    
    # Try to edit the message, if not possible (e.g. first question after text), send new
    try:
        await message.edit_text(text, reply_markup=keyboard)
    except Exception:
        await message.answer(text, reply_markup=keyboard)

@router.callback_query(QuizState.taking_test, F.data.startswith("ans_"))
async def answer_handler(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    score = int(callback.data.split("_")[1])
    data = await state.get_data()
    
    new_score = data['score'] + score
    next_index = data['current_index'] + 1
    
    await state.update_data(score=new_score, current_index=next_index)

    # Update admin message
    admin_msg_id = data.get('admin_message_id')
    start_time = data.get('start_time', 'N/A')
    if admin_msg_id:
        user_info = f"@{callback.from_user.username}" if callback.from_user.username else f"ID: {callback.from_user.id}"
        await edit_admin_message(
            callback.bot, 
            admin_msg_id, 
            f"📝 <b>Test In Progress</b>\nUser: {user_info}\nStatus: Question {next_index}\nStart Time: {start_time}\nLast Answer Score: {score}\nTotal Score: {new_score}"
        )
    
    config = get_questions()
    if next_index < len(config['questions']):
        await send_question(callback.message, next_index)
    else:
        await finish_quiz(callback.message, state, new_score)

async def finish_quiz(message: types.Message, state: FSMContext, total_score: int):
    await state.set_state(QuizState.completed)
    
    config = get_questions()
    
    # Calculate result
    result_category = "Unknown"
    result_text = "No result found."
    video_id = None
    
    for logic in config['results_logic']:
        if logic['min'] <= total_score <= logic['max']:
            result_category = logic['category']
            result_text = logic['text']
            video_id = logic['video_id']
            break
            
    # Save to DB
    await save_result(message.chat.id, total_score, result_category)

    # Update admin message (Final Result)
    end_time = datetime.now().strftime("%H:%M:%S")
    data = await state.get_data()
    admin_msg_id = data.get('admin_message_id')
    start_time = data.get('start_time', 'N/A')
    
    # Store result info for CTA step
    await state.update_data(
        end_time=end_time,
        final_result_category=result_category,
        final_total_score=total_score
    )

    if admin_msg_id:
        user_info = f"@{message.chat.username}" if message.chat.username else f"ID: {message.chat.id}"
        await edit_admin_message(
            message.bot, 
            admin_msg_id, 
            f"✅ <b>Test Completed</b>\nUser: {user_info}\nStatus: Finished\nStart Time: {start_time}\nEnd Time: {end_time}\nResult: {result_category}\nFinal Score: {total_score}"
        )
    
    final_msg_config = config.get('final_message', {})
    header = final_msg_config.get('header', 'Test Completed!')
    score_tmpl = final_msg_config.get('score_template', 'Your Score: {score}')
    cat_tmpl = final_msg_config.get('category_template', 'Category: {category}')
    
    text_msg = f"{header}\n{score_tmpl.format(score=total_score)}\n{cat_tmpl.format(category=result_category)}\n\n{result_text}"
    
    await message.edit_text(text_msg)
    
    if video_id:
        await message.answer_video(video_id)
        
    await asyncio.sleep(2)
    
    cta_text = final_msg_config.get('cta_text', 'Want to learn more?')
    cta_link = final_msg_config.get('cta_link')
    cta_btn_text = final_msg_config.get('cta_button_text', 'Buy Course')
    
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    builder = InlineKeyboardBuilder()
    
    if cta_link and cta_link.startswith('http'):
        # Store link in state or just pass it via callback logic? 
        # Better to use callback to track, then redirect.
        # Since we can't easily pass URL in callback data (length limit), we'll rely on config in the handler.
        builder.button(text=cta_btn_text, callback_data="track_cta")
    
    await message.answer(cta_text, reply_markup=builder.as_markup())

@router.callback_query(F.data == "track_cta")
async def track_cta_click(callback: types.CallbackQuery, state: FSMContext):
    # Get CTA details first
    config = get_questions()
    final_msg_config = config.get('final_message', {})
    cta_link = final_msg_config.get('cta_link')
    cta_btn_text = final_msg_config.get('cta_button_text', 'Buy Course')

    # Update admin message (CTA Clicked)
    data = await state.get_data()
    admin_msg_id = data.get('admin_message_id')
    
    if admin_msg_id:
        start_time = data.get('start_time', 'N/A')
        end_time = data.get('end_time', 'N/A')
        result_category = data.get('final_result_category', 'Unknown')
        total_score = data.get('final_total_score', 0)
        click_time = datetime.now().strftime("%H:%M:%S")
        
        user_info = f"@{callback.from_user.username}" if callback.from_user.username else f"ID: {callback.from_user.id}"
        
        await edit_admin_message(
            callback.bot, 
            admin_msg_id, 
            f"🎯 <b>Test Completed & CTA Clicked</b>\n"
            f"User: {user_info}\n"
            f"Status: Clicked CTA (Conversion)\n"
            f"Start Time: {start_time}\n"
            f"End Time: {end_time}\n"
            f"CTA Click: {click_time}\n"
            f"CTA Button: {cta_btn_text}\n"
            f"CTA Link: {cta_link}\n"
            f"Result: {result_category}\n"
            f"Final Score: {total_score}"
        )
    
    if cta_link:
        await callback.answer(url=cta_link)
    else:
        await callback.answer("Link not found.", show_alert=True)

