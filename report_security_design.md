# Medical Report Storage & Security Design

## 1. Storage Architecture
- **Separation of Concerns**: Files will be stored in a dedicated local directory (`backend/storage/reports/`), completely separated from the database. The database (`telehealth.db`) will only store metadata (pointers to the files).
- **Schema Mapping**:
  - `MedicalReport`: Stores metadata like `original_filename`, `file_size`, `mime_type`, and a securely generated `storage_filename` (a random UUID). 
  - `ReportShare`: A junction table that securely maps a specific `report_id` to a permitted `doctor_id`.

## 2. Security Considerations & Protections

### A. File Validation (Preventing Malicious Uploads)
- **Size Limits**: Enforced strictly at the API level (e.g., maximum 5MB) to prevent Denial of Service (DoS) via disk exhaustion.
- **MIME/Type Validation**: The system explicitly allows only safe document/image types (e.g., `application/pdf`, `image/jpeg`, `image/png`). It rejects executables and scripts.

### B. Filename Sanitization (Preventing Path Traversal)
- **Zero Trust for User Input**: The user-provided filename is inherently untrusted. It is stripped of path components and null bytes, and only stored in the DB for display purposes (`original_filename`).
- **Secure File Storage**: The actual file written to disk uses a cryptographically generated UUID (e.g., `550e8400-e29b-41d4-a716-446655440000.pdf`). This prevents Directory Traversal (Path Injection) attacks.

### C. Authorization & Access Control (Preventing Data Leaks)
- **No Direct Web Access**: The storage directory is located outside the web root. Files cannot be accessed directly via static URLs (e.g., `/reports/file.pdf` is invalid).
- **Secure Retrieval API**: Files are exclusively served through an authenticated endpoint (`GET /api/reports/{id}/download`).
- **Ownership & Permission Checks**: 
  - When a **Patient** requests a download, the system verifies `report.patient_id == current_user.id`.
  - When a **Doctor** requests a download, the system queries the `ReportShare` table to ensure an active explicit grant exists for that specific doctor and report combination.

### D. Scope of Data Processing
- **No Automatic Interpretation**: The system acts strictly as a secure conduit. No LLM or AI automatically processes the document for medical diagnosis, ensuring compliance with instructions not to provide unauthorized medical interpretation.
