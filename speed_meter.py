import argparse
import statistics
import sys
import time
import uuid

try:
    import requests
except ImportError:
    sys.exit("❌  'requests' not found. Run: pip install requests")


# По умолчанию используется speed-test Selectel (российский дата-центр, Москва) — оптимально для пользователей из России без зарубежного трафика.
# Альтернатива — Cloudflare (есть точки присутствия в Москве и СПб):
#   https://speed.cloudflare.com/__down?bytes=10485760
DEFAULT_URL = "http://speedtest.selectel.ru/10MB"
DEFAULT_N = 10
TIMEOUT = 60  # seconds per request
CHUNK = 65_536  # 64 KB read chunks

#core

def download(session: requests.Session, url: str, timeout: int) -> tuple[float, int]:
    """
    Download *url* fully and return (elapsed_seconds, bytes_received).
    Adds a random query param to bust CDN/proxy caches between runs.
    """
    bust = f"{'&' if '?' in url else '?'}_cb={uuid.uuid4().hex}"
    t0 = time.perf_counter()
    with session.get(url + bust, timeout=timeout, stream=True) as resp:
        resp.raise_for_status()
        total = 0
        for chunk in resp.iter_content(chunk_size=CHUNK):
            total += len(chunk)
    return time.perf_counter() - t0, total


#formatting

def fmt_speed(bps: float) -> str:
    mbs = bps / 1_000_000
    return f"{mbs:7.2f} MB/s  ({mbs * 8:.1f} Mbit/s)"


def fmt_size(b: int) -> str:
    return f"{b / 1_000_000:.2f} MB"


#main

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Measure internet download speed via sequential HTTP requests.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python speed_meter.py
  python speed_meter.py https://speed.cloudflare.com/__down?bytes=10485760
  python speed_meter.py http://speedtest.selectel.ru/10MB -n 5
""",
    )
    parser.add_argument(
        "url",
        nargs="?",
        default=DEFAULT_URL,
        help=f"URL to download (default: Cloudflare 10 MB, RU PoPs available)",
    )
    parser.add_argument(
        "-n",
        "--num-requests",
        type=int,
        default=DEFAULT_N,
        metavar="N",
        help=f"number of sequential requests (default: {DEFAULT_N})",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=TIMEOUT,
        help=f"per-request timeout in seconds (default: {TIMEOUT})",
    )
    args = parser.parse_args()

    sep = "─" * 60
    print(f"\n🌐  Internet Speed Meter")
    print(sep)
    print(f"  URL      : {args.url}")
    print(f"  Requests : {args.num_requests}")
    print(f"  Timeout  : {args.timeout} s per request")
    print(sep)
    print(f"  {'#':>3}   {'Time':>8}   {'Size':>9}   Speed")
    print(sep)

    times: list[float] = []
    total_bytes = 0
    errors = 0

    with requests.Session() as session:
        session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0 Safari/537.36"
            ),
            # Требуется для тестового сайта Cloudflare; вредно в других случаях
            "Referer": "https://speed.cloudflare.com/",
            "Accept": "*/*",
        })

        for i in range(1, args.num_requests + 1):
            try:
                elapsed, size = download(session, args.url, args.timeout)
                times.append(elapsed)
                total_bytes += size
                speed_bps = size / elapsed
                print(
                    f"  {i:>3}.  {elapsed:>7.3f}s"
                    f"   {fmt_size(size):>9}"
                    f"   {fmt_speed(speed_bps)}"
                )
            except requests.exceptions.Timeout:
                errors += 1
                print(f"  {i:>3}.  TIMEOUT  (>{args.timeout}s)")
            except requests.exceptions.RequestException as exc:
                errors += 1
                print(f"  {i:>3}.  ERROR    {exc}")

    #summary
    print(sep)
    ok = len(times)
    if ok == 0:
        print("❌  All requests failed — check the URL and your connection.")
        sys.exit(1)

    avg_time  = statistics.mean(times)
    avg_speed = total_bytes / sum(times)          # байты / общее время скачивания
    min_speed = min(s / t for s, t in zip([total_bytes] * ok, times)) if ok > 1 else avg_speed

    print(f"  Successful / Total  : {ok} / {args.num_requests}")
    print(f"  Total data received : {fmt_size(total_bytes)}")
    print(f"  Avg request time    : {avg_time:.3f} s")
    print(f"  Avg download speed  : {fmt_speed(avg_speed)}")
    if ok > 1:
        print(f"  StdDev (time)       : {statistics.stdev(times):.3f} s")
    print(sep + "\n")


if __name__ == "__main__":
    main()
