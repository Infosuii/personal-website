import { Check, Copy } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { film } from "../film/on";
import { email } from "./Mobile";

/** The address with a copy button. If the browser won't allow copying, it selects the text instead. */
export function Email() {
  const address = useRef<HTMLAnchorElement>(null), timer = useRef<number>(undefined);
  const [said, setSaid] = useState("");
  useEffect(() => () => clearTimeout(timer.current), []);
  async function copy() {
    try { await navigator.clipboard.writeText(email); setSaid("Copied"); }
    catch { if (address.current) getSelection()?.selectAllChildren(address.current); setSaid("Press copy"); }
    clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setSaid(""), 2400);
  }
  return (
    <p className="email">
      <a ref={address} href={`mailto:${email}`}>{email}</a>
      <button type="button" onClick={copy} aria-label="Copy email address">{said === "Copied" ? <Check size={16} aria-hidden="true"/> : <Copy size={16} aria-hidden="true"/>} {said || "Copy"}</button>
      <span className="sr-only" role="status">{said}</span>
    </p>
  );
}

export type Block = { title: string; text: (string | { id: string; text: string })[] };

export const about: { intro: string; blocks: Block[]; site: Block[] } = {
  intro: "I’m Om Dhande, a first-year Computer Science MEng student at UCL and a researcher at Nexus Labs. My main interests are AI engineering and quantitative finance.",
  blocks: [
    { title: "Between hackathons", text: ["I build the tools my team uses at the next one. I lead development of ", { id: "claudhino", text: "Claudhino" }, ", which runs teams of coding agents, and I wrote Hack Design’s visual review tools."] },
    { title: "Leading a team", text: ["For Cambridge Battlecode I led four of us through more than 250 versions of ", { id: "doomsday", text: "DOOMSDAY" }, ". We peaked at 5th in the UK and 41st in the world, out of 831 ranked teams by the end of the season."] },
    { title: "Mistral Vibe Hackathon", text: ["Four of us built ", { id: "gambit", text: "GAMBIT" }, " in a day in London and won Best Use of the Voxtral API for the calls you make to its five leaders."] },
    { title: "G-Research London Quant Challenge", text: ["I wrote a bot that traded pairs of assets when their prices drifted apart. We placed in the top ten in all three rounds and the top five in one."] },
    { title: "Trading", text: ["I started trading shares at school about three years ago. Now I’m in UCL’s Trading Society and Hedge Fund, and I built the portfolio optimiser for ", { id: "mandate", text: "Mandate" }, ", an AI investment committee for UK charities."] },
    { title: "Wilson’s Grammar School", text: ["Gold in both the Intermediate and Senior UKMT Maths Challenges, and silver in the British Physics Olympiad."] },
    { title: "Away from the screen", text: ["I swim, play badminton and go hiking. I’m also into games and animation, which is how I ended up spending so much time thinking about grass."] },
    { title: "Why the wind", text: ["In Ghost of Tsushima you pick a spot on the map, put the map away and watch which way the grass bends. It’s one of my favourite ways a game has ever given me directions."] },
  ],
  site: film ? [
    { title: "The places", text: ["All of them are modelled in Blender by Python scripts, from the castle down to the fishing rods in the boats. No model or texture was downloaded."] },
    { title: "The film", text: ["Every place and every flight is filmed at 2560 by 1440 and plays at 60 frames a second. When you stop, the picture still leans a little with your pointer, nearer things more than distant ones."] },
    { title: "The flights", text: ["They run as you scroll, forwards or back. None of them cuts to the next scene. An ember burns through the picture, a lake closes over the lens, and a drop of rain holds the next place upside down until you fall into it."] },
    { title: "The ink", text: ["Ink mode isn’t a second film. While the picture plays, a shader redraws it in brush strokes and pools of wash, and leaves anything red alone."] },
  ] : [
    { title: "The grass", text: ["Every blade is its own curve, bent by one shared wind. Three levels of detail keep up to about 170,000 of them moving at once."] },
    { title: "The models", text: ["Python scripts build the pagoda, the castle, the birds and every leaf in Blender, then bake the soft shadows into them. All of it together is under 3 MB."] },
    { title: "The ink", text: ["Ink mode isn’t a filter over a photo. The same scene is lit again for paper, then a shader groups it into brush strokes and pools of wash, and leaves anything red alone."] },
    { title: "The camera", text: ["Each flight is one smooth line that skims the ground, climbs over the hill and dives into the next place. A script measures every one of them for jolts."] },
  ],
};
