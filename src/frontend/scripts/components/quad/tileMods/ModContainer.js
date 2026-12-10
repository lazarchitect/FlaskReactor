import React from "react";
import {HotspotSVG} from "./HotspotSVG";

export function ModContainer({mods}) {

    return mods.map(mod => {
        let [modTitle, color] = mod.split("_");
        if (modTitle === "Hotspot"){
            return <HotspotSVG key={mod} color={color}/>
        }
    });
}