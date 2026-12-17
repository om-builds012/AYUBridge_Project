import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { StatusBadge } from '../components/StatusBadge';
import { AuthProvider } from '../context/AuthContext';
import { LandingPage } from '../pages/LandingPage';
import { AuthPage } from '../pages/AuthPage';
import { TerminologyExplorerPage } from '../pages/TerminologyExplorerPage';

describe('AYUBridge Frontend Tests', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.restoreAllMocks();
  });

  it('renders LandingPage with AYUBridge branding and Team CodeVeda footer', () => {
    render(
      <AuthProvider>
        <MemoryRouter>
          <LandingPage />
        </MemoryRouter>
      </AuthProvider>
    );

    expect(screen.getAllByText(/AYU/i).length).toBeGreaterThan(0);
    expect(screen.getByText(/Bridging Traditional Indian Medicine with Digital Healthcare/i)).toBeInTheDocument();
    expect(screen.getByText(/Team CodeVeda · Yukti Hackathon 2026/i)).toBeInTheDocument();
    expect(screen.getByText(/AISSMS Institute of Information Technology/i)).toBeInTheDocument();
  });

  it('renders all four StatusBadge states clearly', () => {
    render(
      <div>
        <StatusBadge status="validated" />
        <StatusBadge status="partial" />
        <StatusBadge status="unmapped" />
        <StatusBadge status="unverified" />
      </div>
    );
    expect(screen.getByText('Validated')).toBeInTheDocument();
    expect(screen.getByText('Partial')).toBeInTheDocument();
    expect(screen.getByText('Unmapped')).toBeInTheDocument();
    expect(screen.getByText('Unverified')).toBeInTheDocument();
  });

  it('switches between Sign In and Create Account tabs on AuthPage', () => {
    render(
      <AuthProvider>
        <MemoryRouter>
          <AuthPage />
        </MemoryRouter>
      </AuthProvider>
    );

    expect(screen.getByText(/Access AYUBridge Workspace/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Create Account/i }));
    expect(screen.getByText(/Register Healthcare Account/i)).toBeInTheDocument();
  });

  it('renders terminology search results from mocked API in TerminologyExplorerPage', async () => {
    const mockFetch = vi.fn().mockImplementation((url: string) => {
      if (url.includes('/api/health')) {
        return Promise.resolve({
          ok: true,
          json: async () => ({
            status: 'healthy',
            service: 'AYUBridge',
            environment: 'test',
            timestamp: '2026-12-16T00:00:00Z',
            database: { connected: true, terminology_records: 19, mapping_relationships: 12 },
            integrations: { who_icd11_mode: 'demo_mode', namaste_mode: 'illustrative_demo_dataset' },
            phi_storage: 'none',
          }),
        });
      }
      return Promise.resolve({
        ok: true,
        json: async () => ({
          items: [
            {
              id: 1,
              terminology_name: 'NAMASTE',
              system_code: 'NAMASTE',
              medical_term: 'Jwara (Febrile Disorder Pattern)',
              native_term: 'ज्वर',
              system_branch: 'Ayurveda',
              terminology_code: 'DEMO-NAM-AYU-001',
              mapped_code: 'DEMO-TM2-DIS-101',
              mapped_term: 'Traditional Medicine Febrile Disorder (TM2)',
              mapping_status: 'validated',
              source: 'Illustrative NAMASTE Demonstration Dataset',
              source_url: '',
              description: 'Systemic febrile presentation',
              synonyms: [],
              is_demo_data: true,
              is_live_api: false,
              disclaimer: 'Demo only',
            },
          ],
          total: 1,
          page: 1,
          page_size: 8,
          total_pages: 1,
          data_mode: 'demo',
          disclaimer: 'Demo mode',
        }),
      });
    });

    vi.stubGlobal('fetch', mockFetch);

    render(
      <AuthProvider>
        <MemoryRouter>
          <TerminologyExplorerPage />
        </MemoryRouter>
      </AuthProvider>
    );

    await waitFor(() => {
      expect(screen.getByText('DEMO-NAM-AYU-001')).toBeInTheDocument();
      expect(screen.getByText('Jwara (Febrile Disorder Pattern)')).toBeInTheDocument();
    });
  });
});
