#!/bin/bash

echo "🧪 GoCleanDoc Testing Suite"
echo "============================"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Backend tests
echo -e "\n${YELLOW}1. Running Backend Unit Tests...${NC}"
cd backend
pytest tests/ -v --cov=app --cov-report=html
if [ $? -ne 0 ]; then
  echo -e "${RED}Backend tests failed!${NC}"
  exit 1
fi
echo -e "${GREEN}✓ Backend tests passed${NC}"
cd ..

# Frontend E2E tests
echo -e "\n${YELLOW}2. Running Frontend E2E Tests...${NC}"
cd frontend

# Check if Cypress is installed
if ! command -v npx &> /dev/null; then
  echo "Installing dependencies..."
  npm install
fi

# Run Cypress tests
npx cypress run --headless
if [ $? -ne 0 ]; then
  echo -e "${RED}Cypress E2E tests failed!${NC}"
  exit 1
fi
echo -e "${GREEN}✓ Cypress E2E tests passed${NC}"

# Component tests
echo -e "\n${YELLOW}3. Running Frontend Component Tests...${NC}"
npm run test
if [ $? -ne 0 ]; then
  echo -e "${RED}Component tests failed!${NC}"
  exit 1
fi
echo -e "${GREEN}✓ Component tests passed${NC}"

cd ..

echo -e "\n${GREEN}✅ All tests passed successfully!${NC}"
