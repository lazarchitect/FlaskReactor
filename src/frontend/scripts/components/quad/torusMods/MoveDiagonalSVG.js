import React from 'react';

let fillColor = 'rgb(152 152 152 / 0.9)';
let strokeColor = '#424242';

export default function MoveDiagonalSVG() {
    return <g>
        {arrow(-45)}
        {arrow(-135)}
        {arrow(135)}
        {arrow(45)}
    </g>
}

function arrow(degrees) {
    return <path fill={fillColor} stroke={strokeColor}
        style={{transformOrigin: "48% 48%", transform: `rotate(${degrees}deg) translateY(-15px)`}}
        d="M 48 0 l -10 10 l 8 0 l 0 12 l 4 0 l 0 -12 l 8 0 l -10 -10"
    />
}