"""
AI-Powered Data Quality Copilot (Single File)

INPUT  : CSV file
OUTPUT : Suggestions CSV (NO modification to original data)

Validations & Suggestions:
✔ Phone number validation
✔ Email validation (API)
✔ Domain correction suggestion
✔ Industry standardization suggestion
✔ Job title → function suggestion
✔ Missing field detection
"""

import csv
import re
import requests
import phonenumbers
from phonenumbers.phonenumberutil import NumberParseException
from rapidfuzz import fuzz, process

# =====================================================
# CONFIG
# =====================================================

CONFIDENCE_THRESHOLD = 0.85
DEFAULT_COUNTRY_CODE = "IN"

EMAIL_API_URL = "https://rapid-email-verifier.fly.dev/api/validate"

# =====================================================
# MASTER DATA
# =====================================================

INDUSTRY_MASTER = {
    "INFORMATION_TECHNOLOGY": ["it", "software", "tech", "developer", "programming"],
    "FINANCE": ["bank", "finance", "accounts", "fintech"],
    "HEALTHCARE": ["hospital", "medical", "clinic", "doctor", "pharma"],
    "EDUCATION": ["school", "college", "university", "training"],
    "AGRICULTURE": ["farming", "agriculture", "farmer"],
    "GOVERNMENT": ["govt", "government", "psu", "public sector"],
    "MANUFACTURING": ["factory", "manufacturing", "production"]
}

JOB_FUNCTIONS = {
    "IT": ["software", "developer", "engineer", "programmer"],
    "SALES": ["sales", "business development", "account executive"],
    "MARKETING": ["marketing", "seo", "content", "digital"],
    "HR": ["hr", "human resources", "recruiter"],
    "FINANCE": ["accounts", "finance", "auditor"]
}

COMMON_DOMAINS = [
    "gmail.com",
    "googlemail.com",
    "yahoo.com",
    "outlook.com",
    "hotmail.com",
    "icloud.com"
]

# =====================================================
# UTIL FUNCTIONS
# =====================================================

def clean(text):
    if not text:
        return ""
    text = str(text).lower().strip()
    return re.sub(r"[^a-z0-9@.\s]", "", text)

# =====================================================
# PHONE VALIDATION
# =====================================================

def validate_phone(phone, country_code=DEFAULT_COUNTRY_CODE):
    result = {"valid": False, "formatted": None, "error": None}

    if not phone:
        result["error"] = "Missing phone number"
        return result

    try:
        parsed = phonenumbers.parse(phone, country_code)
        if phonenumbers.is_valid_number(parsed):
            result["valid"] = True
            result["formatted"] = phonenumbers.format_number(
                parsed, phonenumbers.PhoneNumberFormat.E164
            )
        else:
            result["error"] = "Invalid phone number"
    except NumberParseException:
        result["error"] = "Invalid phone format"

    return result

# =====================================================
# EMAIL VALIDATION
# =====================================================

def validate_email(email):
    if not email:
        return {"valid": False, "error": "Missing email"}

    try:
        response = requests.get(
            EMAIL_API_URL, params={"email": email}, timeout=10
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"valid": False, "error": str(e)}

def extract_email_domain(email):
    if "@" in email:
        return email.split("@")[-1]
    return None

# =====================================================
# SUGGESTION LOGIC
# =====================================================

def suggest_from_master(value, master):
    best_match, best_score = None, 0
    for key, words in master.items():
        for w in words:
            score = fuzz.partial_ratio(value, w)
            if score > best_score:
                best_score = score
                best_match = key

    if best_score / 100 >= CONFIDENCE_THRESHOLD:
        return best_match, round(best_score / 100, 2)
    return None, 0.0

def suggest_domain(domain):
    match = process.extractOne(domain, COMMON_DOMAINS)
    if match and match[1] / 100 >= CONFIDENCE_THRESHOLD:
        return match[0], round(match[1] / 100, 2)
    return None, 0.0

# =====================================================
# MAIN CSV PROCESSOR
# =====================================================

def generate_suggestions_from_csv(input_csv, output_csv):
    results = []

    with open(input_csv, newline="", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)

        for row_id, row in enumerate(reader, start=1):

            # -------- PHONE --------
            phone = clean(row.get("phone", ""))
            phone_res = validate_phone(phone)
            if not phone_res["valid"]:
                results.append([row_id, "phone", phone, "", 0.0, phone_res["error"]])

            # -------- EMAIL --------
            email = clean(row.get("email", ""))
            email_res = validate_email(email)
            if not email_res.get("valid", False):
                results.append([row_id, "email", email, "", 0.0, "invalid_email"])

            # -------- EMAIL DOMAIN --------
            email_domain = extract_email_domain(email)
            if email_domain:
                sug, conf = suggest_domain(email_domain)
                if sug and sug != email_domain:
                    results.append([row_id, "email_domain", email_domain, sug, conf, "domain_typo"])

            # -------- DOMAIN --------
            domain = clean(row.get("domain", ""))
            if domain:
                sug, conf = suggest_domain(domain)
                if sug and sug != domain:
                    results.append([row_id, "domain", domain, sug, conf, "possible_typo"])

            # -------- INDUSTRY --------
            industry = clean(row.get("industry", ""))
            if industry:
                sug, conf = suggest_from_master(industry, INDUSTRY_MASTER)
                if sug:
                    results.append([row_id, "industry", industry, sug, conf, "non_standard"])
            else:
                results.append([row_id, "industry", "", "", 0.0, "missing"])

            # -------- JOB TITLE --------
            title = clean(row.get("title", ""))
            if title:
                sug, conf = suggest_from_master(title, JOB_FUNCTIONS)
                if sug:
                    results.append([row_id, "title", title, sug, conf, "needs_normalization"])
            else:
                results.append([row_id, "title", "", "", 0.0, "missing"])

    # WRITE OUTPUT CSV
    with open(output_csv, "w", newline="", encoding="utf-8") as outfile:
        writer = csv.writer(outfile)
        writer.writerow([
            "row_id",
            "field",
            "input_value",
            "suggested_value",
            "confidence",
            "issue_type"
        ])
        writer.writerows(results)

    print("✅ Data Quality Suggestions generated:", output_csv)

# =====================================================
# CLI
# =====================================================

if __name__ == "__main__":
    generate_suggestions_from_csv("input.csv", "suggestions.csv")
