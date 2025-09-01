from flask import Flask, render_template, request, redirect, url_for, send_file
import random, string, time, os

app = Flask(__name__)
codes = {}
ready_to_download = {}  # uloží kódy, které prošly redeem

def generate_code(length=6):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/get")
def get_code():
    code = generate_code()
    codes[code] = time.time() + 120  # platný 2 minuty
    return render_template("get.html", code=code)

@app.route("/redeem", methods=["GET", "POST"])
def redeem():
    if request.method == "POST":
        code = request.form.get("code")
        if code in codes and codes[code] > time.time():
            del codes[code]  # jednorázový
            ready_to_download[code] = True
            return redirect(url_for("download", code=code))
        else:
            return render_template("redeem.html", error="Code invalid or expired!")
    return render_template("redeem.html", error=None)

@app.route("/download/<code>")
def download(code):
    if code in ready_to_download:
        return render_template("download.html", code=code)
    else:
        return "Invalid or expired code!"

@app.route("/download_file/<code>")
def download_file(code):
    if code in ready_to_download:
        exe_path = os.path.join(os.path.dirname(__file__), "MSFSFixer.exe")
        if os.path.exists(exe_path):
            del ready_to_download[code]  # jednorázový download
            return send_file(exe_path, as_attachment=True)
        else:
            return "Error: exe file not found!"
    else:
        return "Invalid or expired code!"

if __name__ == "__main__":
    app.run(debug=True)
