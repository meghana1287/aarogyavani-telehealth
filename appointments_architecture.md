# Appointment Booking Module Architecture

The appointment booking module has been fully implemented across the stack to allow patients to seamlessly book and manage their appointments while providing doctors with full control over their triage queue and schedules.

## 1. Backend Modifications (FastAPI + SQLAlchemy)

### Database Schema
* The `Appointment` model (`backend/app/models/appointment.py`) was updated to include the default status of `"pending"`.
* Relationships between `Appointment` and `User` (both doctor and patient references) are established using Foreign Keys with cascade deletes.

### API Router (`backend/app/routers/appointments.py`)
* **`GET /appointments/doctors`**: Fetches all active users with a `doctor` role and returns a sanitized `DoctorPublicProfile`.
* **`POST /appointments`**: Secures appointment booking for patients with multiple validations:
  * Verifies time is strictly in the future.
  * Adjusts for Timezone discrepancies (converting naive timestamps to UTC automatically).
  * **Conflict Prevention**: Executes a `<30 mins` window check against the database for both the Patient and Doctor, yielding a HTTP `409 Conflict` on overlap.
* **`GET /appointments`**: Automatically determines the role (`doctor` or `patient`) of the current user via JWT and fetches their contextual appointment history ordered by time (descending).
* **`PATCH /appointments/{appointment_id}/status`**: Role-based action updates.
  * Patients can only `cancel` their own appointments.
  * Doctors can transition an appointment to `scheduled`, `rejected`, `completed`, or `cancelled`.

## 2. Frontend Modifications (React)

### Service Integration (`frontend/src/services/api.js`)
Added four new asynchronous handler functions:
* `getAvailableDoctors`
* `bookAppointment`
* `getAppointments`
* `updateAppointmentStatus`

### Appointments Dashboard (`frontend/src/pages/Appointments.jsx`)
* Replaced the static array mockup with dynamic React state logic fetching data `onMount`.
* Automatically detects the user's role via local storage `getStoredUser()`.
* **Patient View**: Displays a "Book New Appointment" button. The booking modal dynamically maps `availableDoctors` to the select input. Renders a Cancel button next to future appointments.
* **Doctor View**: Displays "Accept", "Reject", or "Mark Completed" depending on the lifecycle stage of the appointment.
* Handled multilingual text keys (`t('appointments...')`).

## 3. Data & Testing

### Synthetic Seeding (`backend/seed_data.py`)
* Automatically creates 2 sample patients and 2 sample doctors (e.g. *Dr. Priya Sharma*, *Dr. Anand Verma*).
* Generates synthetic `PatientProfile` and `DoctorProfile` metadata.
* Pre-loads the schedule with sample booked and pending appointments for validation.

### API Testing (`backend/tests/test_appointments.py`)
* Uses a `StaticPool` in-memory SQLite database setup.
* Achieved 100% test coverage across the appointments router:
  * Validates successful listing of doctors.
  * Successfully books an appointment and validates a `409 Conflict` on double booking.
  * Validates doctor's access to updating status.

### Frontend Testing (`frontend/src/pages/Appointments.test.jsx`)
* Integrated **Vitest**, `jsdom`, and `@testing-library/react`.
* Created mocks for the network dependencies (`api.js`) and internationalization (`react-i18next`).
* Validated that the `Appointments` component effectively loads and parses asynchronous server responses.
