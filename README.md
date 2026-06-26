# 🌐 Internet Speed Meter

CLI-скрипт для замера скорости интернета. Отправляет **N последовательных HTTP-запросов** на указанный адрес, скачивает тело ответа полностью и выводит:

- время каждого запроса, объём скачанного, скорость (MB/s и Mbit/s)
- итог: среднее время, суммарный объём, средняя скорость, стандартное отклонение

---

## Требования

- Python 3.8+
- pip

---

## Установка

```bash
git clone https://github.com/A3rtdha/speed-meter.git
cd speed-meter
pip install -r requirements.txt
```

---

## Использование

### Базовый запуск (дефолтный URL — Cloudflare 10 MB, есть Russian PoPs)

```bash
python speed_meter.py
```

### Свой URL

```bash
python speed_meter.py https://example.com/bigfile.bin
```

### Менять количество запросов (по умолчанию 10)

```bash
python speed_meter.py https://speed.cloudflare.com/__down?bytes=10485760 -n 5
```

### Таймаут на один запрос (по умолчанию 60 сек)

```bash
python speed_meter.py --timeout 30
```

### Все опции

```
usage: speed_meter.py [-h] [-n N] [--timeout TIMEOUT] [url]

positional arguments:
  url                   URL для скачивания (default: Cloudflare 10 MB)

options:
  -h, --help            показать справку
  -n N, --num-requests N
                        число последовательных запросов (default: 10)
  --timeout TIMEOUT     таймаут одного запроса в секундах (default: 60)
```

---

## Рекомендации для RU GEO

| URL | Провайдер | Размер |
|-----|-----------|--------|
| `https://speed.cloudflare.com/__down?bytes=10485760` | Cloudflare (Москва/СПб PoP) | 10 MB |
| `http://speedtest.selectel.ru/10MB` | Selectel, Москва | 10 MB |
| `http://speedtest.selectel.ru/100MB` | Selectel, Москва | 100 MB |

> **Совет:** для «честного» теста российской последней мили используйте `speedtest.selectel.ru` — это российский CDN без зарубежных транзитов.

---

## Пример вывода

```
🌐  Internet Speed Meter
────────────────────────────────────────────────────────────
  URL      : https://speed.cloudflare.com/__down?bytes=10485760
  Requests : 10
  Timeout  : 60 s per request
────────────────────────────────────────────────────────────
    #      Time        Size   Speed
────────────────────────────────────────────────────────────
    1.   0.812s    10.49 MB    12.92 MB/s  (103.3 Mbit/s)
    2.   0.798s    10.49 MB    13.14 MB/s  (105.1 Mbit/s)
    3.   0.834s    10.49 MB    12.57 MB/s  (100.6 Mbit/s)
   ...
   10.   0.801s    10.49 MB    13.09 MB/s  (104.7 Mbit/s)
────────────────────────────────────────────────────────────
  Successful / Total  : 10 / 10
  Total data received : 104.86 MB
  Avg request time    : 0.814 s
  Avg download speed  : 12.97 MB/s  (103.8 Mbit/s)
  StdDev (time)       : 0.021 s
────────────────────────────────────────────────────────────
```

---

## Как работает скрипт

1. Принимает URL через аргумент командной строки (или использует дефолтный).
2. К каждому запросу добавляет уникальный cache-buster параметр (`?_cb=<uuid>`) — чтобы CDN/прокси не отдавал закешированный ответ.
3. Скачивает тело ответа чанками по 64 KB, считая байты.
4. Фиксирует время через `time.perf_counter()` — монотонные часы с наивысшей доступной точностью.
5. После N запросов печатает агрегированную статистику.

---

## Лицензия

MIT
