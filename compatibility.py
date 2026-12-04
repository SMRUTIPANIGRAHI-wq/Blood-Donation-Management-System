"""
compatibility.py
-----------------
Standard blood group compatibility rules: for a patient who needs a given
blood group, which donor blood groups are safe to use.
"""

COMPATIBLE_DONORS = {
    "A+":  ["A+", "A-", "O+", "O-"],
    "A-":  ["A-", "O-"],
    "B+":  ["B+", "B-", "O+", "O-"],
    "B-":  ["B-", "O-"],
    "AB+": ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"],  # universal recipient
    "AB-": ["A-", "B-", "AB-", "O-"],
    "O+":  ["O+", "O-"],
    "O-":  ["O-"],                                              # universal donor group
}

ALL_BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]


def compatible_donor_groups(patient_blood_group: str):
    """Which donor blood groups can safely give blood to this patient."""
    return COMPATIBLE_DONORS.get(patient_blood_group, [])
