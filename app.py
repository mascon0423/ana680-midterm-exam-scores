"""Course demonstration for hypothetical exam scores."""
import pickle
import re

from flask import Flask, render_template, request

from train import FIELDS, GROUPS, ROOT

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096
# Load only the model produced by this project's training script.
model = pickle.loads((ROOT / "model.pkl").read_bytes())
if tuple(model.classes_) != GROUPS or model.n_features_in_ != len(FIELDS):
    raise ValueError("Unexpected model format")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.route("/", methods=["GET", "POST"])
def index():
    values = [request.form.get(field, "") for field in FIELDS]
    prediction = None
    error = None
    if request.method == "POST":
        if (set(request.form) != set(FIELDS)
                or any(len(request.form.getlist(field)) != 1 for field in FIELDS)
                or not all(re.fullmatch(r"[0-9]{1,2}|100", value) for value in values)):
            error = "Enter one whole number from 0 to 100 for each exam."
        else:
            prediction = model.predict([list(map(int, values))])[0]
    return render_template("index.html", fields=FIELDS, values=values,
                           prediction=prediction, error=error), 400 if error else 200


if __name__ == "__main__":
    app.run()
