"""Simple Flask app used to demo CI/CD with GitHub Actions, Docker Hub and Amazon EKS."""
import socket

from flask import Flask, jsonify

app = Flask(__name__)

# Change this value (v1 -> v2) during the demo to show a rolling update
VERSION = "VERSION1"


@app.route("/")
def home():
    return jsonify(app="python-demo", version=VERSION, pod=socket.gethostname())


@app.route("/health")
def health():
    return "ok", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
