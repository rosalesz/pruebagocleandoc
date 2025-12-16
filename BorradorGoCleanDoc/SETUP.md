# 🚀 Guía Completa de Setup - GoCleanDoc

## Prerequisitos

### Sistema Operativo
- Windows 10+ / macOS / Linux
- Git instalado
- 4GB RAM mínimo, 8GB recomendado
- 10GB espacio en disco

### Software Requerido

#### Windows
```bash
# 1. Descargar e instalar:
- Python 3.11+ (https://www.python.org/downloads/)
  ✓ Marcar "Add Python to PATH" durante instalación
- Node.js 18+ (https://nodejs.org/)
- Docker Desktop (https://www.docker.com/products/docker-desktop)
- PostgreSQL 15 (https://www.postgresql.org/download/windows/)
- Git (https://git-scm.com/download/win)

# 2. Verificar instalaciones
python --version        # Python 3.11.x
node --version         # v18.x.x
npm --version          # 9.x.x
docker --version       # Docker version xx.xx.x
```

#### macOS
```bash
# Con Homebrew (instalar desde https://brew.sh/)
brew install python@3.11 node postgresql docker
brew install --cask docker

# Verificar
python3 --version
node --version
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install -y python3.11 python3.11-venv nodejs postgresql docker.io docker-compose

# Verificar
python3 --version
node --version
docker --version
```

---

## 📁 Estructura del Proyecto

