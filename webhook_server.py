from flask import Flask, request, jsonify
from main import handle_message

app = Flask(__name__)

@app.route("/rubika", methods=["POST"])
def rubika():
    data = request.get_json(silent=True) or {}
    print("UPDATE RECEIVED:", data)
    try:
        handle_message(data)
    except Exception as e:
        print("HANDLER ERROR:", e)
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
