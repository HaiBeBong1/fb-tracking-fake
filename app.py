from flask import Flask, request, redirect, render_template, jsonify
import uuid, json, datetime, os

app = Flask(__name__)
LOG_FILE = "logs.json"
LINKS_FILE = "links.json"

def save_log(data):
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w") as f:
            json.dump([], f)
    with open(LOG_FILE, "r+") as f:
        logs = json.load(f)
        logs.append(data)
        f.seek(0)
        json.dump(logs, f, indent=2)

def save_link(code, url):
    if not os.path.exists(LINKS_FILE):
        with open(LINKS_FILE, "w") as f:
            json.dump({}, f)
    with open(LINKS_FILE, "r+") as f:
        links = json.load(f)
        links[code] = url
        f.seek(0)
        json.dump(links, f, indent=2)

def get_link(code):
    if not os.path.exists(LINKS_FILE):
        return None
    with open(LINKS_FILE) as f:
        links = json.load(f)
    return links.get(code)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        real_url = request.form["real_url"]
        code = str(uuid.uuid4())[:8]
        save_link(code, real_url)
        return render_template("index.html", tracking_link=f"/fb/{code}")
    return render_template("index.html", tracking_link=None)

@app.route("/fb/<code>")
def track(code):
    return render_template("fb_fake.html", code=code)

@app.route("/log_location", methods=["POST"])
def log_location():
    data = request.json
    data["timestamp"] = datetime.datetime.utcnow().isoformat()
    data["ip"] = request.remote_addr
    data["user_agent"] = request.headers.get("User-Agent")
    save_log(data)
    redirect_url = get_link(data["code"]) or "https://facebook.com"
    return jsonify({"redirect_to": redirect_url})

@app.route("/admin")
def admin():
    if not os.path.exists(LOG_FILE):
        return render_template("admin.html", logs=[])
    with open(LOG_FILE) as f:
        logs = json.load(f)
    return render_template("admin.html", logs=logs)

if __name__ == "__main__":
    app.run(debug=True)