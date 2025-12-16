// Login command
Cypress.Commands.add('login', (email: string, password: string) => {
  cy.visit('/');
  cy.contains('Sign In').click();
  cy.get('input[type="email"]').type(email);
  cy.get('input[type="password"]').type(password);
  cy.contains('button', 'Sign In').click();
  cy.url().should('include', '/dashboard');
});

Cypress.Commands.add('logout', () => {
  cy.contains('button', 'Logout').click();
  cy.url().should('eq', `${Cypress.config().baseUrl}/`);
});

Cypress.Commands.add('registerUser', (email: string, password: string, company: string) => {
  cy.visit('/');
  cy.contains('Get Started').click();
  cy.get('input[type="email"]').type(email);
  cy.get('input[type="password"]').type(password);
  cy.get('input[placeholder*="company"]').type(company);
  cy.contains('button', 'Create Account').click();
  cy.url().should('include', '/dashboard');
});

declare global {
  namespace Cypress {
    interface Chainable {
      login(email: string, password: string): Chainable<void>;
      logout(): Chainable<void>;
      registerUser(email: string, password: string, company: string): Chainable<void>;
    }
  }
}
