import { describe, it, expect, vi } from 'vitest';
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';

// We mock the react-i18next hook to test fallback UI without loading the full translation files.
vi.mock('react-i18next', async (importOriginal) => {
  const actual = await importOriginal();
  return {
    ...actual,
    initReactI18next: {
      type: '3rdParty',
      init: vi.fn(),
    },
    useTranslation: () => ({
      t: (key) => {
        const mockDict = {
          'nav.language': 'Language',
          'chat.title': 'AI Chatbot',
          'chat.placeholder': 'Describe your symptoms...',
          'chat.send': 'Send',
          'common.disclaimer': 'Test Disclaimer',
          'symptoms.readAloud': 'Read Aloud'
        };
        return mockDict[key] || key; // returns the key itself as a fallback if missing
      },
      i18n: {
        language: 'en',
        changeLanguage: vi.fn(),
      },
    }),
  };
});

import Chatbot from '../pages/Chatbot';

describe('Multilingual UI & Fallback Tests', () => {
  it('renders chatbot UI with mocked English translations', () => {
    render(
      <BrowserRouter>
        <Chatbot />
      </BrowserRouter>
    );

    // Assert that the translated title is present
    expect(screen.getByText('AI Chatbot')).toBeInTheDocument();
    
    // Assert placeholder translation
    expect(screen.getByPlaceholderText('Describe your symptoms...')).toBeInTheDocument();
  });

  it('renders the fallback text if a key is missing', () => {
    render(
      <BrowserRouter>
        <Chatbot />
      </BrowserRouter>
    );

    // For missing keys like 'chat.q1', it should fallback to rendering 'chat.q1'
    expect(screen.getByText('chat.q1')).toBeInTheDocument();
  });

  it('preserves the user text input exactly as typed (no premature normalization)', () => {
    render(
      <BrowserRouter>
        <Chatbot />
      </BrowserRouter>
    );

    const input = screen.getByPlaceholderText('Describe your symptoms...');
    
    // Type Telugu text
    fireEvent.change(input, { target: { value: 'నాకు జ్వరం ఉంది' } });
    expect(input.value).toBe('నాకు జ్వరం ఉంది');
    
    // Type Hindi text
    fireEvent.change(input, { target: { value: 'मुझे बुखार है' } });
    expect(input.value).toBe('मुझे बुखार है');
  });
});
