import React from "react";

const colorMap = {
    "red": "rgb(224 0 0 / 0.85)",
    "blue": "rgb(0 0 224 / 0.85)"
}

const pathSteps = " M 1 50 \
                           l 0 -49 \
                           l 99 0 \
                           l 0 50 \
                           l -9 0 \
                           a 30 30 50 0 0 -80 0 \
                           l -9 0";

export function HotspotSVG({color}) {
    let isPlayer2 = color === payload.game.player2_color;
    console.log(payload.game.player2_color);
    return (
        <svg className="quadTileHotspot" xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'
             fill={colorMap[color] || color} stroke="none" strokeWidth="1">
            <path d={pathSteps} transform={isPlayer2 ? "scale(1,-1) translate(0,-101)" : ""}/>
        </svg>
    );
}


