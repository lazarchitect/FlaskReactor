import {useDrop} from "react-dnd";
import {Torus} from "./Torus";
import {sendMoveUpdate} from "./quadSocket";
import {useContext} from "react";
import {QuadContext} from "../../roots/quadGameRoot";

export function useTorusDrop(targetTileData){

    const {setBoardstate} = useContext(QuadContext);

    return useDrop({
        accept: 'Torus',
        collect: (monitor) => ({
            isOver: monitor.isOver(),
            sourceTileData: monitor.getItem()
        }),
        drop: ((sourceTileData) => {

            if (!isValidMove(sourceTileData, targetTileData)) return;

            setBoardstate((current) => tempDisplayMove(current, sourceTileData, targetTileData));
            sendMoveUpdate(sourceTileData, targetTileData);

        })
    })
}
export function isValidMove(sourceTileData, targetTileData) {

    let manhattanDistance = Math.abs(sourceTileData.row - targetTileData.row) + Math.abs(sourceTileData.col - targetTileData.col);
    let targetTorusMods = targetTileData.torus?.mods;
    let sourceTorusMods = sourceTileData.torus?.mods;

    let isDiagonalDistance = manhattanDistance === 2 && sourceTileData.row !== targetTileData.row && sourceTileData.col !== targetTileData.col;
    let hasMoveDiagonal = sourceTorusMods.includes("Move Diagonal");

    let targetIsAllyHotspot = targetTileData.mods.includes("Hotspot_" + sourceTileData.torus.color);
    let isValidDistance = manhattanDistance === 1 || (hasMoveDiagonal && isDiagonalDistance); // normal moves are exactly 1 orthogonal tile only (exceptions are Move Diagonal, F2S, Centerpult?)
    let isJumpTooHigh = (targetTileData.elevation - sourceTileData.elevation) > 1; // jump up 1 tile but not more than that
    let isBlockedByAlly = ("torus" in targetTileData && targetTileData.torus.color === sourceTileData.torus.color); // Also you don't have Scavenger+
    let isTargetRuined = "torus" in targetTileData && targetTileData.mods.includes("Ruined"); // Acidic, Bombs/Smart Bombs
    let targetTorusIsJumpProof = "torus" in targetTileData && targetTorusMods.includes("Jump Proof");
    // other checks will consider if a bunker is present or if the moving torus has Climb Tile, Move Diagonal, F2S, etc

    if (targetIsAllyHotspot && !isBlockedByAlly) return true;

    return isValidDistance && !isBlockedByAlly && !isJumpTooHigh && !isTargetRuined && !targetTorusIsJumpProof;
}

/** Quickly and responsively display a move locally before the round trip to the server updates the board.
 *  Every level is copied into a new memory spot to avoid bad React unexpected behaviors.
 *  If the server detects any discrepancy in the boardstate, it should blast out the reverted boardstate in a few millis. */
function tempDisplayMove(current, sourceTileData, targetTileData) {

    const deepcopy = structuredClone(current);

    const sourceTile = deepcopy[sourceTileData.row][sourceTileData.col];
    const targetTile = deepcopy[targetTileData.row][targetTileData.col];

    targetTile.torus = sourceTile.torus;
    delete sourceTile.torus;

    return deepcopy;
}