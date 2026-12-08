"""Minimal ZeroMQ request/reply example.

Run both ends in one process (smoke test):
    python hello_reqrep.py

Or run each end in its own terminal:
    python hello_reqrep.py server
    python hello_reqrep.py client
"""

import sys
import threading

import zmq

ENDPOINT = "tcp://127.0.0.1:5555"
COUNT = 5


def server(ctx: zmq.Context, count: int = COUNT) -> None:
    sock = ctx.socket(zmq.REP)
    sock.bind(ENDPOINT)
    try:
        for _ in range(count):
            msg = sock.recv_string()
            print(f"[server] got  {msg!r}")
            sock.send_string(f"world #{msg.split('#')[1]}")
    finally:
        sock.close()


def client(ctx: zmq.Context, count: int = COUNT) -> None:
    sock = ctx.socket(zmq.REQ)
    sock.setsockopt(zmq.RCVTIMEO, 3000)  # fail instead of hanging if no server
    sock.setsockopt(zmq.LINGER, 0)
    sock.connect(ENDPOINT)
    try:
        for i in range(count):
            sock.send_string(f"hello #{i}")
            reply = sock.recv_string()
            print(f"[client] got  {reply!r}")
    finally:
        sock.close()


def main() -> int:
    role = sys.argv[1] if len(sys.argv) > 1 else "both"
    ctx = zmq.Context()
    try:
        if role == "server":
            server(ctx, count=10**9)  # serve until Ctrl-C
        elif role == "client":
            client(ctx)
        elif role == "both":
            t = threading.Thread(target=server, args=(ctx,), daemon=True)
            t.start()
            client(ctx)
            t.join(timeout=3)
            print(f"OK: {COUNT} round trips over {ENDPOINT} "
                  f"(pyzmq {zmq.pyzmq_version()}, libzmq {zmq.zmq_version()})")
        else:
            print(__doc__)
            return 2
    except zmq.Again:
        print("timed out waiting for a reply; is the server running?")
        return 1
    except KeyboardInterrupt:
        pass
    finally:
        ctx.destroy(linger=0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
