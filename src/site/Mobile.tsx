export const cvPath = "/Om-Dhande-CV.pdf";
export const linkedIn = "https://www.linkedin.com/in/om-dhande/";
export const email = "omdhande@outlook.com";
const github = "https://github.com/Infosuii";

export function Crest() {
  return (
    <svg viewBox="0 0 60 60" fill="currentColor" aria-hidden="true" className="crest">
      <path d="M3 32A27.1 27.1 0 0 1 55 19C38 2 16 13 3 32Z"/><path d="M3.5 36C18 18 35 14 51 20C28 18 27 40 8 46Q4.8 42 3.5 36Z"/>
      <path d="M10 48C25 46 35 20 56 23Q57 27 57 32C42 24 35 55 15 52Z"/><path d="M19.8 55C37 54 44 32 56.6 35A27 27 0 0 1 19.8 55Z"/>
    </svg>
  );
}

export function Mobile() {
  return (
    <main className="mobile">
      <Crest/>
      <h1>Om Dhande</h1>
      <p>This website isn’t available on mobile. Open it on a computer to see my projects.</p>
      <nav aria-label="Contact">
        <a href={cvPath}>View CV</a><a href={`mailto:${email}`}>Email</a><a href={linkedIn}>LinkedIn</a><a href={github}>GitHub</a>
      </nav>
    </main>
  );
}
