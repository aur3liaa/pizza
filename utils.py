import os
from PIL import Image, ImageTk

def validate_passport(passport_data):
    errors = []
    if not passport_data:
        errors.append("Данные паспорта отсутствуют")
        return False, errors
    passport = ''.join(c for c in passport_data if c.isdigit() or c.isalpha())
    if len(passport) != 10:
        errors.append(f"Длина должна быть 10 символов. Сейчас {len(passport)}")
    else:
        if not passport[:4].isdigit():
            errors.append("Серия должна содержать только цифры")
        if not passport[4:].isdigit():
            errors.append("Номер должен содержать только цифры")
        if passport[:4] == "0000":
            errors.append("Серия не может быть 0000")
        if passport[4:] == "000000":
            errors.append("Номер не может быть 000000")
    if errors:
        return False, errors
    return True, ["Паспортные данные корректны"]
