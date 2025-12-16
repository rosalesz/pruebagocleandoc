describe('File Upload and Processing', () => {
  beforeEach(() => {
    const email = `user-${Date.now()}@example.com`;
    const password = 'SecurePass123!';
    cy.registerUser(email, password, 'Test Company');

    // Create a project
    cy.get('button').contains('Nuevo Proyecto').click();
    cy.get('input[placeholder="Nombre del proyecto"]').type('Upload Test');
    cy.get('button').contains('Crear').click();
  });

  it('should show file upload area', () => {
    cy.contains('h2', 'Procesar Archivo').should('be.visible');
    cy.contains('Arrastra tu archivo aquí').should('be.visible');
  });

  it('should reject invalid file format', () => {
    const fileName = 'test.txt';
    
    cy.get('input[type="file"]').selectFile({
      contents: 'dummy content',
      fileName: fileName,
      mimeType: 'text/plain',
    }, { force: true });

    cy.contains('Formato no válido').should('be.visible');
  });

  it('should accept CSV file', () => {
    const csvContent = 'name,email,age\nJohn,john@example.com,30\nJane,jane@example.com,28';
    
    cy.get('input[type="file"]').selectFile({
      contents: csvContent,
      fileName: 'data.csv',
      mimeType: 'text/csv',
    }, { force: true });

    // Should show upload progress
    cy.contains('Subiendo').should('be.visible');
    
    // Should redirect to results
    cy.url({ timeout: 10000 }).should('include', '/results/');
  });

  it('should show error for oversized file', () => {
    // Este test es difícil de simular en Cypress por tamaño
    // Se recomienda mock en lugar de archivo real
    cy.intercept('POST', '/api/v1/processing/start', {
      statusCode: 400,
      body: { detail: 'Archivo excede límite para plan' }
    }).as('uploadFailed');

    cy.get('input[type="file"]').selectFile({
      contents: 'x'.repeat(1000000),
      fileName: 'large.csv',
      mimeType: 'text/csv',
    }, { force: true });

    cy.contains('excede límite').should('be.visible');
  });

  it('should display drag and drop feedback', () => {
    const dropZone = cy.contains('Arrastra tu archivo aquí').parent();
    
    dropZone.trigger('dragover', { dataTransfer: { dropEffect: 'copy' } });
    dropZone.should('have.class', 'border-blue-500');
  });
});
