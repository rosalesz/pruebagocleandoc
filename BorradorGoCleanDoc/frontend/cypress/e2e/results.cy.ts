describe('Results and Reports', () => {
  beforeEach(() => {
    const email = `user-${Date.now()}@example.com`;
    const password = 'SecurePass123!';
    cy.registerUser(email, password, 'Test Company');

    // Create project
    cy.get('button').contains('Nuevo Proyecto').click();
    cy.get('input[placeholder="Nombre del proyecto"]').type('Results Test');
    cy.get('button').contains('Crear').click();
  });

  it('should display loading state during processing', () => {
    cy.intercept('GET', '/api/v1/processing/results/*', (req) => {
      req.reply({
        statusCode: 400,
        body: { detail: 'Job aún no ha completado' }
      });
    });

    const csvContent = 'name,email\nJohn,john@example.com';
    cy.get('input[type="file"]').selectFile({
      contents: csvContent,
      fileName: 'data.csv',
      mimeType: 'text/csv',
    }, { force: true });

    cy.contains('Procesando archivo').should('be.visible');
  });

  it('should display KPI cards on completion', () => {
    cy.intercept('GET', '/api/v1/processing/results/*', {
      statusCode: 200,
      body: {
        job_id: 'test-job-123',
        processing_time_seconds: 15,
        data_quality_score: 95.5,
        records_processed: 1000,
        records_valid: 950,
        records_with_issues: 50,
        agent_stats: {},
        roi: {
          savings_usd: 2500,
          roi_multiplier: 12.5,
          time_manual_processing_hours: 8,
          time_saved_hours: 7.5,
          cost_manual_processing_usd: 400,
          cost_goclean_usd: 200
        },
        download_links: {
          cleaned_data: '/download/cleaned.csv',
          report_pdf: '/download/report.pdf',
          report_excel: '/download/report.xlsx'
        }
      }
    }).as('getResults');

    cy.contains('Procesar Archivo').parent().within(() => {
      const csvContent = 'name,email\nJohn,john@example.com';
      cy.get('input[type="file"]').selectFile({
        contents: csvContent,
        fileName: 'data.csv',
        mimeType: 'text/csv',
      }, { force: true });
    });

    cy.contains('Score de Calidad').should('be.visible');
    cy.contains('95.5').should('be.visible');
    cy.contains('1,000').should('be.visible');
    cy.contains('$2,500').should('be.visible');
  });

  it('should show download buttons', () => {
    cy.intercept('GET', '/api/v1/processing/results/*', {
      statusCode: 200,
      body: {
        job_id: 'test-job-123',
        processing_time_seconds: 15,
        data_quality_score: 95.5,
        records_processed: 1000,
        records_valid: 950,
        records_with_issues: 50,
        agent_stats: {},
        roi: {
          savings_usd: 2500,
          roi_multiplier: 12.5,
          time_manual_processing_hours: 8,
          time_saved_hours: 7.5,
          cost_manual_processing_usd: 400,
          cost_goclean_usd: 200
        },
        download_links: {
          cleaned_data: '/download/cleaned.csv',
          report_pdf: '/download/report.pdf',
          report_excel: '/download/report.xlsx'
        }
      }
    });

    // Mock the results page being visited directly
    cy.visit('/results/test-job-123', {
      onBeforeLoad: (win) => {
        win.localStorage.setItem('access_token', 'fake-token');
        win.localStorage.setItem('refresh_token', 'fake-refresh-token');
      }
    });

    cy.contains('Datos Limpios').should('be.visible');
    cy.contains('Reporte (PDF)').should('be.visible');
    cy.contains('Reporte (Excel)').should('be.visible');
  });

  it('should display agent breakdown', () => {
    cy.intercept('GET', '/api/v1/processing/results/*', {
      statusCode: 200,
      body: {
        job_id: 'test-job-123',
        processing_time_seconds: 15,
        data_quality_score: 95.5,
        records_processed: 1000,
        records_valid: 950,
        records_with_issues: 50,
        agent_stats: {
          validator: { status: 'success', duration_seconds: 2, records_processed: 1000 },
          deduplicator: { status: 'success', duration_seconds: 3, records_processed: 950 },
          normalizer: { status: 'success', duration_seconds: 4, records_processed: 950 },
        },
        roi: {
          savings_usd: 2500,
          roi_multiplier: 12.5,
          time_manual_processing_hours: 8,
          time_saved_hours: 7.5,
          cost_manual_processing_usd: 400,
          cost_goclean_usd: 200
        },
        download_links: {}
      }
    });

    cy.visit('/results/test-job-123', {
      onBeforeLoad: (win) => {
        win.localStorage.setItem('access_token', 'fake-token');
      }
    });

    cy.contains('Detalles por Agente').should('be.visible');
    cy.contains('validator').should('be.visible');
    cy.contains('deduplicator').should('be.visible');
  });
});
