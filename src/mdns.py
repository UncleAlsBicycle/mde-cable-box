"""Answers "where is cablebox.local?" on the home network (multicast DNS), so nobody has to type numbers."""
import socket
import struct
import threading
import time

GROUP, PORT = "224.0.0.251", 5353


def _name(host):
    return b"".join(bytes([len(p)]) + p.encode() for p in host.split(".")) + b"\0"


def _questions(data):
    """[(name, type)] asked in a query, or [] for anything else."""
    _, flags, count = struct.unpack("!3H", data[:6])
    if flags & 0x8000:
        return []
    out, at = [], 12
    for _ in range(min(count, 20)):
        labels, back = [], None
        for _ in range(40):
            size = data[at]
            if size >= 0xC0:                      # pointer to an earlier name
                back = back or at + 2
                at = (size & 0x3F) << 8 | data[at + 1]
            elif size:
                labels.append(data[at + 1:at + 1 + size])
                at += 1 + size
            else:
                at += 1
                break
        at = back or at
        out.append((b".".join(labels).lower().decode("ascii", "replace"), struct.unpack("!H", data[at:at + 2])[0]))
        at += 4
    return out


def _answer(host, ip, query=None):
    """The address record. A plain DNS client (query given) gets its question and id echoed back."""
    head = struct.pack("!6H", query or 0, 0x8400, 1 if query is not None else 0, 1, 0, 0)
    ask = _name(host) + struct.pack("!2H", 1, 1) if query is not None else b""
    cls, ttl = (1, 10) if query is not None else (0x8001, 120)
    return head + ask + _name(host) + struct.pack("!2HIH", 1, cls, ttl, 4) + socket.inet_aton(ip)


def serve(host, get_ip):
    """Start answering in the background. Raises OSError if the network won't allow it."""
    ip = get_ip()
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("", PORT))
    s.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, socket.inet_aton(GROUP) + socket.inet_aton(ip))
    s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_IF, socket.inet_aton(ip))
    s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 255)

    def loop():
        for _ in range(2):
            try:
                s.sendto(_answer(host, ip), (GROUP, PORT))
            except OSError:
                pass
            time.sleep(1)
        while True:
            try:
                data, who = s.recvfrom(9000)
                if any(n == host and t in (1, 28, 255) for n, t in _questions(data)):
                    if who[1] == PORT:
                        s.sendto(_answer(host, get_ip()), (GROUP, PORT))
                    else:
                        s.sendto(_answer(host, get_ip(), struct.unpack("!H", data[:2])[0]), who)
            except (OSError, IndexError, struct.error):
                time.sleep(0.05)                  # malformed packet or a network blip
    threading.Thread(target=loop, daemon=True).start()
