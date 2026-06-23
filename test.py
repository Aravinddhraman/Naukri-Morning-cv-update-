import unittest
import os
import io
from pathlib import Path
from pypdf import PdfReader, PdfWriter


class TestNaukriUpdate(unittest.TestCase):
    """Test suite for Naukri automation script."""

    def setUp(self):
        """Set up test environment with mock paths."""
        # Use temporary test paths
        self.test_dir = Path("./test_temp")
        self.test_dir.mkdir(exist_ok=True)
        self.original_resume = self.test_dir / "original_resume.pdf"
        self.modified_resume = self.test_dir / "modified_resume.pdf"

    def tearDown(self):
        """Clean up test files."""
        import shutil
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)

    def test_pdf_modification(self):
        """Test that PDF modification creates a valid output file."""
        # Create a simple PDF file
        packet = io.BytesIO()
        writer = PdfWriter()
        writer.add_blank_page(width=72, height=72)
        with open(self.original_resume, "wb") as f:
            writer.write(f)

        # Import and test the update_resume function
        from naukri import update_resume, ORIGINAL_RESUME_PATH, MODIFIED_RESUME_PATH
        
        # Temporarily override the paths
        import naukri
        original_path = naukri.ORIGINAL_RESUME_PATH
        modified_path = naukri.MODIFIED_RESUME_PATH
        naukri.ORIGINAL_RESUME_PATH = str(self.original_resume)
        naukri.MODIFIED_RESUME_PATH = str(self.modified_resume)

        try:
            result_path = update_resume()
            # Check if the modified PDF file is created
            self.assertTrue(Path(result_path).exists())
            self.assertEqual(str(self.modified_resume), result_path)
        finally:
            # Restore original paths
            naukri.ORIGINAL_RESUME_PATH = original_path
            naukri.MODIFIED_RESUME_PATH = modified_path

    def test_random_text_generation(self):
        """Test that random text generation produces valid strings."""
        from naukri import random_text
        
        text = random_text()
        self.assertIsInstance(text, str)
        self.assertTrue(len(text) > 0)
        self.assertTrue(len(text) <= 5)
        # Check that it only contains uppercase letters and digits
        import string
        valid_chars = string.ascii_uppercase + string.digits
        self.assertTrue(all(c in valid_chars for c in text))

    def test_ci_helper_functions(self):
        """Test helper functions that don't require browser automation."""
        from naukri import get_obj, ci
        
        # Test case-insensitive XPath helper
        result = ci("@class")
        self.assertIn("translate", result)
        self.assertIn("@class", result)
        
        # Test locator mapping
        self.assertEqual(get_obj("ID"), "id")
        self.assertEqual(get_obj("XPATH"), "xpath")
        self.assertEqual(get_obj("CSS"), "css selector")


if __name__ == "__main__":
    unittest.main()
