import hmac
import hashlib
import time
import sys
from urllib.parse import urlparse


def generate_hmac(message, secret):
    return hmac.new(secret.encode(), message.encode(), hashlib.sha256).hexdigest()


def main():
    if len(sys.argv) < 2:
        print("Error: Missing argument")
        print("Usage: python script.py https://domain.net/test.mp4")
        sys.exit(1)
    url = sys.argv[1]
    parsed_url = urlparse(url)
    if not parsed_url.scheme or not parsed_url.netloc:
        print("Invalid URL")
        sys.exit(1)

    if parsed_url.netloc.startswith("prod-assets") or parsed_url.netloc.startswith("r2-upload"):
        secret_key = '89cfdae318bbd6dfe5c5fd816739c7c6851024919961f900dd24a88c364774f5'
    elif parsed_url.netloc.startswith("dev-assets"):
        secret_key = 'ldshgmnsjcxordfdjncxmheadscxqfdhjdfldlflsdsdkqaj'

    timestamp = str(int(time.time()) + 60 * 60)
    method = 'GET'  # HTTP method

    path = parsed_url.path
    path = path.replace("%2F", "/")
    if path.endswith(".m3u8") or path.endswith(".m4s") or path.endswith(".ts"): #or re.search(r'init_\d+\.mp4$', path):
        path = path[:path.rfind('/')]
    if path.endswith(".srt"):
        last_index = path.rfind('/')
        second_last_index = path.rfind('/', 0, last_index)
        path = path[:second_last_index]

    url = url.replace("%2F", "/")

    message = f"{timestamp}:{method}:{path}"
    signature = generate_hmac(message, secret_key)
    print(url + '?expires=' + timestamp + '&signature=' + signature)


if __name__ == '__main__':
    main()
