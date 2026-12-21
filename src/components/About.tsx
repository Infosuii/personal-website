import { ArrowDown, ArrowUp, ArrowUpRight, Check, Copy, Download, Layers } from "lucide-react";
import { Tabs } from "radix-ui";
import { useEffect, useRef, useState } from "react";
import { profile, projects } from "../projects";

export const cvPath = "/Om-Dhande-CV.pdf";
export const linkedIn = "https://www.linkedin.com/in/om-dhande/";
const email = "omdhande@outlook.com";

function ProjectLink({ id, children }: { id: string; children: string }) {
  const project = projects.find(project => project.id === id);
  return project ? <a href={`#${id}`}>{project.title}</a> : children;
}

function Contact() {
  const address = useRef<HTMLAnchorElement>(null);
  const timer = useRef<number>(undefined);
  const [feedback, setFeedback] = useState("");
  useEffect(() => () => window.clearTimeout(timer.current), []);

  async function copyEmail() {
    try {
      await navigator.clipboard.writeText(email);
      setFeedback("Copied");
    } catch {
      // Leave the address ready for a manual copy if the browser denies clipboard access.
      if (address.current) window.getSelection()?.selectAllChildren(address.current);
      setFeedback("Copy manually");
    }
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setFeedback(""), 2400);
  }

  return (
    <div className="contact">
      <h3 className="technical">Get in touch</h3>
      <address className="contact-email">
        <a ref={address} href={`mailto:${email}`}>{email}</a>
        <button type="button" onClick={copyEmail} aria-label="Copy email address">
          {feedback === "Copied" ? <Check size={15} aria-hidden="true" /> : <Copy size={15} aria-hidden="true" />}
          {feedback || "Copy"}
        </button>
        <span className="sr-only" role="status">{feedback}</span>
      </address>
      <div className="profile-links">
        <a className="ink-link" href={cvPath} download>Download CV <Download aria-hidden="true" size={15} /></a>
        <a className="ink-link" href={linkedIn}>LinkedIn <ArrowUpRight aria-hidden="true" size={16} /></a>
        <a className="ink-link" href={profile}>GitHub <ArrowUpRight aria-hidden="true" size={16} /></a>
      </div>
    </div>
  );
}

export function About({ openBehind }: { openBehind: () => void }) {
  const root = useRef<HTMLDivElement>(null);
  const [cue, setCue] = useState<"more" | "top" | null>(null);

  function story() {
    return root.current!.querySelector<HTMLElement>('.about-story[data-state="active"]')!;
  }

  useEffect(() => {
    const el = root.current!;
    function measure() {
      const panel = story();
      const end = panel.scrollHeight - panel.clientHeight;
      setCue(end <= 1 ? null : panel.scrollTop >= end - 1 ? "top" : "more");
    }
    // Radix hides inactive panels. A tab change or a rotation resizes the active one.
    const sizes = new ResizeObserver(measure);
    el.querySelectorAll(".about-story").forEach(panel => sizes.observe(panel));
    el.addEventListener("scroll", measure, true);
    return () => {
      sizes.disconnect();
      el.removeEventListener("scroll", measure, true);
    };
  }, []);

  function read() {
    const panel = story();
    panel.scrollTop = cue === "top" ? 0 : panel.scrollTop + panel.clientHeight * .84;
  }

  return (
    <Tabs.Root ref={root} className="copy about-copy" defaultValue="profile" data-cue={cue}>
      <div className="about-title">
        <h2 id="about-heading">About me</h2>
        <button type="button" className="behind-link" aria-haspopup="dialog" onClick={openBehind}>
          <Layers size={16} aria-hidden="true"/> Behind this website
        </button>
      </div>
      <div className="about-tabs technical">
        <Tabs.List aria-label="About Om">
          <Tabs.Trigger value="profile">Profile</Tabs.Trigger>
          <Tabs.Trigger value="highlights">Highlights</Tabs.Trigger>
          <Tabs.Trigger value="interests">Beyond code</Tabs.Trigger>
        </Tabs.List>
        {cue && <button className="read-cue" type="button" onClick={read}
          aria-label={cue === "top" ? "Top of this tab" : "More of this tab"}>
          <span>{cue}</span>
          {cue === "top" ? <ArrowUp size={15} aria-hidden="true"/> : <ArrowDown size={15} aria-hidden="true"/>}
        </button>}
      </div>
      <Tabs.Content className="about-story" value="profile">
        <p>
          I’m Om Dhande, a first-year Computer Science MEng student at UCL and a researcher
          at Nexus Labs. My main interests are AI engineering and quantitative finance.
        </p>
        <p>
          Between hackathons, I build the tools my team uses at the next one. I lead
          development of <ProjectLink id="claudhino">Claudhino</ProjectLink>, which runs teams of coding
          agents. Versions after v5 are closed source. I also wrote Hack Design’s visual
          review tools and used them to test this site.
        </p>
        <p>
          For Cambridge Battlecode, I led a team of four through more than 250 versions of
          our strategy bot, <ProjectLink id="doomsday">DOOMSDAY</ProjectLink>. We peaked at
          fifth in the UK and 41st worldwide.
        </p>
        <p>
          I started trading shares at school. Since then, I’ve written a pairs trading bot
          for G-Research’s London Quant Challenge and built the portfolio optimiser for{" "}
          <ProjectLink id="mandate">Mandate</ProjectLink>, an AI investment committee for UK charities.
        </p>
      </Tabs.Content>
      <Tabs.Content className="about-story" value="highlights">
        <dl className="highlights">
          <dt>Mistral Vibe Hackathon</dt>
          <dd>
            Four of us built <ProjectLink id="gambit">GAMBIT</ProjectLink> in a day in London.
            We won Best Use of the Voxtral API for the calls you make to the game’s five leaders.
          </dd>
          <dt>Cambridge Battlecode</dt>
          <dd>
            <ProjectLink id="doomsday">DOOMSDAY</ProjectLink> peaked at 5th in the UK and
            41st worldwide. The season ended with 831 ranked teams, 195 of them in the UK.
          </dd>
          <dt>G-Research London Quant Challenge</dt>
          <dd>
            I wrote a bot that traded pairs of assets when their prices drifted apart.
            We placed in the top ten in all three rounds and the top five in one.
          </dd>
          <dt>Wilson’s Grammar School</dt>
          <dd>I won gold in both the Intermediate and Senior UKMT Maths Challenges and silver in the British Physics Olympiad.</dd>
        </dl>
      </Tabs.Content>
      <Tabs.Content className="about-story" value="interests">
        <p>
          I started trading shares while I was still at school, about three years ago.
          These days I’m part of UCL’s Trading Society and UCL Hedge Fund. I’m in the AI Society too.
        </p>
        <p>
          I swim, play badminton and go hiking. I’m also into games and animation, which is
          how I ended up spending so much time thinking about grass.
        </p>
        <p>
          In <em>Ghost of Tsushima</em>, you can pick a spot on the map, put the map away
          and watch which way the grass bends. It’s one of my favourite ways a game has
          ever given me directions.
        </p>
        <p>
          I wanted to try something like that in a browser. I knew I’d keep adding projects
          and didn’t fancy painting a new mountain every time I finished one, so they all
          share the same lake. You could’ve clicked About to get here, but I hope you{" "}
          <a href="#home">took the boat</a>.
        </p>
      </Tabs.Content>
      <Contact />
    </Tabs.Root>
  );
}
