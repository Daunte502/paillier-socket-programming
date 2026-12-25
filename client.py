"""TCP client for the classroom Paillier addition protocol (Python 3.12)."""
import argparse
import math
import secrets
import socket

from NumTheory import NumTheory


def prime(value):
    return value >= 2 and NumTheory.IsPrime(value)


def read_prime(prompt, lower, upper):
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            print('Enter a whole number.')
            continue
        if lower <= value <= upper and prime(value):
            return value
        print(f'Enter a prime between {lower} and {upper} (inclusive).')


def read_plaintext(prompt, n):
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            print('Enter a whole number.')
            continue
        if 0 <= value < n:
            return value
        print(f'Enter a value from 0 through {n - 1}.')


def encrypt(m, n, g):
    # A fresh secret coprime is needed for every ciphertext.
    while True:
        r = secrets.randbelow(n - 1) + 1
        if NumTheory.gcd_iter(r, n) == 1:
            break
    return (pow(g, m, n * n) * pow(r, n, n * n)) % (n * n)


def exchange(writer, reader, outgoing, expected):
    print(f'Sending: {outgoing}')
    writer.write(outgoing + '\n')
    writer.flush()
    response = reader.readline()
    if not response:
        raise ConnectionError('Server closed the connection')
    response = response.strip()
    print(f'Received: {response}')
    if not response.startswith(expected):
        raise ValueError(f'Expected {expected!r}, received {response!r}')
    return response


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('host')
    parser.add_argument('port', type=int)
    args = parser.parse_args()
    print('Client of Daunté Samuels', flush=True)
    p = read_prime('Enter a prime between 211 and 281: ', 211, 281)
    q = read_prime('Enter a prime between 229 and 307: ', 229, 307)
    while p == q:
        print('Use two different primes.')
        q = read_prime('Enter a different prime between 229 and 307: ', 229, 307)
    n, g = p * q, p * q + 1
    lam = math.lcm(p - 1, q - 1)
    mu = pow(lam, -1, n)
    m1 = read_plaintext('Enter first integer (m1): ', n)
    m2 = read_plaintext('Enter second integer (m2): ', n)
    print(f'Public key: n={n}, g={g}')
    try:
        with socket.create_connection((args.host, args.port), timeout=15) as sock:
            sock.settimeout(15)
            with sock.makefile('r', encoding='utf-8', newline='\n') as reader, sock.makefile('w', encoding='utf-8', newline='\n') as writer:
                exchange(writer, reader, '100 Hello', '101 Hello')
                exchange(writer, reader, f'110 Key Setup {n} {g}', '111 Key Ack')
                exchange(writer, reader, f'120 Cipher {encrypt(m1, n, g)}', '121 Cipher Ack')
                response = exchange(writer, reader, f'122 Cipher {encrypt(m2, n, g)}', '125 HProduct ')
                parts = response.split()
                if len(parts) != 3:
                    raise ValueError('Invalid result format')
                result = int(parts[2])
                if not 0 <= result < n * n:
                    raise ValueError('Ciphertext out of range')
                decrypted = (((pow(result, lam, n * n) - 1) // n) * mu) % n
                expected = (m1 + m2) % n
                print(f'Decrypted sum: {decrypted}; expected (mod n): {expected}')
                status = '200 OK' if decrypted == expected else '400 Error'
                print(f'Sending: {status}')
                writer.write(status + '\n')
                writer.flush()
                print('Socket closed')
    except (OSError, ValueError, ConnectionError) as exc:
        parser.exit(1, f'Client error: {exc}\n')


if __name__ == '__main__':
    main()
