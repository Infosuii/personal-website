import { createRoot } from "react-dom/client";
import "../index.css";
import { Mobile } from "./Mobile";
import "./site.css";

// Phones get a short note, and none of the scene is downloaded.
const phone = matchMedia("(pointer: coarse) and (max-width: 767px), (pointer: coarse) and (max-height: 500px)").matches;
const root = createRoot(document.getElementById("root")!);

if (phone) root.render(<Mobile/>);
else void import("./Site").then(({ Site }) => root.render(<Site/>));
