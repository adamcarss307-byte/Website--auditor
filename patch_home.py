s = open("app.py", encoding="utf-8").read()
old = '''@app.route("/", methods=["GET"])
def home():
    """
    Displays the homepage.
    """

    return render_template_string(
        HTML_PAGE,
        data=None,
        error=None
    )'''
new = '''@app.route("/", methods=["GET"])
def home():
    return redirect("/dashboard")

@app.route("/classic", methods=["GET"])
def classic():
    return render_template_string(
        HTML_PAGE,
        data=None,
        error=None
    )'''
assert old in s, "home not found"
open("app.py", "w", encoding="utf-8").write(s.replace(old, new, 1))
print("patched")
