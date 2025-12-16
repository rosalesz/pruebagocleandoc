describe('Authentication Flow', () => {
  beforeEach(() => {
    cy.visit('/');
  });

  it('should display landing page with auth options', () => {
    cy.contains('GoCleanDoc').should('be.visible');
    cy.contains('Sign In').should('be.visible');
    cy.contains('Get Started').should('be.visible');
  });

  it('should register a new user', () => {
    const email = `user-${Date.now()}@example.com`;
    const password = 'SecurePass123!';
    const company = 'Test Company';

    cy.registerUser(email, password, company);
    cy.get('h1').contains('Dashboard').should('be.visible');
  });

  it('should login with valid credentials', () => {
    const email = 'test@example.com';
    const password = 'TestPassword123!';

    // First register
    cy.registerUser(email, password, 'Test Org');

    // Then logout
    cy.logout();

    // Then login
    cy.login(email, password);
    cy.get('h1').contains('Dashboard').should('be.visible');
  });

  it('should show error on invalid credentials', () => {
    cy.contains('Sign In').click();
    cy.get('input[type="email"]').type('invalid@example.com');
    cy.get('input[type="password"]').type('WrongPassword');
    cy.contains('button', 'Sign In').click();
    cy.contains('invalid').should('be.visible');
  });

  it('should persist session after refresh', () => {
    const email = `user-${Date.now()}@example.com`;
    const password = 'SecurePass123!';

    cy.registerUser(email, password, 'Test Company');
    cy.reload();
    cy.get('h1').contains('Dashboard').should('be.visible');
  });

  it('should logout successfully', () => {
    const email = `user-${Date.now()}@example.com`;
    const password = 'SecurePass123!';

    cy.registerUser(email, password, 'Test Company');
    cy.logout();
    cy.contains('Get Started').should('be.visible');
  });
});
