# 🏥 Clinical Decision Assistant

![Python](https://img.shields.io/badge/Python-3.x-blue)
![FHIR Inspired](https://img.shields.io/badge/FHIR-Inspired-green)
![Status](https://img.shields.io/badge/Status-Active-success)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

An interactive Python-based clinical decision assistant that accepts patient vitals, analyzes them against reference ranges, and generates a structured health report with findings, severity levels, and recommendations.

The data structure is loosely inspired by **FHIR (Fast Healthcare Interoperability Resources)**, where patient information and observations are represented in a structured format.

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [How It Works](#-how-it-works)
- [Requirements](#-requirements)
- [Quick Start](#-quick-start)
- [Interactive Input Flow](#-interactive-input-flow)
- [Vitals Checked](#-vitals-checked)
- [Severity Classification](#-severity-classification)
- [Example Output](#-example-output)
- [JSON Export](#-json-export)
- [Project Structure](#-project-structure)
- [Author](#-author)

---

## 🧠 Overview

The **Clinical Decision Assistant** collects basic patient information and vital signs, then analyzes whether each vital is normal, low, or high.

It produces:

- A readable terminal report
- Abnormal finding detection
- Severity classification
- Plain-language recommendations
- A JSON export file for structured storage

---

## ✨ Features

- ✅ Interactive patient data entry
- ✅ Heart rate analysis
- ✅ Temperature analysis
- ✅ Systolic blood pressure analysis
- ✅ Diastolic blood pressure analysis
- ✅ Normal / low / high classification
- ✅ Mild / moderate / severe severity grading
- ✅ Recommendation generation
- ✅ Structured terminal report
- ✅ JSON export as `patient_report.json`
- ✅ Uses only standard Python libraries
- ✅ FHIR-inspired patient record structure

---

## ⚙️ How It Works

```text
start
  │
  ├─ collect_patient_data()
  │    user enters name, age, gender, and vitals
  │
  ├─ create_patient_record()
  │    creates a structured patient dictionary
  │
  ├─ add_vital()
  │    adds each vital sign to the patient record
  │
  ├─ generate_report()
  │    analyzes all vitals and builds final report
  │
  ├─ print_report()
  │    displays report in terminal
  │
  └─ export_json()
       saves report as patient_report.json
