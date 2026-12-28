#!/usr/bin/env python3
"""Event Horizon Contract 2 TCP exchange server (line-delimited JSON)."""

import argparse
import json
import socketserver
import threading
from collections import defaultdict
from dataclasses import dataclass

MAX_LINE = 4096


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


@dataclass(eq=False)
class Client:
    connection: object
    used_client_ids: set


@dataclass
class Order:
    order_id: int
    owner: Client
    client_id: str
    side: str
    order_type: str
    price: int | None
    remaining: int
    status: str = "open"


class MatchingEngine:
    def __init__(self):
        self.lock = threading.RLock()
        self.clients = set()
        self.orders = {}
        self.next_order_id = 1
        self.next_trade_id = 1
        self.seq = 0
        self.tick = 1
        self.last_trade = None

    @staticmethod
    def encode(message):
        return (json.dumps(message, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")

    def send(self, client, message):
        try:
            client.connection.sendall(self.encode(message))
        except OSError:
            pass

    def book_update(self):
        levels = {"buy": defaultdict(int), "sell": defaultdict(int)}
        for order in self.orders.values():
            if order.status == "open" and order.remaining > 0 and order.order_type == "limit":
                levels[order.side][order.price] += order.remaining
        bids = [[price, levels["buy"][price]] for price in sorted(levels["buy"], reverse=True)[:5]]
        asks = [[price, levels["sell"][price]] for price in sorted(levels["sell"])[:5]]
        return {"type": "book_update", "seq": self.seq, "bids": bids, "asks": asks, "last_trade": self.last_trade}

    def broadcast(self, message):
        for client in tuple(self.clients):
            self.send(client, message)

    def finish_message(self, sender, answer=None, fills=(), cancelled=None, reset=False):
        if reset:
            self.broadcast(self.book_update())
            return
        if answer is not None:
            self.send(sender, answer)
        for recipient, fill in fills:
            self.send(recipient, fill)
        if cancelled is not None:
            self.send(sender, cancelled)
        self.seq += 1
        self.broadcast(self.book_update())

    def reset(self, tick):
        self.orders.clear()
        self.next_order_id = 1
        self.next_trade_id = 1
        self.last_trade = None
        self.seq = 0
        self.tick = tick
        for client in self.clients:
            client.used_client_ids.clear()

    def reject(self, kind, client_id=None, order_id=None, reason=None):
        response = {"type": "ack", "for": kind, "status": "rejected", "reason": reason}
        if client_id is not None:
            response["client_id"] = client_id
        if order_id is not None:
            response["order_id"] = order_id
        return response

    def process(self, client, raw, oversized=False):
        with self.lock:
            try:
                message = None if oversized else json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, ValueError, RecursionError):
                message = None
            kind = message.get("type") if isinstance(message, dict) else None
            if not isinstance(kind, str) or kind not in {"new_order", "cancel", "reset"}:
                self.finish_message(client, {"type": "error", "reason": "malformed"})
                return
            if kind == "reset":
                tick = message.get("tick", self.tick)
                if not is_int(tick) or tick not in (1, 5, 10):
                    self.finish_message(client, {"type": "error", "reason": "malformed"})
                    return
                self.reset(tick)
                self.finish_message(client, reset=True)
                return

            if kind == "new_order":
                client_id = message.get("client_id")
                order_type = message.get("order_type", "limit")
                if not isinstance(client_id, str) or not 1 <= len(client_id) <= 32 or order_type not in ("limit", "market"):
                    self.finish_message(client, {"type": "error", "reason": "malformed"})
                    return
                duplicate = client_id in client.used_client_ids
                client.used_client_ids.add(client_id)
                side = message.get("side")
                qty = message.get("qty")
                price = message.get("price")
                reason = None
                if side not in ("buy", "sell"):
                    reason = "bad_side"
                elif not is_int(qty) or qty < 1:
                    reason = "bad_qty"
                elif order_type == "limit" and (not is_int(price) or price <= 0):
                    reason = "bad_price"
                elif order_type == "limit" and price % self.tick != 0:
                    reason = "off_tick"
                elif duplicate:
                    reason = "duplicate_client_id"
                if reason:
                    self.finish_message(client, self.reject("new_order", client_id=client_id, reason=reason))
                    return

                incoming = Order(self.next_order_id, client, client_id, side, order_type,
                                 price if order_type == "limit" else None, qty)
                self.next_order_id += 1
                self.orders[incoming.order_id] = incoming
                ack = {"type": "ack", "for": "new_order", "client_id": client_id,
                       "order_id": incoming.order_id, "status": "accepted"}
                fills = []
                while incoming.remaining:
                    candidates = [order for order in self.orders.values()
                                  if order.status == "open" and order.remaining > 0
                                  and order.side != side and order.order_type == "limit"
                                  and (order_type == "market" or
                                       (side == "buy" and price >= order.price) or
                                       (side == "sell" and price <= order.price))]
                    if not candidates:
                        break
                    resting = min(candidates, key=lambda order: order.price) if side == "buy" else max(candidates, key=lambda order: order.price)
                    # Price priority first; insertion order breaks ties (FIFO).
                    if side == "sell":
                        best = max(order.price for order in candidates)
                        resting = next(order for order in candidates if order.price == best)
                    else:
                        best = min(order.price for order in candidates)
                        resting = next(order for order in candidates if order.price == best)
                    quantity = min(incoming.remaining, resting.remaining)
                    incoming.remaining -= quantity
                    resting.remaining -= quantity
                    trade_id = self.next_trade_id
                    self.next_trade_id += 1
                    self.last_trade = resting.price
                    incoming_fill = {"type": "fill", "order_id": incoming.order_id,
                                     "trade_id": trade_id, "side": incoming.side,
                                     "price": resting.price, "qty": quantity,
                                     "remaining": incoming.remaining}
                    resting_fill = {"type": "fill", "order_id": resting.order_id,
                                     "trade_id": trade_id, "side": resting.side,
                                     "price": resting.price, "qty": quantity,
                                     "remaining": resting.remaining}
                    fills.append((client, incoming_fill))
                    fills.append((resting.owner, resting_fill))
                    if not resting.remaining:
                        resting.status = "filled"
                cancelled = None
                if incoming.remaining == 0:
                    incoming.status = "filled"
                elif order_type == "market":
                    incoming.status = "cancelled"
                    cancelled = {"type": "cancelled", "order_id": incoming.order_id,
                                 "remaining": incoming.remaining, "reason": "market_unfilled"}
                self.finish_message(client, ack, fills, cancelled)
                return

            order_id = message.get("order_id")
            if not is_int(order_id):
                self.finish_message(client, {"type": "error", "reason": "malformed"})
                return
            order = self.orders.get(order_id)
            if order is None:
                answer = self.reject("cancel", order_id=order_id, reason="unknown_order")
            elif order.status == "filled":
                answer = self.reject("cancel", order_id=order_id, reason="already_filled")
            elif order.status == "cancelled":
                answer = self.reject("cancel", order_id=order_id, reason="already_cancelled")
            elif order.owner is not client:
                answer = self.reject("cancel", order_id=order_id, reason="not_owner")
            else:
                order.status = "cancelled"
                answer = {"type": "ack", "for": "cancel", "order_id": order_id,
                          "status": "cancelled", "remaining": order.remaining}
            self.finish_message(client, answer)


class Handler(socketserver.StreamRequestHandler):
    def setup(self):
        super().setup()
        self.client = Client(self.request, set())
        with self.server.engine.lock:
            self.server.engine.clients.add(self.client)

    def handle(self):
        while True:
            line = self.rfile.readline(MAX_LINE + 1)
            if not line:
                return
            oversized = len(line) > MAX_LINE or not line.endswith(b"\n")
            if oversized and not line.endswith(b"\n"):
                while True:
                    rest = self.rfile.readline(65536)
                    if not rest or rest.endswith(b"\n"):
                        break
            self.server.engine.process(self.client, line[:-1] if line.endswith(b"\n") else line,
                                       oversized=oversized)

    def finish(self):
        with self.server.engine.lock:
            self.server.engine.clients.discard(self.client)
        super().finish()


class ThreadedServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 32

    def __init__(self, address, handler, engine):
        self.engine = engine
        super().__init__(address, handler)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", required=True, type=int)
    port = parser.parse_args().port
    with ThreadedServer(("0.0.0.0", port), Handler, MatchingEngine()) as server:
        server.serve_forever(poll_interval=0.25)


if __name__ == "__main__":
    main()
