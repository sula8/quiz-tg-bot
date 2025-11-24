# Telegram Quiz Funnel Bot Documentation

## 1. Project Overview
The **Quiz Funnel Bot** is a Telegram bot designed to conduct quizzes, calculate user scores, segment users based on results, and deliver targeted content (videos/offers). It features a modular architecture using `aiogram 3.x` and `SQLite`.

### Key Features
- **Interactive Quiz**: Supports multi-step questions with scored options and emoji support.
- **Automated Scoring**: Calculates total score and assigns a result category.
- **Content Delivery**: Sends specific messages and media based on the result.
- **Dynamic Config Updates**: Admins can upload new quiz configurations without server access.
- **Admin Tools**: 
  - File ID helper to retrieve Telegram File IDs for media
  - Config upload with validation and automatic backup
- **Data Persistence**: Stores user data and test results in a local SQLite database.
- **Localization**: Full Russian language support with customizable messages.

---

## 2. Installation Guide

### Prerequisites
- Python 3.10 or higher
- A Telegram Bot Token (from [@BotFather](https://t.me/BotFather))

### Installation Steps
1.  **Clone the repository**:
    ```bash
    git clone <repository_url>
    cd quiz-tg-bot
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Environment**:
    - Copy the `.env` template (if not present, create one in `quiz_bot/.env`):
      ```env
      BOT_TOKEN=your_bot_token_here
      ADMIN_IDS=123456789,987654321
      GROUP_CHAT_ID=-100123456789
      ```
    - Replace `your_bot_token_here` with your actual token.
    - Replace `123456789` with your Telegram User ID (comma-separated for multiple admins).
    - Replace `-100123456789` with your Telegram Group Chat ID.

---

## 3. Configuration

### Environment Variables (`.env`)
| Variable | Description |
| :--- | :--- |
| `BOT_TOKEN` | The API token provided by BotFather. |
| `ADMIN_IDS` | Comma-separated list of Telegram User IDs for admin access. |
| `GROUP_CHAT_ID` | The ID of the group chat where admin notifications will be sent. |

### Quiz Content (`data/quiz_config.json`)
The quiz logic is defined in `quiz_bot/data/quiz_config.json`. You can modify this file manually or upload a new version through the bot (admin feature).

**Complete Structure:**
```json
{
  "meta": {
    "title": "🧠 Тест на скрытый нейро-ресурс и выгорание",
    "description": "Оцените состояние вашей нервной системы"
  },
  "questions": [
    {
      "id": 1,
      "text": "🌅 Как вы обычно чувствуете себя утром?",
      "options": [
        {"text": "Полн(а) сил", "score": 10},
        {"text": "Нужно время", "score": 5},
        {"text": "Разбит(а)", "score": 0}
      ]
    }
  ],
  "results_logic": [
    {
      "min": 0,
      "max": 85,
      "category": "Критическое истощение",
      "video_id": "BAACAgQAAxkBAAMDaSCk...",
      "text": "⚠️ Ваш результат: «Зона риска»..."
    }
  ],
  "final_message": {
    "header": "🎉 Тест завершен!",
    "score_template": "🎯 Ваш результат: {score}",
    "category_template": "🏷 Категория: {category}",
    "cta_text": "Хотите узнать больше?",
    "cta_link": "https://example.com/course",
    "cta_button_text": "🚀 Купить курс"
  },
  "messages": {
    "progress_template": "📊 Вопрос {current} из {total}"
  }
}
```

**Required Fields:**
- `questions`: Array of question objects
- `results_logic`: Array of result categories with score ranges
- `final_message`: Templates for completion message and CTA
- `messages`: UI text templates

---

## 4. Usage Guide

### Starting the Bot
Run the bot from the project root:
```bash
python3 -m quiz_bot.main
```

### User Flow
1.  User sends `/start`.
2.  Bot welcomes the user and offers "Start Test".
3.  User answers questions by clicking inline buttons.
4.  Upon completion, the bot calculates the score and sends the result (text + video).
5.  Bot offers a call-to-action with a link button.

### Admin Features

#### 1. File ID Helper
To get the `file_id` for videos or photos to use in `quiz_config.json`:
1.  Ensure your User ID is in `ADMIN_IDS`.
2.  Send the media (photo, video, audio) to the bot.
3.  The bot will reply with the `file_id`.
4.  Copy this ID and paste it into the `video_id` field in `quiz_config.json`.

#### 2. Config Upload (NEW!)
Admins can update the quiz configuration without accessing the server:

**How to use:**
1.  Prepare a valid `quiz_config.json` file.
2.  Send it to the bot as a document (file name must be exactly `quiz_config.json`).
3.  The bot will:
    - ✅ Validate JSON format
    - ✅ Check required fields
    - ✅ Create a timestamped backup in `quiz_bot/data/backups/`
    - ✅ Replace the current config
    - ✅ Reload the config in memory
    - ✅ Confirm with details

**Validation:**
- JSON must be valid
- Required fields: `questions`, `results_logic`, `final_message`, `messages`
- Questions array must not be empty

**Error handling:**
- Invalid JSON → Detailed error message
- Missing fields → List of missing fields
- Invalid structure → Clear error description

**Backup:**
- Old config is automatically backed up to `quiz_bot/data/backups/quiz_config_YYYYMMDD_HHMMSS.json`
- Backups are preserved even if new upload fails

#### 3. User Activity Tracking & Notifications (NEW!)
The bot tracks user activity in real-time and sends **Live Status Messages** to the configured `GROUP_CHAT_ID`.

**How it works:**
- **Live Updates**: Instead of spamming the chat with a new message for every answer, the bot sends **one message per user session** and edits it as the user progresses.
- **Events Tracked**:
    - **Test Start**: Initial message created.
    - **Progress**: Message updated with current question and score.
    - **Completion**: Message updated with final result and category.
    - **CTA Click**: Message updated if the user clicks the "Buy Course" button (conversion tracking).

**Setup:**
1.  Add the bot to your admin group chat.
2.  Get the Group Chat ID (e.g., using `@RawDataBot` or similar).
3.  Set `GROUP_CHAT_ID` in your `.env` file.

---

## 5. Technical Details

### Project Structure
```text
quiz_bot/
├── .env                     # Configuration
├── main.py                  # Entry point
├── database/                # Database layer
│   ├── db.py                # Connection & Schema
│   └── queries.py           # CRUD functions
├── handlers/                # Bot logic
│   ├── common.py            # /start handler
│   ├── quiz_flow.py         # Quiz FSM & Logic
│   └── admin.py             # Admin tools (File ID + Config Upload)
├── key_boards/              # UI Builders
│   └── builders.py          # Inline keyboards
├── utils/                   # Utilities
│   ├── content_loader.py    # Config loader with reload support
│   └── notifications.py     # Admin notification system (Live Messages)
└── data/
    ├── quiz_config.json     # Active configuration
    └── backups/             # Config backups (auto-created)
```

### Database Schema
-   **`users`**: Stores user info (`telegram_id`, `username`, `start_param`,  `joined_at`).
-   **`test_results`**: Stores quiz outcomes (`user_id`, `total_score`, `result_category`, `completed_at`).

### Dependencies
-   `aiogram`: Asynchronous framework for Telegram Bot API.
-   `aiosqlite`: Asynchronous SQLite driver.
-   `python-dotenv`: Loads environment variables.   

### Configuration System
The bot uses a dynamic configuration system:
- Config is loaded once at startup and cached in memory
- `reload_questions()` function updates the cache
- All quiz handlers use `get_questions()` for dynamic access
- Admin config upload triggers automatic reload
- No bot restart required for config changes

