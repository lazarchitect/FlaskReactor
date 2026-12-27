import React from "react";

let [color1, color2] = ["rgb(76 76 76)","rgb(186 177 14)"];

export default function InhibitSVG({}) {
    return <>
        <circle className="torusSVGBody inhibit" fill="none" stroke={color1} strokeWidth="5" />
        <circle className="torusSVGBody inhibit" fill="none" stroke={color2} strokeWidth="5" strokeDasharray="8 8"/>
    </>
}

