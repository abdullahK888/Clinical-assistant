#!/usr/bin/env python3
"""
=============================================================================
Clinical Decision Assistant
Description : Accepts patient vitals, analyzes them, and produces a
              structured health report with findings and recommendations.
              Data structure is loosely inspired by FHIR (Fast Healthcare
              Interoperability Resources) — the global standard for health data.
Author      : You
Usage       : python3 clinical_assistant.py
=============================================================================
"""
 
# -----------------------------------------------------------------------------
# IMPORTS — standard Python libraries only, no installs needed
# -----------------------------------------------------------------------------
import json                          # For structured data output (FHIR-style)
from datetime import datetime        # For timestamping the report
from typing import List, Dict        # For type hints — makes code readable
 
 
# =============================================================================
# SECTION 1: REFERENCE RANGES
# These are standard clinical thresholds. Anything outside these ranges
# is flagged as abnormal. Based on general adult clinical guidelines.
# =============================================================================
 
NORMAL_RANGES = {
    "heart_rate": {
        "min": 60,
        "max": 100,
        "unit": "bpm",
        "low_condition": "Bradycardia",       # Too slow
        "high_condition": "Tachycardia",      # Too fast
    },
    "temperature": {
        "min": 36.1,
        "max": 37.2,
        "unit": "°C",
        "low_condition": "Hypothermia",
        "high_condition": "Fever / Hyperthermia",
    },
    "systolic_bp": {
        "min": 90,
        "max": 120,
        "unit": "mmHg",
        "low_condition": "Hypotension (Low BP)",
        "high_condition": "Hypertension (High BP)",
    },
    "diastolic_bp": {
        "min": 60,
        "max": 80,
        "unit": "mmHg",
        "low_condition": "Hypotension (Low BP)",
        "high_condition": "Hypertension (High BP)",
    },
}
 
 
# =============================================================================
# SECTION 2: PATIENT DATA STRUCTURE (FHIR-inspired)
# In real FHIR, each vital sign is a separate "Observation" resource.
# We simplify that here into a Python dictionary.
# =============================================================================
 
def create_patient_record(name: str, age: int, gender: str) -> Dict:
    """
    Creates a blank patient record (like a FHIR Patient resource).
    Returns a dictionary — the base structure everything else attaches to.
    """
    return {
        "resourceType": "Patient",          # FHIR terminology
        "id": f"patient-{name.lower().replace(' ', '-')}",
        "name": name,
        "age": age,
        "gender": gender,
        "recorded_at": datetime.now().isoformat(),   # ISO 8601 timestamp
        "vitals": {},        # Will be filled with measurements
        "findings": [],      # Will be filled with analysis results
        "report": {}         # Final output
    }
 
 
def add_vital(patient: Dict, vital_name: str, value: float) -> None:
    """
    Adds a single vital sign measurement to the patient record.
    Think of this as adding one FHIR Observation to the patient.
 
    Parameters:
        patient    : the patient dictionary created above
        vital_name : key matching NORMAL_RANGES (e.g. "heart_rate")
        value      : the measured number (e.g. 110.0)
    """
    patient["vitals"][vital_name] = {
        "value": value,
        "unit": NORMAL_RANGES[vital_name]["unit"]
    }
 
 
# =============================================================================
# SECTION 3: ANALYSIS ENGINE
# This is the core logic — compare each vital to its normal range and
# produce a structured finding if something is out of range.
# =============================================================================
 
def analyze_vital(vital_name: str, value: float) -> Dict:
    """
    Analyzes a single vital sign against its normal range.
    Returns a finding dictionary describing what was detected.
 
    Logic:
        value < min  → LOW  → flag with low_condition name
        value > max  → HIGH → flag with high_condition name
        otherwise    → NORMAL
    """
    ref = NORMAL_RANGES[vital_name]   # Get this vital's reference data
    min_val = ref["min"]
    max_val = ref["max"]
 
    if value < min_val:
        status = "LOW"
        condition = ref["low_condition"]
        deviation = min_val - value       # How far below normal
        severity = classify_severity(deviation, min_val)
    elif value > max_val:
        status = "HIGH"
        condition = ref["high_condition"]
        deviation = value - max_val       # How far above normal
        severity = classify_severity(deviation, max_val)
    else:
        status = "NORMAL"
        condition = None
        deviation = 0
        severity = "None"
 
    return {
        "vital": vital_name,
        "value": value,
        "unit": ref["unit"],
        "status": status,
        "condition": condition,
        "deviation": round(deviation, 1),
        "severity": severity
    }
 
 
def classify_severity(deviation: float, reference: float) -> str:
    """
    Determines how serious an abnormal reading is based on how far
    it deviates from the normal boundary as a percentage.
 
    Example: heart rate of 130 bpm (max is 100)
        deviation = 30, reference = 100
        percentage = 30% → MODERATE
 
    Thresholds (rough clinical approximation):
        < 10% off → MILD
        10–25% off → MODERATE
        > 25% off → SEVERE
    """
    if reference == 0:
        return "Unknown"
 
    percent_off = (deviation / reference) * 100
 
    if percent_off < 10:
        return "Mild"
    elif percent_off < 25:
        return "Moderate"
    else:
        return "Severe"
 
 
def generate_recommendation(finding: Dict) -> str:
    """
    Maps each finding to a plain-language clinical recommendation.
    In a real system this would link to clinical guidelines (e.g. NICE, WHO).
    """
    if finding["status"] == "NORMAL":
        return "No action needed."
 
    condition = finding["condition"]
    severity = finding["severity"]
 
    # Dictionary of condition → recommendation
    # This is a simple lookup table — easy to expand
    recommendations = {
        "Bradycardia":               "Consider ECG. Review medications (beta-blockers). Monitor closely.",
        "Tachycardia":               "Investigate cause (pain, fever, dehydration, anxiety). ECG if persistent.",
        "Hypothermia":               "Warm the patient gradually. Monitor core temperature. Seek emergency care if severe.",
        "Fever / Hyperthermia":      "Hydration, antipyretics. Investigate infection source. Blood culture if >38.5°C.",
        "Hypotension (Low BP)":      "Assess fluid status. Lie patient flat. IV fluids if indicated. Rule out sepsis.",
        "Hypertension (High BP)":    "Recheck after rest. Review medications. Lifestyle counseling. Refer if persistent.",
    }
 
    base = recommendations.get(condition, "Consult a clinician for further evaluation.")
 
    # Add urgency note based on severity
    if severity == "Severe":
        return f"⚠ URGENT — {base}"
    elif severity == "Moderate":
        return f"⚡ Prompt attention advised — {base}"
    else:
        return f"ℹ Monitor — {base}"
 
 
# =============================================================================
# SECTION 4: REPORT GENERATOR
# Takes all findings and assembles a final structured report
# =============================================================================
 
def generate_report(patient: Dict) -> Dict:
    """
    Runs analysis on all vitals and builds the final report.
    Attaches findings and recommendations back to the patient record.
    """
    findings = []
 
    # Loop through each recorded vital and analyze it
    for vital_name, data in patient["vitals"].items():
        finding = analyze_vital(vital_name, data["value"])
        finding["recommendation"] = generate_recommendation(finding)
        findings.append(finding)
 
    patient["findings"] = findings
 
    # Count how many are abnormal
    abnormal = [f for f in findings if f["status"] != "NORMAL"]
    normal   = [f for f in findings if f["status"] == "NORMAL"]
 
    # Overall severity = worst individual severity found
    severity_order = {"Severe": 3, "Moderate": 2, "Mild": 1, "None": 0}
    if abnormal:
        overall = max(abnormal, key=lambda f: severity_order.get(f["severity"], 0))
        overall_severity = overall["severity"]
    else:
        overall_severity = "None"
 
    patient["report"] = {
        "patient_name": patient["name"],
        "age": patient["age"],
        "gender": patient["gender"],
        "recorded_at": patient["recorded_at"],
        "total_vitals_checked": len(findings),
        "normal_count": len(normal),
        "abnormal_count": len(abnormal),
        "overall_severity": overall_severity,
        "findings": findings
    }
 
    return patient["report"]
 
 
# =============================================================================
# SECTION 5: DISPLAY
# Prints the report in a clean, readable format
# =============================================================================
 
def print_report(report: Dict) -> None:
    """Prints the report to the terminal in a structured, readable format."""
 
    SEP = "=" * 60
 
    print(f"\n{SEP}")
    print(f"  CLINICAL ASSESSMENT REPORT")
    print(SEP)
    print(f"  Patient  : {report['patient_name']}")
    print(f"  Age      : {report['age']}  |  Gender: {report['gender']}")
    print(f"  Time     : {report['recorded_at']}")
    print(f"  Vitals   : {report['total_vitals_checked']} checked | "
          f"{report['normal_count']} normal | {report['abnormal_count']} abnormal")
    print(f"  Overall  : {report['overall_severity'].upper()} SEVERITY")
    print(SEP)
 
    for finding in report["findings"]:
        status_icon = "✔" if finding["status"] == "NORMAL" else "✘"
        vital_display = finding["vital"].replace("_", " ").title()
 
        print(f"\n  {status_icon} {vital_display}")
        print(f"     Value      : {finding['value']} {finding['unit']}")
        print(f"     Status     : {finding['status']}", end="")
 
        if finding["condition"]:
            print(f" — {finding['condition']} ({finding['severity']})")
        else:
            print()
 
        print(f"     Advice     : {finding['recommendation']}")
 
    print(f"\n{SEP}\n")
 
 
def export_json(report: Dict, filename: str = "patient_report.json") -> None:
    """
    Saves the report as a JSON file — this is what makes it FHIR-compatible.
    Real health systems exchange data as JSON or XML using FHIR format.
    """
    with open(filename, "w") as f:
        json.dump(report, f, indent=4)
    print(f"  📄 Report exported to: {filename}\n")
 
 
# =============================================================================
# SECTION 6: INPUT COLLECTION
# Collects patient data from the user interactively
# =============================================================================
 
def get_float_input(prompt: str, min_val: float, max_val: float) -> float:
    """
    Safely gets a numeric input from the user.
    Keeps asking until a valid number within a reasonable range is entered.
    """
    while True:
        try:
            value = float(input(prompt))
            # Basic sanity check — reject physiologically impossible values
            if min_val <= value <= max_val:
                return value
            else:
                print(f"    ⚠ Please enter a value between {min_val} and {max_val}.")
        except ValueError:
            # Raised when user types letters instead of numbers
            print("    ⚠ Invalid input. Please enter a number.")
 
 
def collect_patient_data() -> Dict:
    """Walks the user through entering patient information and vitals."""
 
    print("\n" + "=" * 60)
    print("  CLINICAL DECISION ASSISTANT — Patient Entry")
    print("=" * 60)
 
    name   = input("\n  Patient Name   : ").strip()
    age    = int(input("  Age            : "))
    gender = input("  Gender (M/F)   : ").strip().upper()
 
    patient = create_patient_record(name, age, gender)
 
    print("\n  Enter Vital Signs:")
    print("  " + "-" * 30)
 
    # Collect each vital with a reasonable physiological range for validation
    hr  = get_float_input("  Heart Rate (bpm)         : ", 20, 300)
    temp = get_float_input("  Temperature (°C)         : ", 30.0, 45.0)
    sbp = get_float_input("  Systolic BP (mmHg)       : ", 50, 300)
    dbp = get_float_input("  Diastolic BP (mmHg)      : ", 30, 200)
 
    # Add each vital to the patient record
    add_vital(patient, "heart_rate",   hr)
    add_vital(patient, "temperature",  temp)
    add_vital(patient, "systolic_bp",  sbp)
    add_vital(patient, "diastolic_bp", dbp)
 
    return patient
 
 
# =============================================================================
# MAIN — Entry point
# =============================================================================
 
def main():
    patient = collect_patient_data()      # Step 1: Collect input
    report  = generate_report(patient)    # Step 2: Analyze vitals
    print_report(report)                  # Step 3: Display results
    export_json(report)                   # Step 4: Save as JSON
 
 
if __name__ == "__main__":
    # __name__ == "__main__" means: only run main() if this file is
    # executed directly (not imported as a module into another script)
    main()
 
