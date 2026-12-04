"""
app.py
------
Main Flask application. Run with:
    python app.py
Then open http://127.0.0.1:5000
"""

from flask import Flask, render_template, request, redirect, url_for, jsonify

import database as db
from compatibility import compatible_donor_groups, ALL_BLOOD_GROUPS
from ml.predict import predict_eligibility

app = Flask(__name__)
db.init_db()


# ---------------------------------------------------------------------
# Home / dashboard
# ---------------------------------------------------------------------

@app.route("/")
def home():
    stats = {
        "total_donors": db.donor_count(),
        "open_requests": db.request_count(status="Open"),
        "total_requests": db.request_count(),
    }
    distribution = db.blood_group_distribution()
    recent_requests = db.get_requests()[:5]
    return render_template(
        "index.html", stats=stats, distribution=distribution,
        recent_requests=recent_requests,
    )


@app.route("/api/stats")
def api_stats():
    """Feeds the dashboard chart with blood-group distribution data."""
    distribution = db.blood_group_distribution()
    return jsonify({
        "labels": list(distribution.keys()),
        "values": list(distribution.values()),
    })


# ---------------------------------------------------------------------
# Donor registration
# ---------------------------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        form = request.form
        data = {
            "name": form["name"].strip(),
            "age": int(form["age"]),
            "gender": form["gender"],
            "weight": float(form["weight"]),
            "blood_group": form["blood_group"],
            "hemoglobin": float(form["hemoglobin"]),
            "phone": form["phone"].strip(),
            "city": form["city"].strip(),
            "last_donation_date": form.get("last_donation_date") or None,
            "has_chronic_condition": 1 if form.get("has_chronic_condition") == "on" else 0,
            "has_recent_illness": 1 if form.get("has_recent_illness") == "on" else 0,
        }
        db.add_donor(data)
        return redirect(url_for("donors", registered="1"))

    return render_template("register.html", blood_groups=ALL_BLOOD_GROUPS)


# ---------------------------------------------------------------------
# Donor directory
# ---------------------------------------------------------------------

@app.route("/donors")
def donors():
    blood_group = request.args.get("blood_group") or None
    city = request.args.get("city") or None
    donor_list = db.get_donors(blood_group=blood_group, city=city)
    return render_template(
        "donors.html", donors=donor_list, blood_groups=ALL_BLOOD_GROUPS,
        selected_group=blood_group or "", selected_city=city or "",
        just_registered=request.args.get("registered") == "1",
    )


# ---------------------------------------------------------------------
# Blood requests + compatible-donor matching
# ---------------------------------------------------------------------

@app.route("/requests", methods=["GET", "POST"])
def blood_requests():
    if request.method == "POST":
        form = request.form
        data = {
            "patient_name": form["patient_name"].strip(),
            "hospital": form["hospital"].strip(),
            "blood_group": form["blood_group"],
            "units_needed": int(form["units_needed"]),
            "city": form["city"].strip(),
            "urgency": form["urgency"],
        }
        db.add_request(data)
        return redirect(url_for("blood_requests", submitted="1"))

    all_requests = db.get_requests()
    # For each open request, find compatible donors in the same city.
    enriched = []
    for r in all_requests:
        groups = compatible_donor_groups(r["blood_group"])
        matches = []
        for g in groups:
            matches.extend(db.get_donors(blood_group=g, city=r["city"]))
        r["match_count"] = len(matches)
        r["matches"] = matches[:5]
        enriched.append(r)

    return render_template(
        "requests.html", requests=enriched, blood_groups=ALL_BLOOD_GROUPS,
        just_submitted=request.args.get("submitted") == "1",
    )


# ---------------------------------------------------------------------
# ML eligibility predictor
# ---------------------------------------------------------------------

@app.route("/predict", methods=["GET", "POST"])
def predict():
    result = None
    error = None
    if request.method == "POST":
        try:
            form = request.form
            last_donation = form.get("days_since_last_donation", "").strip()
            days_since = -1 if last_donation == "" else int(last_donation)

            result = predict_eligibility(
                age=int(form["age"]),
                weight=float(form["weight"]),
                hemoglobin=float(form["hemoglobin"]),
                days_since_last_donation=days_since,
                has_chronic_condition=form.get("has_chronic_condition") == "on",
                has_recent_illness=form.get("has_recent_illness") == "on",
            )
        except FileNotFoundError:
            error = "Model not trained yet. Run `python ml/train_model.py` first."
        except Exception as e:
            error = f"Couldn't process that input: {e}"

    return render_template("predict.html", result=result, error=error)


if __name__ == "__main__":
    app.run(debug=True)
