import csv
from io import StringIO

def audit_to_csv(audit):
    out = StringIO()
    writer = csv.writer(out)
    writer.writerow(["SECTION", "FIELD 1", "FIELD 2", "FIELD 3"])
    writer.writerow(["Birth", "Date/time", audit["birth_chart"]["date"] + " " + audit["birth_chart"]["time"]])
    writer.writerow(["Birth", "UTC", audit["birth_chart"]["UTC"]])
    writer.writerow(["Birth", "Ascendant", str(audit["birth_chart"]["Ascendant"])])
    writer.writerow([])
    writer.writerow(["Planetary positions"])
    writer.writerow(["Planet", "Longitude", "Sign", "Degree in sign", "Motion"])
    for x in audit["planetary_positions"]:
        writer.writerow([x["Planet"], x["Longitude (°)"], x["Sign"], x["Degree in sign (°)"], x["Motion"]])
    writer.writerow([])
    writer.writerow(["Naisargika Bala"])
    writer.writerow(["Planet", "Virupas", "Rupas"])
    for x in audit["naisargika_bala"]:
        writer.writerow([x["Planet"], x["Naisargika Bala (virūpas)"], x["Naisargika Bala (rūpas)"]])
    return out.getvalue()
