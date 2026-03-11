# Agent Web Frontend

A modern web application for AI agents and conversations, built with React, TypeScript, and Tailwind CSS.

## Tech Stack

- **React 19.2.0** - Latest version with new features
- **TypeScript 5.9.3** - Type safety and better DX
- **Tailwind CSS 4.2.1** - Latest utility-first CSS framework
- **Vite 7.3.1** - Next-generation frontend tooling
- **React Router DOM** - Client-side routing
- **Axios** - HTTP client
- **Zustand** - Lightweight state management

## Project Structure

```
src/
├── components/     # Reusable UI components
│   └── Layout.tsx
├── pages/         # Page components
│   ├── HomePage.tsx
│   ├── ChatPage.tsx
│   ├── AgentPage.tsx
│   └── SettingsPage.tsx
├── services/      # API services
│   ├── api.ts
│   ├── agentService.ts
│   └── chatService.ts
├── stores/        # State management (Zustand)
├── types/         # TypeScript type definitions
│   └── index.ts
├── utils/         # Utility functions
├── hooks/         # Custom React hooks
├── App.tsx
├── main.tsx
└── index.css
```

## Getting Started

### Installation

```bash
npm install
```

### Development

```bash
npm run dev
```

The application will be available at `http://localhost:5173`

### Build

```bash
npm run build
```

### Preview

```bash
npm run preview
```

## Configuration

Create a `.env` file in the root directory:

```env
VITE_API_URL=http://localhost:8000
```

## Features

- 🚀 Modern React with latest features
- 🎨 Tailwind CSS for styling
- 📱 Responsive design
- 🔒 Type-safe with TypeScript
- 🛣️ Client-side routing with React Router
- 📡 API integration with Axios
- 🗃️ State management with Zustand

## Available Pages

- **Home** (`/`) - Dashboard with statistics
- **Chat** (`/chat`) - Chat interface for conversations
- **Agents** (`/agents`) - Agent management
- **Settings** (`/settings`) - Application settings

## License

MIT
