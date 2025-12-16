# Testing Guide for GoCleanDoc

## Overview

GoCleanDoc tiene una suite de tests completa que cubre:

- **Unit Tests**: Agentes, servicios, utilidades
- **Integration Tests**: API endpoints, flujos completos
- **E2E Tests**: Flujos de usuario en el navegador

## Backend Testing

### Ejecutar todos los tests

\`\`\`bash
cd backend
pytest tests/ -v
\`\`\`

### Ejecutar tests específicos

\`\`\`bash
# Solo tests de autenticación
pytest tests/test_auth.py -v

# Solo tests de agentes
pytest tests/test_agents.py -v

# Con cobertura
pytest tests/ --cov=app --cov-report=html
\`\`\`

### Fixtures Disponibles

- `sample_data`: DataFrame con datos de prueba
- `auth_token`: Token JWT válido
- `project_id`: ID de proyecto creado
- `db`: Sesión de base de datos

## Frontend Testing

### E2E Tests con Cypress

\`\`\`bash
cd frontend

# Modo interactivo
npm run e2e

# Modo headless (CI/CD)
npm run e2e:headless
\`\`\`

### Ejecutar tests específicos

\`\`\`bash
# Solo tests de autenticación
npx cypress run --spec "cypress/e2e/auth.cy.ts"

# Especificar navegador
npx cypress run --browser chrome
\`\`\`

### Component Tests

\`\`\`bash
npm run test

# Con cobertura
npm run test -- --coverage

# Watch mode
npm run test -- --watch
\`\`\`

## Coverage Reports

### Backend

\`\`\`bash
cd backend
pytest tests/ --cov=app --cov-report=html
open htmlcov/index.html
\`\`\`

### Frontend

\`\`\`bash
cd frontend
npm run test -- --coverage
open coverage/index.html
\`\`\`

## CI/CD Pipeline

En GitHub Actions, usamos:

1. Backend tests: Python 3.11 + pytest
2. Frontend tests: Node 18 + Cypress + Vitest
3. Code coverage: Codecov integration

Ver `.github/workflows/tests.yml`

## Best Practices

### Para escribir tests

1. **Aislamiento**: Cada test es independiente
2. **Descriptivo**: Los nombres describen qué se prueba
3. **Limpieza**: Setup y teardown adecuados
4. **Fixtures**: Reutilizar datos comunes
5. **Mocks**: Mockear APIs externas

### Ejemplo de test bien escrito

\`\`\`typescript
describe('Feature X', () => {
  // Setup
  beforeEach(() => {
    cy.login(email, password);
  });

  // Limpieza
  afterEach(() => {
    cy.logout();
  });

  // Test descriptivo
  it('should do X when Y happens', () => {
    // Arrange
    cy.get('[data-testid="input"]').type('test');

    // Act
    cy.get('[data-testid="button"]').click();

    // Assert
    cy.contains('Success').should('be.visible');
  });
});
\`\`\`

## Troubleshooting

### Cypress timeout
- Aumentar timeout: `cy.get(..., { timeout: 10000 })`
- Debugg: `cy.debug()`

### Backend test failures
- Clear DB: `pytest --cache-clear`
- Verbose output: `-vv` flag

### Coverage gaps
- Ejecutar con `--cov-report=term-missing`
- Revisar qué líneas no están cubiertas

## Recursos

- [Cypress Documentation](https://docs.cypress.io)
- [Pytest Documentation](https://docs.pytest.org)
- [Testing Library Best Practices](https://testing-library.com/docs)
