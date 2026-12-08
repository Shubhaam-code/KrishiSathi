# KrishiSathi Frontend (React + TypeScript + Vite)

Initialized with **React 19**, **TypeScript**, and **Vite**, including the reusable UI component library in [`src/components/common/`](./src/components/common/README.md) (Issue #40).

## Quick Start

```bash
cd frontend
npm install
npm run dev
```

## Available Scripts

- `npm run dev` — Start Vite dev server on `http://localhost:5173` (proxies `/api` to `http://127.0.0.1:8000`)
- `npm run build` — Run TypeScript typechecking (`tsc -b`) and build production bundle (`vite build`)
- `npm run lint` — Run `oxlint` across the frontend codebase
- `npm run preview` — Preview the production build locally
