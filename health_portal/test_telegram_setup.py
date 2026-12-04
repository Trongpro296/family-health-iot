import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock

from dotenv import dotenv_values
from setup_telegram import configure, verify_bot, TelegramSetupError

TOKEN = '123456789:' + 'a' * 35


def opener_for(username='antam_family_bot'):
    response = Mock()
    response.read.return_value = json.dumps({'ok': True, 'result': {
        'username': username, 'is_bot': True,
    }}).encode()
    response.__enter__ = Mock(return_value=response)
    response.__exit__ = Mock(return_value=False)
    opener = Mock()
    opener.open.return_value = response
    return opener


class TelegramSetupTests(unittest.TestCase):
    def test_correct_bot_saves_only_telegram_settings_and_does_not_send(self):
        with tempfile.TemporaryDirectory() as temp:
            env = Path(temp) / '.env'
            env.write_text('MONGO_DB=antam_home\nMQTT_USER=existing\n', encoding='utf-8')
            opener = opener_for()
            with redirect_stdout(io.StringIO()) as output:
                configure(TOKEN, env_path=env, opener=opener)
            values = dotenv_values(env)
            self.assertEqual(values['MONGO_DB'], 'antam_home')
            self.assertEqual(values['MQTT_USER'], 'existing')
            self.assertEqual(values['TELEGRAM_BOT_TOKEN'], TOKEN)
            self.assertEqual(values['TELEGRAM_REMINDERS_ENABLED'], 'false')
            self.assertNotIn(TOKEN, output.getvalue())
            self.assertEqual(opener.open.call_count, 1)
            self.assertTrue(opener.open.call_args.args[0].full_url.endswith('/getMe'))

    def test_wrong_bot_does_not_modify_file(self):
        with tempfile.TemporaryDirectory() as temp:
            env = Path(temp) / '.env'
            env.write_text('MONGO_DB=antam_home\n', encoding='utf-8')
            original = env.read_bytes()
            with self.assertRaises(TelegramSetupError):
                configure(TOKEN, env_path=env, opener=opener_for('another_bot'))
            self.assertEqual(env.read_bytes(), original)

    def test_network_error_never_exposes_token(self):
        opener = Mock()
        opener.open.side_effect = RuntimeError('https://api.telegram.org/bot' + TOKEN)
        with self.assertRaises(TelegramSetupError) as error:
            verify_bot(TOKEN, opener=opener)
        self.assertNotIn(TOKEN, str(error.exception))

    def test_invalid_token_never_calls_network(self):
        opener = Mock()
        with self.assertRaises(TelegramSetupError):
            verify_bot('bad token', opener=opener)
        opener.open.assert_not_called()


if __name__ == '__main__':
    unittest.main()
