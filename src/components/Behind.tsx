import { ChevronsLeftRight } from "lucide-react";
import { Tabs } from "radix-ui";
import { useState } from "react";
import { Dialog } from "./Gallery";

const layers = [
  {
    id: "field", tab: "Maple", title: "Growing the maple",
    before: "Bare mesh", after: "Foliage", split: 61,
    detail: "I drew the main branches as curves in 3D. Three.js joins rings of vertices along each curve, tapering them from trunk to twig.",
    note: "GPU instancing lets me draw thousands of leaf clusters and grass tufts from a handful of shapes. A GLSL shader bends them as your pointer crosses the field.",
  },
  {
    id: "water", tab: "Water", title: "Under the sail",
    before: "No reflection", after: "Reflection", split: 47,
    detail: "Look below the red sail. A second camera mirrors the scene across the lake. The water shader bends that reflection around the boat’s wake and the ripples you make with your pointer.",
    note: "Only a strip of the mirrored view reaches the water. The renderer skips the rest and draws the reflection at 55% of the main view’s width and height.",
  },
  {
    id: "shore", tab: "Shore", title: "A new shore for each project",
    before: "Mountains", after: "Ink painting", split: 67,
    detail: "The Chess960 knight is a flat painting. I used an image model for this shore and Python to fit the ink to the waterline. The boat is a 3D model, so the two move at different speeds as you sail past.",
    note: "The lake paintings only load when you leave the field. In a 1080p desktop test, the optimised site loaded 0.98 MB on arrival, down from 4.64 MB.",
  },
];

function Comparison({ layer }: { layer: typeof layers[number] }) {
  const [split, setSplit] = useState(layer.split);
  const [error, setError] = useState(false);
  const label = `Compare ${layer.before.toLowerCase()} and ${layer.after.toLowerCase()}`;
  return (
    <figure>
      <div className="layer-compare">
        {error ? <p role="alert">This comparison couldn’t load. <button onClick={() => setError(false)}>Retry</button></p> : <>
          <img src={`/scene/${layer.id}-after.webp`} alt={layer.after} onError={() => setError(true)} />
          <img src={`/scene/${layer.id}-before.webp`} alt={layer.before} onError={() => setError(true)}
            style={{ clipPath: `inset(0 ${100 - split}% 0 0)` }}/>
          <span className="layer-divider" style={{left:`${split}%`}} aria-hidden="true">
            <ChevronsLeftRight size={22}/>
          </span>
          <input type="range" min={0} max={100} value={split}
            aria-label={label} aria-valuetext={`${split}% ${layer.before}, ${100 - split}% ${layer.after}`}
            onChange={e => setSplit(e.currentTarget.valueAsNumber)}/>
        </>}
      </div>
      <figcaption className="technical">
        <span>{layer.before}</span><span>{layer.after}</span>
      </figcaption>
    </figure>
  );
}

export function Behind({ close }: { close: () => void }) {
  return (
    <Dialog title="Behind this website" close={close} className="behind">
      <Tabs.Root defaultValue="field">
        <div className="layer-switch">
          <Tabs.List className="technical" aria-label="Rendering layers">
            {layers.map(layer => <Tabs.Trigger key={layer.id} value={layer.id}>{layer.tab}</Tabs.Trigger>)}
          </Tabs.List>
          <span>Drag the red line to compare the layers.</span>
        </div>
        {layers.map(layer => (
          <Tabs.Content key={layer.id} value={layer.id} className="layer-story">
            <Comparison layer={layer}/>
            <div>
              <h3>{layer.title}</h3>
              <p>{layer.detail}</p>
              <p>{layer.note}</p>
            </div>
          </Tabs.Content>
        ))}
      </Tabs.Root>
    </Dialog>
  );
}
