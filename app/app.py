import os
import socket

import redis
from flask import Flask, jsonify

app = Flask(__name__)

REDIS_HOST = os.environ.get("REDIS_HOST", "redis")
REDIS_PORT = int(os.environ.get("REDIS_PORT", 6379))

cache = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, socket_connect_timeout=2)


def get_visit_count():
    """Increment and return the visit counter stored in Redis."""
    return cache.incr("visits")


@app.route("/")
def index():
    try:
        count = get_visit_count()
        redis_status = "connected"
    except redis.exceptions.RedisError:
        count = None
        redis_status = "unavailable"

    return jsonify(
        {
            "message": "Hello from the JBS DevOps demo app!",
            "hostname": socket.gethostname(),
            "visits": count,
            "redis": redis_status,
        }
    )


@app.route("/health")
def health():
    """Used by Docker healthcheck / load balancers to confirm the app is alive."""
    return jsonify({"status": "healthy"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
