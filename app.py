from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from fpdf import FPDF
import os

app = Flask(__name__)
app.secret_key = "PUT_A_SECRET_KEY_HERE"

# Full updated index number list:
valid_indexes = set([
    "240025V", "240056P", "240065R", "240085D", "240093B", "240100X", "240103J", "240119M",
    "240134E", "240138U", "240144J", "240147V", "240157C", "240158F", "240163P", "240164U",
    "240166D", "240171M", "240185J", "240196T", "240198C", "240210J", "240219U", "240221T",
    "240226M", "240231A", "240265F", "240282E", "240286U", "240290C", "240301N", "240302T",
    "240316N", "240317T", "240318X", "240330C", "240342N", "240379H", "240380D", "240382K",
    "240389M", "240392P", "240407U", "240411C", "240415R", "240418E", "240424T", "240430H",
    "240431L", "240438N", "240450T", "240453F", "240475A", "240480J", "240484B", "240487L",
    "240499B", "240507C", "240509J", "240516D", "240531T", "240550B", "240554P", "240560F",
    "240570K", "240586N", "240649L", "240651K", "240654X", "240696C", "240699M", "240703A",
    "240705G"
])

# Bus and team leader configuration (with swapped Imash and Sathsara)
team_leaders = {
    "Bus 1": {"Senuja": 11, "Akindu": 11, "Imash": 11},
    "Bus 2": {"Suvindu": 10, "Menujanth": 10, "Ruwindu": 10, "Sathsara": 10}
}

# Store student selections: index_no -> {bus, leader}
selections = {}

def get_leader_counts():
    counts = {}
    for sel in selections.values():
        leader = sel.get("leader")
        if leader:
            counts[leader] = counts.get(leader, 0) + 1
    return counts

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        index_no = request.form.get("index_no", "").strip().upper()
        bus = request.form.get("bus")
        leader = request.form.get("leader")

        if not index_no or not bus or not leader:
            flash("Please fill all fields.", "danger")
        elif index_no not in valid_indexes:
            flash("Invalid index number.", "danger")
        elif index_no in selections:
            flash("You have already submitted your choice.", "warning")
        elif leader not in team_leaders.get(bus, {}):
            flash("Invalid leader for selected bus.", "danger")
        else:
            counts = get_leader_counts()
            if counts.get(leader, 0) >= team_leaders[bus][leader]:
                flash("This leader's team is full. Please choose another.", "warning")
            else:
                selections[index_no] = {"bus": bus, "leader": leader}
                return redirect(url_for("success"))

    return render_template("index.html")

@app.route("/success")
def success():
    return render_template("success.html")

@app.route("/api/leaders")
def api_leaders():
    bus = request.args.get("bus")
    if bus not in team_leaders:
        return jsonify({})
    counts = get_leader_counts()
    availability = {l: team_leaders[bus][l] - counts.get(l, 0) for l in team_leaders[bus]}
    return jsonify(availability)

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html", selections=selections)

@app.route("/download-pdf")
def download_pdf():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Registered Students - Field Visit", ln=True, align="C")
    pdf.set_font("Arial", size=12)
    pdf.ln(10)
    pdf.cell(60, 10, "Index Number", 1)
    pdf.cell(40, 10, "Bus", 1)
    pdf.cell(60, 10, "Team Leader", 1)
    pdf.ln()

    for idx, info in selections.items():
        pdf.cell(60, 10, idx, 1)
        pdf.cell(40, 10, info["bus"], 1)
        pdf.cell(60, 10, info["leader"], 1)
        pdf.ln()

    pdf_file = "registered_students.pdf"
    pdf.output(pdf_file)
    return send_file(pdf_file, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)
