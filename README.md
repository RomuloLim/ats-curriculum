# ATS Curriculum

Gera currículos em PDF otimizados para ATS (Applicant Tracking Systems) e
valida currículos existentes (PDF/DOCX) contra um conjunto de regras de
compatibilidade com ATS.

## Estrutura

```
backend/    API em FastAPI (geração de PDF + validador ATS)
frontend/   SPA em React + Vite + TypeScript
```

## Rodando localmente

### Backend

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

Testes:

```bash
pytest
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Acesse `http://localhost:5173`. Em desenvolvimento, o Vite faz proxy de
`/api` para `http://localhost:8000` (veja `frontend/vite.config.ts`).

### Docker Compose

```bash
docker compose up --build
```

Backend em `http://localhost:8000`, frontend em `http://localhost:5173`.

## Gerador de currículo

Endpoints:

- `POST /api/resume/preview` — recebe o JSON do currículo, retorna o HTML renderizado.
- `POST /api/resume/generate` — recebe o JSON do currículo, retorna o PDF para download.

O formato de entrada (`ResumeData`, ver `backend/app/schemas/resume.py`) é um
superconjunto do formato original combinado com o usuário — todos os campos
novos são opcionais, então um JSON já existente continua funcionando:

```json
{
  "name": "RÔMULO LIMA FONSECA",
  "title": "Software Developer",
  "email": "romulo.lf123@gmail.com",
  "phone_display": "+55 (85) 99272-5107",
  "location": "Ceará, Brazil",
  "summary": "...",
  "skills": [{ "group": "Programming Languages", "items": ["PHP", "JavaScript"] }],
  "experience": [{ "role": "...", "company": "...", "date": "...", "bullets": ["..."] }],
  "projects": [{ "title": "...", "stack": "...", "bullets": ["..."] }],
  "education": [{ "title": "...", "subtitle": "...", "date": "..." }],
  "languages": [{ "name": "...", "level": "...", "note": "..." }],
  "locale": "en",
  "labels": {}
}
```

Campos adicionais em relação ao formato original (todos opcionais):

- `locale`: `"en"` ou `"pt-BR"` — escolhe os títulos padrão das seções (Experience/Experiência, etc.), sobrescrevíveis via `labels`.
- `certifications`: lista de `{ title, issuer, date }`.
- `links`: lista genérica de `{ label, url }` para perfis extras (Stack Overflow, portfólio, etc.).
- `location` em itens de `experience`/`education`.

O template HTML/PDF segue boas práticas de compatibilidade com ATS: layout
em coluna única, sem tabelas, sem imagens/ícones, títulos de seção padrão e
texto sempre selecionável (nunca renderizado como imagem).

## Validador ATS

- `POST /api/ats/validate` (multipart, campo `file`) — aceita PDF ou DOCX,
  extrai o texto e roda um conjunto de regras heurísticas (contato,
  seções padrão, imagens, tabelas, layout em colunas, tamanho, bullet
  points, métricas quantificáveis, caracteres corrompidos). Retorna uma
  pontuação de 0 a 100 e o detalhe de cada verificação.

Rodando localmente, sem depender de nenhum serviço externo/LLM.
