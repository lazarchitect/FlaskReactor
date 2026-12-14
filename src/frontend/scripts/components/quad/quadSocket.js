import {webSocketConnect} from "../common/SocketConnection";

let socket = null;

let yourTurn = payload.username === payload.game.active_player;

export function isYourTurn() {
    return yourTurn;
}

export function sendMoveUpdate(sourceCoords, targetCoords){
    const message = {
        "username": payload.username,
        "src": sourceCoords,
        "dest": targetCoords
    }
    socket.sendUpdate(message);
}

// powerName is like "Orbic Rehash" or "Acidic:Column", server will take it from there.
export function sendPowerActivation(torusCoords, powerName){
    const message = {
        "request": "invoke",
        "power": powerName,
        "coords": torusCoords
    }
    socket.sendUpdate(message);
}

export function quadSocketConnect(setBoardstate, setLegendState) {

    socket = webSocketConnect({
        path: "/quad",
        onMessage: (messageEvent) => {

            const data = JSON.parse(messageEvent.data);

            if (data.command === "update") {
                setStatus(determineStatus(data));
                setBoardstate(data.newBoardstate);
                setLegendState((curr) => ({
                    ...curr,
                    orb_countdown: data.newLegendState.orb_countdown,
                    turn_counter: data.newLegendState.turn_counter,
                    player1_count: data.newLegendState.player1_count,
                    player2_count: data.newLegendState.player2_count
                }));
                yourTurn = payload.username === data.active_player;
            }
            if (data.command === "invokePower") {
                setBoardstate(data.newBoardstate);
                console.log(data);
                // invocations can impact more than just the boardstate
                if (data.legendUpdate) {
                    setLegendState((curr) => ({
                    ...curr,
                    playerPowers: data.newLegendState.playerPowers, // TODO untested
                    player1_count: data.newLegendState.player1_count,
                    player2_count: data.newLegendState.player2_count
                }));
                }
            }

            if (data.command === "updatePowers") {
                setLegendState((curr) => ({
                    ...curr,
                    playerPowers: data.newLegendState.playerPowers
                }));
            }
            else if (data.command === "initialize") {
                setStatus(determineStatus(data));
            }
            else if (data.command === "info"){
                console.log(data);
            }
            else if (data.command === "endGame") {
                setStatus(determineStatus(data))
            }
            else if (data.command === "error") {
                alert(data.message);
            }
        }
    });
}

function determineStatus(data){
    let status = "";
    if(data.gameEnded) {
        status += "Game ended";
        if(data.winner == null)
            status += " in a tie."
        else {
            const loser = (payload.game.player1 === data.winner ? payload.game.player2 : payload.game.player1);
            if (data.winner === payload.username) status += " in Victory! You win!";
            else if (payload.username === loser)  status += " in defeat. You lose...";
            else status += ". Winner was " + data.winner;
        }
        return status;
    }
    switch(payload.username) {
        case data.active_player:
            status += "Your turn. ";
            break;
        case data.inactive_player:
            status += "Waiting for opponent... ";
            break;
        default:
            status += "spectating. ";
    }
    return status;
}

function setStatus(status){
    document.getElementById('status').innerHTML = status;
}
