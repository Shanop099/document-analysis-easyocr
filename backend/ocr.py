from pathlib import Path

import easyocr
import fitz  # PyMuPDF


class OCRService:
    """
    Handles OCR for images and scanned PDFs.
    """

    def __init__(self):
        # Lazy initialization
        self.reader = None

    def _get_reader(self):
        """
        Load EasyOCR only when required.
        """

        if self.reader is None:
            self.reader = easyocr.Reader(
                ['en'],
                gpu=False
            )

        return self.reader

    def extract(self, document: dict) -> dict:
        """
        Performs OCR only if the document is scanned.
        Updates document["text"] and returns the document.
        """

        if not document["is_scanned"]:
            return document

        extension = document["extension"]

        if extension == ".pdf":
            text = self._extract_pdf(document["filepath"])
        else:
            text = self._extract_image(document["filepath"])

        document["text"] = text

        return document

    def _extract_image(self, image_path: str) -> str:

        reader = self._get_reader()

        result = reader.readtext(
            image_path,
            detail=0,
            paragraph=True
        )

        return "\n".join(result)

    def _extract_pdf(self, pdf_path: str) -> str:

        doc = fitz.open(pdf_path)

        all_text = []

        for page in doc:

            pix = page.get_pixmap(dpi=300)

            temp_image = Path("temp_page.png")
            pix.save(temp_image)

            page_text = self._extract_image(str(temp_image))

            all_text.append(page_text)

            temp_image.unlink(missing_ok=True)

        doc.close()

        return "\n".join(all_text)
