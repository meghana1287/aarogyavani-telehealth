import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { vi } from 'vitest';
import Appointments from './Appointments';

// Mock dependencies
vi.mock('react-i18next', () => ({
  useTranslation: () => ({
    t: (key) => key,
    i18n: { language: 'eng' }
  }),
  initReactI18next: {
    type: '3rdParty',
    init: () => {}
  }
}));

vi.mock('../services/api', () => ({
  getAppointments: vi.fn().mockResolvedValue([
    {
      id: 1,
      patient_id: 1,
      doctor_id: 2,
      doctor_name: 'Dr. Test',
      doctor_specialization: 'General',
      appointment_time: '2026-10-15T10:30:00Z',
      status: 'scheduled',
      reason: 'Checkup'
    }
  ]),
  getAvailableDoctors: vi.fn().mockResolvedValue([
    { id: 2, full_name: 'Dr. Test', specialization: 'General', consultation_fee: 500 }
  ]),
  bookAppointment: vi.fn(),
  updateAppointmentStatus: vi.fn(),
  getStoredUser: vi.fn().mockReturnValue({ role: 'patient', full_name: 'Test Patient' })
}));

describe('Appointments Component', () => {
  it('renders loading state initially and then shows appointments', async () => {
    render(<Appointments />);
    
    // Wait for the mock appointments to load
    await waitFor(() => {
      expect(screen.getByText('Dr. Test')).toBeInTheDocument();
    });

    expect(screen.getByText('Checkup')).toBeInTheDocument();
    expect(screen.getByText('scheduled')).toBeInTheDocument();
  });
});
