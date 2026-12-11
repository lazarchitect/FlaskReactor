import React from "react";
import {HotspotSVG} from "./HotspotSVG";
import {BankruptSVG} from "./BankruptSVG";

export function ModContainer({mods}) {

    return mods.map(mod => {
        let [modTitle, color] = mod.split("_");
        switch (modTitle) {
            case "Hotspot":  return <HotspotSVG  key={mod} color={color}/>;
            case "Bankrupt": return <BankruptSVG key={mod} color={color}/>;
        }
    });
}