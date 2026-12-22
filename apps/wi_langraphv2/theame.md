# Next Candidate — UI Theme & Design System (`theme.md`)

> Use this document as context when generating new Flask/Jinja2 templates or pages for **Next Candidate** so every view shares the exact same look, feel, and structure.

---

## 1. Brand Identity
- **App Name:** Next Candidate
- **Tagline:** Help's You Prepare with your Next Candidate Hire
- **Tone & Copy Rules:**
  - Keep UI copy minimal, calm, and focused on recruiting preparation.
  - **Do not** mention underlying tech stacks, frameworks, or AI vendor/library names anywhere in the visible UI.
- **Logo Mark:** `32px × 32px` rounded square (`rounded-lg`), `bg-indigo-600`, Lucide `sparkles` icon (`w-4 h-4 text-white`), subtle glow `shadow-lg shadow-indigo-500/20`.

---

## 2. Color Palette

| Token | Value / Tailwind Class | Usage |
|---|---|---|
| **Background (Canvas)** | `#09090b` | Page `body` background |
| **Header / Footer Surface** | `bg-[#09090b]/80` / `bg-[#09090b]/50` | Translucent chrome with `backdrop-blur-xl` |
| **Card Surface (Primary)** | `bg-zinc-900/80` | Main content cards, loading card |
| **Card Surface (Secondary)** | `bg-zinc-900/60` | Supporting cards, side-by-side panels |
| **Input / Chip Surface** | `bg-zinc-900/90` / `bg-zinc-900/70` | Prompt shell, example chips, role badge |
| **Border (Default)** | `border-zinc-800` | Primary cards, inputs, badges |
| **Border (Subtle)** | `border-zinc-800/70` / `border-zinc-800/60` | Header, footer, secondary cards |
| **Text (Primary)** | `#f4f4f5` / `text-white` | Headings, brand title, emphasized text |
| **Text (Body)** | `text-zinc-300` | Paragraphs, bullet lists |
| **Text (Muted)** | `text-zinc-400` / `text-zinc-500` | Subtitles, placeholders, labels, footer |
| **Accent (Primary)** | `indigo-600` (`hover:indigo-500`) | Primary buttons, logo mark, icon accents |
| **Accent (Glow / Focus)** | `rgba(99, 102, 241, 0.14)` | Input focus ring, top radial ambient glow |
| **Status (Ready)** | `bg-emerald-400` | Pulsing status dot in header |

---

## 3. Background Design (Global Signature)
Always keep this exact ambient grid + radial glow on the `body` element:

```css
body {
    background-color: #09090b;
    color: #f4f4f5;
    background-image:
        radial-gradient(circle at 50% 0%, rgba(99, 102, 241, 0.08) 0%, transparent 45%),
        linear-gradient(to right, rgba(255, 255, 255, 0.02) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(255, 255, 255, 0.02) 1px, transparent 1px);
    background-size: 100% 100%, 40px 40px, 40px 40px;
}

Template Inheritance Rule (IMPORTANT):
- Every new page MUST start with {% extends "base.html" %} and only populate {% block title %}, {% block head_content %}, {% block content %}, and {% block scripts %}.
- Do NOT recreate the <html>, <head>, <body>, <header>, <footer>, global background CSS, Tailwind config, or Lucide CDN script—these are already inherited from base.html.
