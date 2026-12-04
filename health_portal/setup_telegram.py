"""Locally configure an existing Telegram bot. Never sends messages or starts jobs."""
import getpass
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

from dotenv import set_key

EXPECTED_USERNAME = 'antam_family_bot'
ENV_PATH = Path(__file__).resolve().parent / '.env'


class TelegramSetupError(Exception):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def verify_bot(token, *, opener=None, return_identity=False):
    if not isinstance(token, str) or not re.fullmatch(r'\d{5,20}:[A-Za-z0-9_-]{20,200}', token):
        raise TelegramSetupError('Token không đúng định dạng. Chưa lưu cấu hình.')
    opener = opener or urllib.request.build_opener(NoRedirect())
    request = urllib.request.Request(
        f'https://api.telegram.org/bot{token}/getMe', data=b'', method='POST',
    )
    try:
        with opener.open(request, timeout=15) as response:
            data = json.loads(response.read(65536))
    except urllib.error.HTTPError as exc:
        message = ('Token bị từ chối. Kiểm tra lại token từ BotFather.'
                   if exc.code in (401, 404) else 'Telegram chưa phản hồi hợp lệ. Hãy thử lại.')
        raise TelegramSetupError(message) from None
    except Exception:
        # Exception strings can contain the token-bearing URL. Never display them.
        raise TelegramSetupError('Chưa kết nối được Telegram. Kiểm tra Internet và thử lại.') from None
    bot = data.get('result') if isinstance(data, dict) else None
    if not isinstance(data, dict) or data.get('ok') is not True or not isinstance(bot, dict) or bot.get('is_bot') is not True:
        raise TelegramSetupError('Telegram không trả về thông tin bot hợp lệ.')
    if str(bot.get('username', '')).lower() != EXPECTED_USERNAME:
        raise TelegramSetupError('Token không thuộc bot @antam_family_bot. Chưa lưu cấu hình.')
    return bot if return_identity else EXPECTED_USERNAME


def configure(token, *, env_path=ENV_PATH, opener=None):
    if not env_path.is_file():
        raise TelegramSetupError('Không tìm thấy health_portal/.env. Chưa lưu cấu hình.')
    bot = verify_bot(token, opener=opener, return_identity=True)
    username = EXPECTED_USERNAME
    set_key(str(env_path), 'TELEGRAM_BOT_TOKEN', token, quote_mode='always')
    set_key(str(env_path), 'TELEGRAM_BOT_USERNAME', username, quote_mode='always')
    if type(bot.get('id')) is int:
        set_key(str(env_path), 'TELEGRAM_BOT_ID', str(bot['id']), quote_mode='never')
    # No scheduling until recipient linking and explicit confirmation exist.
    set_key(str(env_path), 'TELEGRAM_REMINDERS_ENABLED', 'false', quote_mode='never')
    return username


def main():
    print('Kết nối bot @antam_family_bot với An Tâm.')
    print('Chỉ kiểm tra bot và lưu token vào health_portal/.env; chưa gửi thông báo.')
    if not sys.stdin.isatty():
        print('Hãy mở setup_telegram.bat trực tiếp để nhập token kín.')
        return 1
    try:
        token = getpass.getpass('Dán token từ BotFather (không hiện ký tự), rồi Enter: ').strip()
        configure(token)
    except (KeyboardInterrupt, EOFError):
        print('\nĐã hủy.')
        return 1
    except TelegramSetupError as exc:
        print(str(exc))
        return 1
    except Exception:
        print('Chưa lưu được cấu hình. Không có token nào được in ra.')
        return 1
    print('Đã xác minh đúng bot @antam_family_bot và lưu cấu hình.')
    print('Mở https://t.me/antam_family_bot và bấm Start.')
    print('Chưa bật lịch gửi; bước tiếp theo là liên kết và xác nhận từng người nhận.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
