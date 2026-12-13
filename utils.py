from datetime import datetime


def parse_tanggal(teks):
    """Ubah 'YYYY-MM-DD' menjadi date; None jika tidak valid."""
    try:
        return datetime.strptime(teks.strip(), "%Y-%m-%d").date()
    except (ValueError, AttributeError):
        return None
