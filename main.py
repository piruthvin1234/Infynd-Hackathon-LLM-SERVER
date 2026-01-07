from phone_verification import validate_phone

phone_numbers = [
    "9876543210",
    "+91 98765 43210",
    "12345",
    "",
    None
]

for phone in phone_numbers:
    result = validate_phone(phone)

    print("Input:", phone)

    if result["valid"]:
        print("✅ VALID NUMBER")
        print("Formatted:", result["formatted"])
        print("Country:", result["country"])
    else:
        print("❌ INVALID")
        print("Reason:", result["error"])

    print("-" * 40)
