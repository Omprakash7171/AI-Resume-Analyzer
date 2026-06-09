import os
import re
import logging
from typing import Optional
from django.conf import settings

logger = logging.getLogger(__name__)


class ResumeParser:
    @staticmethod
    def parse(file_path: str) -> Optional[str]:
        ext = os.path.splitext(file_path)[1].lower()
        parsers = {
            '.pdf': ResumeParser._parse_pdf,
            '.docx': ResumeParser._parse_docx,
            '.doc': ResumeParser._parse_docx,
        }

        parser = parsers.get(ext)
        if parser:
            return parser(file_path)
        return None

    @staticmethod
    def _parse_pdf(file_path: str) -> str:
        try:
            import fitz
            doc = fitz.open(file_path)
            text = []
            for page in doc:
                text.append(page.get_text())
            doc.close()
            result = '\n'.join(text)
            return ResumeParser._clean_text(result)
        except ImportError:
            logger.warning('PyMuPDF not installed, trying alternative')
        except Exception as e:
            logger.error(f'PDF parsing error: {e}')

        try:
            import pdfplumber
            with pdfplumber.open(file_path) as pdf:
                text = [page.extract_text() for page in pdf.pages if page.extract_text()]
            return ResumeParser._clean_text('\n'.join(text))
        except ImportError:
            pass
        except Exception as e:
            logger.error(f'pdfplumber error: {e}')

        try:
            import PyPDF2
            text = []
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text.append(page.extract_text())
            return ResumeParser._clean_text('\n'.join(text))
        except Exception as e:
            logger.error(f'PyPDF2 error: {e}')

        return ''

    @staticmethod
    def _parse_docx(file_path: str) -> str:
        try:
            from docx import Document
            doc = Document(file_path)
            text = []
            for para in doc.paragraphs:
                if para.text.strip():
                    text.append(para.text)
            for table in doc.tables:
                for row in table.rows:
                    row_text = [cell.text for cell in row.cells if cell.text.strip()]
                    if row_text:
                        text.append(' | '.join(row_text))
            return ResumeParser._clean_text('\n'.join(text))
        except Exception as e:
            logger.error(f'DOCX parsing error: {e}')
            return ''

    @staticmethod
    def _clean_text(text: str) -> str:
        text = re.sub(r'\r\n', '\n', text)
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[^\x00-\x7F]+', ' ', text)
        return text.strip()

    @staticmethod
    def extract_contact_info(text: str) -> dict:
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        linkedin_pattern = r'(https?://)?(www\.)?linkedin\.com/\S+'

        emails = re.findall(email_pattern, text)
        phones = re.findall(phone_pattern, text)
        linkedin = re.findall(linkedin_pattern, text, re.IGNORECASE)

        return {
            'emails': list(set(emails)),
            'phones': list(set(phones)),
            'linkedin_urls': list(set(linkedin)),
        }

    @staticmethod
    def estimate_page_count(text: str) -> int:
        char_count = len(text)
        lines = text.count('\n') + 1
        estimated_pages = max(1, round(char_count / 2500))
        return estimated_pages
