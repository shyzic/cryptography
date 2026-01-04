# Secure Blockchain Messaging

Безопасный мессенджер на блокчейне с end-to-end шифрованием.

## Что это делает

- Отправка зашифрованных сообщений через Ethereum блокчейн
- Только получатель может прочитать сообщение
- Проверка отправителя через криптографическую подпись

## Технологии

- **Шифрование**: ECIES (Elliptic Curve Integrated Encryption Scheme)
- **Подпись**: ECDSA (Elliptic Curve Digital Signature Algorithm)
- **Блокчейн**: Ethereum Sepolia testnet
- **Кривая**: secp256k1

## Как работает

### Отправка (Алиса → Боб)

1. Алиса шифрует сообщение публичным ключом Боба
2. Алиса подписывает сообщение своим приватным ключом
3. Система отправляет зашифрованное сообщение в блокчейн
4. Сообщение хранится в поле data транзакции

### Получение (Боб)

1. Боб читает транзакции из блокчейна
2. Боб расшифровывает сообщение своим приватным ключом
3. Боб проверяет подпись публичным ключом Алисы
4. Если подпись валидна - сообщение точно от Алисы

## Установка
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

*Windows: `venv\Scripts\activate`*

## Настройка

Создайте файл `.env`:
```env
SEPOLIA_RPC_URL=https://eth-sepolia.g.alchemy.com/v2/YOUR_API_KEY
PRIVATE_KEY=your_key
CHAIN_ID=11155111
```

**Получите RPC URL:**
- Alchemy: https://www.alchemy.com/
- Infura: https://infura.io/

## Быстрый старт
```bash
# 1. Регистрация пользователей
python main.py register alice
python main.py register bob

# 2. Получите тестовые ETH для alice
# Используйте адрес из регистрации

# 3. Отправка сообщения
python main.py send --from alice --to bob --message "Привет!"

# 4. Получение сообщений
python main.py receive bob
```

## Получение тестовых ETH

**Быстрые фаусеты:**
- https://sepoliafaucet.com/
- https://www.alchemy.com/faucets/ethereum-sepolia

**Через майнинг (больше ETH):**
- https://sepolia-faucet.pk910.de/

## Команды
```bash
# Регистрация
python main.py register <имя>

# Отправка
python main.py send --from <отправитель> --to <получатель> --message "текст"

# Получение
python main.py receive <имя>

# Проверка
python main.py verify <transaction_hash>

# Список пользователей
python main.py list
```

## Пример
```bash
$ python main.py register alice
User registered!
Address: 0xcDAb05C782458cC89C39AADB882cc67bbAa60065

$ python main.py register bob
User registered!
Address: 0x87997583E2938db13391F37E1573842360378533

$ python main.py send --from alice --to bob --message "Привет Боб!"
Encrypting message...
Signing message...
Transaction sent!
TX Hash: 0x710e84e0f5fbcd87dc7600c550025fe6060129f5617be7d75d1b09954e36eb0d

$ python main.py receive bob
Message #1
From: alice
Message: "Привет Боб!"
Signature is VALID (confirmed from alice)
```

## Архитектура

**Файлы:**
- `src/crypto.py` - Шифрование и подписи (ECIES + ECDSA)
- `src/blockchain.py` - Работа с Ethereum (Web3)
- `src/message.py` - Структура сообщения
- `src/storage.py` - Хранилище пользователей (JSON)
- `src/cache.py` - Кеш для быстрого поиска
- `src/cli.py` - Командный интерфейс

**Хранение:**
- Ключи: `data/users.json`
- Кеш: `data/message_cache.json`
- Сообщения: Ethereum blockchain

## Производительность

- **Первое сканирование**: 30-60 секунд (последние 400 блоков)
- **Последующие**: Мгновенно (кеш)

Кеш сохраняет TX hash и номер блока. При повторном сканировании проверяются только новые блоки.

## Безопасность

- Приватные ключи хранятся локально
- Сообщения шифруются до отправки
- Только получатель может расшифровать
- Подписи предотвращают подделку

## Технические решения

**ECIES (шифрование):**
- Гибридное шифрование
- Стандарт для эллиптических кривых
- Используется в blockchain проектах

**ECDSA (подпись):**
- Стандарт Ethereum
- Совместимо с кошельками
- Проверенная безопасность

**secp256k1 (кривая):**
- Используется в Bitcoin и Ethereum
- Хорошо протестирована
- Доступны качественные библиотеки

**Transaction data (хранилище):**
- Простой подход
- Не нужны смарт-контракты
- Низкая стоимость

## Лицензия

MIT