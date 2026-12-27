import React from "react";
import GrowQuadSVG from "./GrowQuadSVG";
import InhibitSVG from "./InhibitSVG";
import MoveDiagonalSVG from "./MoveDiagonalSVG";

export function TorusModContainer({mods}) {

    return mods.map(mod => {
        let [modTitle, count] = mod.split("_");
        switch (modTitle) {
            case "Jump Proof": return <circle key={mod} className='torusSVGBody torusSVGJumpProof' />
            case "Grow Quadradius": return <GrowQuadSVG key={mod} count={count} />
            case "Inhibit": return <InhibitSVG key={mod} count={count} />
            case "Move Diagonal": return <MoveDiagonalSVG key={mod} />
        }
    });
}