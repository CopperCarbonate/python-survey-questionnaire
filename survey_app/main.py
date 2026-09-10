"""
main.py
───────
Entry point.  Creates the Tk root (SurveyForm) and starts the event loop.
Run:  python main.py
"""

import os

from config import UPLOAD_DIR
from survey_form import SurveyForm


def main():
    # Ensure the uploads directory exists before any form interaction
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    app = SurveyForm()
    app.mainloop()


if __name__ == "__main__":
    main()
