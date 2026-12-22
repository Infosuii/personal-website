import { readFileSync } from "node:fs";
import { fileURLToPath, URL } from "node:url";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import { defineConfig, type Plugin } from "vite";

const here = (path: string) => fileURLToPath(new URL(path, import.meta.url));
const escape = (s: string) => s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

/** Puts the catalogue into the page itself, for search engines and anyone without JavaScript. */
const plainText = (): Plugin => ({
  name: "plain-text",
  transformIndexHtml(html) {
    if (!html.includes("<!-- projects -->")) return html;
    const projects = JSON.parse(readFileSync(here("./content/projects.json"), "utf8")) as { title: string; url: string; line?: string; summary: string }[];
    const person = {
      "@context": "https://schema.org", "@type": "Person", name: "Om Dhande", url: "https://omdhande.pages.dev/", email: "mailto:omdhande@outlook.com",
      affiliation: [{ "@type": "CollegeOrUniversity", name: "University College London" }, { "@type": "Organization", name: "Nexus Labs" }],
      sameAs: ["https://github.com/Infosuii", "https://www.linkedin.com/in/om-dhande/"],
    };
    const list = projects.map(p => `<li><a href="${escape(p.url)}">${escape(p.title)}</a>: ${escape(p.line ?? p.summary)}</li>`).join("");
    return html
      .replace("<!-- projects -->", `<script type="application/ld+json">${JSON.stringify(person).replace(/</g, "\\u003c")}</script>`)
      .replace('<div id="root"></div>', `<div id="root"></div>\n    <noscript><h1>Om Dhande</h1><p>UCL computer science student and a researcher at Nexus Labs. This site needs JavaScript, but here are the essentials.</p><p><a href="/Om-Dhande-CV.pdf">CV</a> <a href="mailto:omdhande@outlook.com">omdhande@outlook.com</a> <a href="https://github.com/Infosuii">GitHub</a> <a href="https://www.linkedin.com/in/om-dhande/">LinkedIn</a></p><ul>${list}</ul></noscript>`);
  },
});

export default defineConfig({
  plugins: [react(), tailwindcss(), plainText()],
  build: {
    // The scene is one deliberate download behind the loading screen.
    chunkSizeWarningLimit: 700,
    rolldownOptions: {
      output: {
        // Keep Three's stable geometry/math library cacheable across artwork edits.
        codeSplitting: { groups: [{ name: "three-core", test: /\/three\/build\/three\.core\.js$/ }] },
      },
    },
  },
  resolve: { alias: { "@": here("./src") } },
});
