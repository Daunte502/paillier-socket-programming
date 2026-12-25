"""TCP server computing a product of two encrypted numbers (Python 3.12)."""
import argparse
import socket


def receive(reader, prefix):
    message = reader.readline()
    if not message:
        raise ConnectionError('Client disconnected while waiting for ' + prefix)
    message = message.strip()
    print(f'Received: {message}', flush=True)
    if not message.startswith(prefix):
        raise ValueError(f'Expected {prefix!r}, got {message!r}')
    return message


def send(writer, message):
    print(f'Sending: {message}', flush=True)
    writer.write(message + '\n')
    writer.flush()


def process(conn):
    conn.settimeout(15)
    with conn.makefile('r', encoding='utf-8', newline='\n') as reader, conn.makefile('w', encoding='utf-8', newline='\n') as writer:
        if receive(reader, '100 Hello') != '100 Hello':
            raise ValueError('Malformed hello')
        send(writer, '101 Hello')
        parts = receive(reader, '110 Key Setup ').split()
        if len(parts) != 5 or parts[:3] != ['110', 'Key', 'Setup']:
            raise ValueError('Malformed key setup')
        n, g = map(int, parts[3:])
        if n <= 1 or g != n + 1:
            raise ValueError('Invalid public key')
        send(writer, '111 Key Ack')
        parts = receive(reader, '120 Cipher ').split()
        if len(parts) != 3 or parts[:2] != ['120', 'Cipher']:
            raise ValueError('Malformed first ciphertext')
        c1 = int(parts[2])
        if not 0 <= c1 < n * n:
            raise ValueError('First ciphertext out of range')
        send(writer, '121 Cipher Ack')
        parts = receive(reader, '122 Cipher ').split()
        if len(parts) != 3 or parts[:2] != ['122', 'Cipher']:
            raise ValueError('Malformed second ciphertext')
        c2 = int(parts[2])
        if not 0 <= c2 < n * n:
            raise ValueError('Second ciphertext out of range')
        result = (c1 * c2) % (n * n)
        print(f'Computed (c1 * c2) mod n² = {result}', flush=True)
        send(writer, f'125 HProduct {result}')
        status = receive(reader, '')
        if status not in ('200 OK', '400 Error'):
            raise ValueError('Invalid client status')
        print('Client verification: ' + status, flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('port', type=int)
    args = parser.parse_args()
    print('Server of Daunté Samuels', flush=True)
    if not 1023 < args.port <= 65535:
        parser.error('port must be between 1024 and 65535')
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            listener.bind(('', args.port))
            listener.listen(1)
            print(f'Server listening on port {args.port}', flush=True)
            with listener.accept()[0] as conn:
                print('Client connected', flush=True)
                process(conn)
                print('Sockets closed', flush=True)
    except (OSError, ValueError, ConnectionError) as exc:
        parser.exit(1, f'Server error: {exc}\n')


if __name__ == '__main__':
    main()
