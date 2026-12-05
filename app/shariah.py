from datetime import date, datetime

def shariah_gate(asset):
    # Administrative gate only; this software does not issue fatwas.
    if str(asset.get("shariah_status","pending")).lower() != "approved":
        return False, "No manual Shariah review approval recorded"
    if not asset.get("reviewer"):
        return False, "Reviewer/methodology reference missing"
    try:
        reviewed = datetime.strptime(asset.get("reviewed_on",""), "%Y-%m-%d").date()
    except ValueError:
        return False, "Valid review date missing"
    age = (date.today()-reviewed).days
    if age < 0 or age > 90:
        return False, "Review older than 90 days or future-dated; re-review required"
    return True, "Manual review record present; not independently verified"
