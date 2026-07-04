from __future__ import annotations

from app.services.document_loader import load_document_text


def test_load_txt_document(tmp_path):
    file_path = tmp_path / "product.txt"
    file_path.write_text("Product A supports seven-day returns.", encoding="utf-8")

    assert load_document_text(file_path) == "Product A supports seven-day returns."


def test_load_csv_document(tmp_path):
    file_path = tmp_path / "products.csv"
    file_path.write_text("name,feature\nA100,ANC\n", encoding="utf-8")

    text = load_document_text(file_path)

    assert "A100" in text
    assert "ANC" in text
