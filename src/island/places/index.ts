import type { Place } from "../places";
import { scaffold } from "./claudhino";
import { riders } from "./cysense";
import { beacons } from "./doomsday";
import { about, home } from "./ends";
import { capital } from "./gambit";
import { college } from "./grove";
import { terraces } from "./jane";

export const places: Record<string, Place> = { home, about, beacons, scaffold, capital, terraces, riders, college, maple: home };
