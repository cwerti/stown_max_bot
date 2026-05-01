import re


def parse_vcard_phone(vcard_text):
    """
    Парсит номер телефона из vCard текста
    Возвращает номер или None если не найден
    """
    try:
        tel_lines = [line for line in vcard_text.split("\n") if line.startswith("TEL")]

        if tel_lines:
            tel_line = tel_lines[0]
            phone = tel_line.split(":")[-1].strip()
            phone = re.sub(r"[^\d+]", "", phone)
            return phone

        match = re.search(r"TEL[^:]*:([^\r\n]+)", vcard_text)
        if match:
            phone = match.group(1).strip()
            phone = re.sub(r"[^\d+]", "", phone)
            return phone

        return None

    except Exception as e:
        print(f"Ошибка при парсинге vCard: {e}")
        return None
