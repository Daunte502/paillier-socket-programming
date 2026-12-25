SOCKET PROGRAMMING — Daunté Samuels
Keep client.py, server.py and NumTheory.py together in the same folder.
Requires Python 3.12 (also uses standard-library features available in recent Python 3 versions).

In terminal 1: python server.py 52087
In terminal 2: python client.py 127.0.0.1 52087
Sample inputs: 211, 229, 40, 62. Server runs one client session and exits.
Run from the folder containing the two scripts. For separate computers, substitute the server's reachable IPv4 address for 127.0.0.1 and allow inbound TCP port 52087.

Protocol uses newline-delimited UTF-8 text; one persistent TCP connection carries every message. The key setup is "110 Key Setup n g", and the product is "125 HProduct result". The provided starter server incorrectly parses these messages as 3 and 2 tokens respectively; these implementations use the full named format. Discuss format with classmates before testing interoperability.

The included local_test_*.txt files are genuine console output from an automated local run; actual terminal screenshots and classmate output must be collected by you.
