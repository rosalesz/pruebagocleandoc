describe('Project Management', () => {
  beforeEach(() => {
    const email = `user-${Date.now()}@example.com`;
    const password = 'SecurePass123!';
    cy.registerUser(email, password, 'Test Company');
  });

  it('should create a new project', () => {
    cy.get('button').contains('Nuevo Proyecto').click();
    cy.get('input[placeholder="Nombre del proyecto"]').type('Test Project');
    cy.get('button').contains('Crear').click();
    cy.contains('Test Project').should('be.visible');
  });

  it('should display list of projects', () => {
    // Create first project
    cy.get('button').contains('Nuevo Proyecto').click();
    cy.get('input[placeholder="Nombre del proyecto"]').type('Project 1');
    cy.get('button').contains('Crear').click();

    // Create second project
    cy.get('button').contains('Nuevo Proyecto').click();
    cy.get('input[placeholder="Nombre del proyecto"]').type('Project 2');
    cy.get('button').contains('Crear').click();

    cy.contains('Project 1').should('be.visible');
    cy.contains('Project 2').should('be.visible');
  });

  it('should select a project', () => {
    cy.get('button').contains('Nuevo Proyecto').click();
    cy.get('input[placeholder="Nombre del proyecto"]').type('Selected Project');
    cy.get('button').contains('Crear').click();

    cy.contains('Selected Project').click();
    cy.contains('h2', 'Procesar Archivo').should('be.visible');
  });

  it('should delete a project', () => {
    cy.get('button').contains('Nuevo Proyecto').click();
    cy.get('input[placeholder="Nombre del proyecto"]').type('Delete Me');
    cy.get('button').contains('Crear').click();

    cy.contains('Delete Me').within(() => {
      cy.get('button').click();
    });

    cy.on('window:confirm', () => true);
    cy.contains('Delete Me').should('not.exist');
  });
});
