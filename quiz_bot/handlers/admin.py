import os
import json
import shutil
from datetime import datetime
from aiogram import Router, types, F, Bot
from aiogram.filters import BaseFilter
from quiz_bot.utils.content_loader import reload_questions

router = Router()

class IsAdmin(BaseFilter):
    async def __call__(self, message: types.Message) -> bool:
        admin_ids = os.getenv("ADMIN_IDS", "").split(",")
        return str(message.from_user.id) in admin_ids

@router.message(IsAdmin(), F.document)
async def handle_document(message: types.Message, bot: Bot):
    """Handle document uploads from admins."""
    document = message.document
    
    # Check if it's a config file
    if document.file_name == "quiz_config.json":
        await handle_config_upload(message, bot, document)
    else:
        # Show file ID for other documents
        await message.reply(
            f"📂 <b>Type:</b> document\n🆔 <code>{document.file_id}</code>", 
            parse_mode="HTML"
        )

async def handle_config_upload(message: types.Message, bot: Bot, document):
    """Handle quiz_config.json upload with validation and backup."""
    try:
        # Send processing message
        status_msg = await message.reply("⏳ Обработка конфигурации...")
        
        # Download the file
        file = await bot.get_file(document.file_id)
        temp_path = f"/tmp/quiz_config_{message.from_user.id}.json"
        await bot.download_file(file.file_path, temp_path)
        
        # Validate JSON format
        try:
            with open(temp_path, 'r', encoding='utf-8') as f:
                new_config = json.load(f)
        except json.JSONDecodeError as e:
            await status_msg.edit_text(f"❌ Ошибка: Неверный формат JSON\n\n<code>{str(e)}</code>", parse_mode="HTML")
            os.remove(temp_path)
            return
        
        # Validate structure
        required_fields = ['questions', 'results_logic', 'final_message', 'messages']
        missing_fields = [field for field in required_fields if field not in new_config]
        
        if missing_fields:
            await status_msg.edit_text(
                f"❌ Ошибка: Отсутствуют обязательные поля:\n\n" + 
                "\n".join([f"• <code>{field}</code>" for field in missing_fields]),
                parse_mode="HTML"
            )
            os.remove(temp_path)
            return
        
        # Validate questions structure
        if not isinstance(new_config['questions'], list) or len(new_config['questions']) == 0:
            await status_msg.edit_text("❌ Ошибка: Поле 'questions' должно содержать список вопросов")
            os.remove(temp_path)
            return
        
        # Create backup
        config_path = os.path.join(os.path.dirname(__file__), '../data/quiz_config.json')
        backup_dir = os.path.join(os.path.dirname(__file__), '../data/backups')
        os.makedirs(backup_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(backup_dir, f"quiz_config_{timestamp}.json")
        
        try:
            shutil.copy2(config_path, backup_path)
            backup_created = True
        except Exception as e:
            backup_created = False
            backup_error = str(e)
        
        # Replace config file
        shutil.move(temp_path, config_path)
        
        # Reload config in memory
        reload_questions()
        
        # Send success message
        success_msg = f"✅ <b>Конфигурация успешно обновлена!</b>\n\n"
        success_msg += f"📊 Вопросов: {len(new_config['questions'])}\n"
        success_msg += f"🎯 Категорий результатов: {len(new_config['results_logic'])}\n"
        
        if backup_created:
            success_msg += f"\n💾 Backup: <code>{os.path.basename(backup_path)}</code>"
        else:
            success_msg += f"\n⚠️ Backup не создан: {backup_error}"
        
        await status_msg.edit_text(success_msg, parse_mode="HTML")
        
    except Exception as e:
        await message.reply(f"❌ Ошибка при обработке файла:\n\n<code>{str(e)}</code>", parse_mode="HTML")
        # Cleanup temp file if it exists
        if os.path.exists(temp_path):
            os.remove(temp_path)

@router.message(IsAdmin(), F.content_type.in_({'photo', 'video', 'audio', 'voice', 'video_note'}))
async def get_file_id(message: types.Message):
    """Get file ID for media files."""
    file_id = None
    type_name = message.content_type

    if message.photo:
        # Photos are a list, take the last one (highest quality)
        file_id = message.photo[-1].file_id
    elif message.video:
        file_id = message.video.file_id
    elif message.audio:
        file_id = message.audio.file_id
    elif message.voice:
        file_id = message.voice.file_id
    elif message.video_note:
        file_id = message.video_note.file_id

    if file_id:
        await message.reply(f"📂 <b>Type:</b> {type_name}\n🆔 <code>{file_id}</code>", parse_mode="HTML")
    else:
        await message.reply("Could not retrieve file ID.")

