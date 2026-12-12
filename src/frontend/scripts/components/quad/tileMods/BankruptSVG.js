import React from "react";

const colorMap = {
    "red": "rgb(224 0 0 / 0.6)",
    "blue": "rgb(0 0 224 / 0.5)"
}

export function BankruptSVG({color}) {
    let isPlayer2 = color === payload.game.player2_color;
    let bars = Array(8).fill(0).map((_, index) =>
        <rect key={index} className="quadTileBankruptRod" y={6 + (index * 12)}/>
    );
    return (
        <svg mod="bankrupt" className="quadTileTop" xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'
                fill={colorMap[color] || color} transform={isPlayer2 ? "rotate(90)": ""}>
            {bars}
        </svg>
    );
}