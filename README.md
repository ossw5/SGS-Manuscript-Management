# SGS Manuscript Management

## Manuscript Submission Tracking System

The Manuscript Submission Tracking System is a desktop application scaffold designed to help office staff manage and track the submission of research manuscripts and required graduation documents.

### Overview

This system provides a centralized database for recording, organizing, verifying, and retrieving manuscript records. Each submission stores:
- Manuscript title
- Researcher(s)
- Date and time received
- Staff member who accepted the documents
- Requirements checklist status for CVI Result, Form VI, Proceedings, and Manuscript Copy
- Submission completeness state

A built-in Activity Log records critical actions performed by authorized users, including add, edit, delete, and status updates. Each audit entry captures the user, affected manuscript, before/after values, and timestamp.

### Main Features

1. Dashboard
   - Total number of manuscripts received
   - Complete and incomplete submission counts
   - Recently received manuscripts
   - Quick search box

2. Manuscript Records Management
   - Add new manuscript records
   - Edit existing records
   - Delete records (Administrator only)
   - View complete manuscript information
   - Search, sort, and filter records
   - Stored fields include Tracking ID, Manuscript Title, Researcher(s), Date Received, Time Received, Received By, and Submission Status

3. Requirements Checklist
   - Verifies required graduation documents
   - Checklist items: CVI Result, Form VI, Proceedings, Manuscript Copy
   - Automatic complete/incomplete detection

4. Search and Filtering
   - Search by Tracking ID, Manuscript Title, Researcher Name, Date Received, Submission Status
   - Filter by Complete, Incomplete, and Date Received

5. Status Management
   - Tracks current manuscript submission status
   - Statuses: Complete, Incomplete, Pending Verification
   - Automatic updates based on checklist, with manual override support for authorized users

6. User Management
   - Create user accounts
   - Edit user information
   - Reset passwords
   - Assign Administrator and Staff roles

7. Reports Generation
   - Daily manuscript submissions
   - Monthly manuscript submissions
   - Complete submissions
   - Incomplete submissions
   - Print or export report output

8. Activity Log
   - Full audit trail of system activity
   - Logs add/edit/delete actions and checklist/status changes
   - Includes Log ID, Username, Action, Affected Manuscript, Previous Value, Updated Value, Date, and Time

## Project Scaffold

This workspace currently contains a Python desktop app scaffold built with PySide6.

### Files and folders
- `requirements.txt` — Python dependency list
- `src/main.py` — application entry point
- `src/ui.py` — main window and UI components
- `src/database.py` — SQLite persistence and sample data loader
- `src/models.py` — manuscript and activity log data models

### Getting started

1. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```

2. Run the desktop app:
   ```bash
   python src/main.py
   ```

### Adding branding images

Place your assets in the `assets/` folder:
- `assets/logo1.png` — owner/office logo
- `assets/logo2.png` — school logo
- `assets/office.png` — office photo for the dashboard hero image

The app will display these images automatically if they exist.

### Notes

The current scaffold includes a functional dashboard, manuscript record table, activity log viewer, and sample records. Add/Edit/Delete actions are stubbed for the next development phase.
