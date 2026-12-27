import json
import logging
from datetime import datetime
from random import randint

from tornado.websocket import WebSocketHandler

from backend.services.quad.quadUtils import getTorusMod
from src.backend.pgdb import getPgdb
from src.backend.services.quad.Power import Power
from src.backend.services.quad.invoker import invokePower
from src.backend.services.quad.quadUtils import findEmptyLocation
from src.backend.utils import generateId, isEmpty, updateAll

# keys are gameIds. values are lists of connection details {socketId, connection} to inform of updates.
clientConnections = dict()

def getQuadSocketConnections():
	return clientConnections

def deleteConnection(gameId, socketId):
	gameConnectionList = clientConnections[gameId]
	for conn in gameConnectionList:
		if conn['id'] == socketId:
			gameConnectionList.remove(conn)
			return


def determineMaxOrbs(turn_number, boardstate):

	maxOrbs = 2 # default at start of game
	maxOrbs += min(int(turn_number / 20), 6) # game length factor

	# possible upgrade - increase orb spawn chance when fewer tori are left
	# maxOrbs += emptyTileCount(boardstate) - 32 # sparser board factor

	return maxOrbs


def validMove(sourceCoords, targetCoords):
	""" Server side move validation, in case of tricksters.
	Manhattan distance, elevation +1 or less, target tile is empty or has enemy, is not acid-melted, etc.
	See the same logic on front end side.
	Also, TODO we need to check that the user sending this move is actually the owner of the sourceTile torus!"""
	return True


class QuadHandler(WebSocketHandler):

	# this fn is required due to Flask/Tornado rejecting unspecified origins as Forbidden
	# unless we allow it explicitly
	def check_origin(self, origin):
		return True

	def initialize(self):
		self.pgdb = getPgdb()

	def open(self, *args: str, **kwargs: str):
		self.socketId = "socket"+ str(generateId())[:8]
		logging.info("quadSocket opened: " + self.socketId)

	def on_message(self, message):

		fields = json.loads(message) # message structure comes in as JSON from frontend

		request = fields['request']

		if request == "subscribe":
			self.handleSubscribe(fields)

		# after subscribing, we should be authenticating
		elif hasattr(self, "ws_token") == False or fields.get('ws_token') != self.ws_token:
			self.write_message({
				"command": "error",
				"message": "auth error! invalid ws_token for user"
			})
			return

		elif request == "update":
			self.handleUpdate(fields)

		elif request == "invoke":
			self.handleInvoke(fields)

	def on_close(self):
		if not hasattr(self, "gameId"):
			print("quadSocket was not subscribed? not sure why this would happen")
			return

		deleteConnection(self.gameId, self.socketId)
		logging.info("quadSocket closed: " + self.socketId)

	def handleUpdate(self, fields):

		gameId = fields['gameId']
		username = fields['username']

		# performance issue to do a DB read every single move? maybe just have them send what we need?
		game = self.pgdb.getQuadradiusGame(gameId)

		# HANDLING MOVE LOGIC: modify game.boardstate based on src and dest. Destroy torus at target when appropriate.

		sourceCoords = fields['src']
		targetCoords = fields['dest']

		sourceRow, sourceCol = fields['src']['row'], fields['src']['col']
		targetRow, targetCol = fields['dest']['row'], fields['dest']['col']

		sourceTile = game.boardstate[sourceRow][sourceCol]
		targetTile = game.boardstate[targetRow][targetCol]

		if not validMove(sourceCoords, targetCoords):
			return

		playerPowers = {game.player1: game.player1_powers,game.player2: game.player2_powers}.get(username)

		movingTorusNotInhibited = getTorusMod("Inhibit", sourceTile['torus']['mods']) is None

		# if target tile has an Orb, consume it, provided Inhibit mod is not present
		if 'orb' in targetTile and movingTorusNotInhibited:
			del targetTile['orb']
			# Create a new power randomly, assign it to the Torus's list of powers.
			# Power specifics cannot be stored in the boardstate, should be sent to each player separately
			power = Power.random()
			torusName = sourceTile['torus']['name']
			playerPowers[torusName] = playerPowers.get(torusName, {})
			torusPowers = playerPowers[torusName]
			torusPowers[power.key] = torusPowers.get(power.key, 0) + 1
			sourceTile['torus']['hasPowers'] = True

		# Bankrupt logic occurs AFTER Orb logic, ensuring the torus is fully bankrupted
		opponentColor = game.player1_color if username == game.player2 else game.player2_color
		if 'Bankrupt_'+opponentColor in targetTile['mods']:
			playerPowers.pop(sourceTile['torus']['name'], None) # default avoids KeyError on non-powered tori
			sourceTile['torus']['hasPowers'] = False

		if 'torus' in targetTile:
			# scrub the record of that torus from the opponent's powers
			opponentName = game.player1 if username == game.player2 else game.player2
			opponentPowers = {game.player1: game.player1_powers,game.player2: game.player2_powers}.get(opponentName)
			crushedTorusName = targetTile['torus']['name']
			opponentPowers.pop(crushedTorusName, None)

			if opponentName == game.player1: game.player1_count -= 1
			elif opponentName == game.player2: game.player2_count -= 1

		# execute the move. copy torus over to target and then remove source one. any existing torus at target is wiped out.
		targetTile['torus'] = sourceTile['torus']
		del sourceTile['torus']

		newTurnNumber = game.turn_number + 1

		newOrbCountdown = game.orb_countdown - 1
		if newOrbCountdown == 0:
			newOrbCountdown = 8
			maxOrbs = determineMaxOrbs(game.turn_number, game.boardstate)
			orbSpawnLocations = [findEmptyLocation(game.boardstate) for _ in range(randint(1, maxOrbs))]
			for orbSpawn in orbSpawnLocations:
				game.boardstate[orbSpawn[1]][orbSpawn[0]]["orb"] = True

		# players should receive power updates after orb captures or Torus captures.
		self.write_message(json.dumps({
			"command": "updatePowers",
			"newLegendState": {"playerPowers": playerPowers, "turn_number": newTurnNumber, "orb_countdown": newOrbCountdown}
		}))

		newActivePlayer = game.player1 if game.active_player == game.player2 else game.player2
		newInactivePlayer = game.player1 if game.active_player == game.player1 else game.player2

		messageToSubscribers = {
			"command": "update",
			"newLegendState": {
				"turn_number": newTurnNumber, "orb_countdown": newOrbCountdown,
				"player1_count": game.player1_count, "player2_count": game.player2_count
		    },
			"newBoardstate": game.boardstate,
			"active_player": newActivePlayer,
			"inactive_player": newInactivePlayer
		}

		updateAll(clientConnections[fields['gameId']], messageToSubscribers)

		self.pgdb.updateQuadradiusGame(game.boardstate, newActivePlayer, datetime.now(), newTurnNumber, newOrbCountdown, game.player1_powers, game.player2_powers, game.player1_count, game.player2_count, gameId)

		if game.player1_count == 0 or game.player2_count == 0:
			isTie = game.player1_count == 0 and game.player2_count == 0
			outcome = "Tie" if isTie else "Win"
			# there must be a way to refactor the following...
			winner = None if isTie else (game.player1 if game.player1_count > 0 else game.player2)
			loser =  None if isTie else (game.player2 if game.player1_count > 0 else game.player1)
			messageToSubscribers = {
				"command": "endGame",
				"gameEnded": True,
				"outcome": outcome,
				"winner": winner,
				"loser": loser,
				"active_player": None
			}
			updateAll(clientConnections[fields['gameId']], messageToSubscribers)
			self.pgdb.endQuadradiusGame(game.boardstate, datetime.now(), winner, gameId)

	def handleSubscribe(self, fields: dict):

		connectionDetails = {
			"id": self.socketId,
			"conn": self.ws_connection
		}

		# gameId is given to the frontend by Flask in the payload
		try:
			gameId = fields['gameId']
		except KeyError:
			self.write_message({
				"command": "error",
				"message": "server did not receive a game ID from the client",
				"details": str(connectionDetails)
			})
			return

		if isEmpty(fields.get('ws_token')):
			self.write_message({
				"command": "info",
				"message": "server did not receive a ws_token from the client",
				"details": str(connectionDetails)
			})

		else:
			# used for authentication during updates
			self.ws_token = fields['ws_token']

		#used for easy search during later deletion
		self.gameId = gameId

		if gameId not in clientConnections:
			clientConnections[gameId] = [connectionDetails]
		else:
			clientConnections[gameId].append(connectionDetails)

		game = self.pgdb.getQuadradiusGame(gameId)

		self.write_message({
			"command": "initialize",
			"gameEnded": game.completed,
			"winner": game.winner,
			"active_player": game.active_player,
			"inactive_player": game.player1 if game.active_player == game.player2 else game.player2,
			"contents": str(self.socketId) + " subscribed to gameId " + gameId
		})

	def handleInvoke(self, fields):

		gameId = fields['gameId']

		power = Power.unpackFromKey(fields['power'])
		coords = fields['coords']
		game = self.pgdb.getQuadradiusGame(gameId)

		# NOTE FOR AFTER TESTING IS DONE - powers about to be invoked should be removed from that torus's list,
		# and this change should be tracked in the DB. No special treatment for 2x

		result = invokePower(power, coords, game)

		messageToSubscribers = {
			"command": "invokePower",
			"newBoardstate": game.boardstate,
			"power": fields['power'],
			"results": result
			# TODO newLegendState details, like updated torus counts when powers destroy tori
			# TODO for 2x: need to send its action and count here but not the power names, so others can see it happened. We should send the coords of affected tile so front end can handle each player specifically
		}

		updateAll(clientConnections[gameId], messageToSubscribers)
		self.pgdb.trackQuadradiusPowerInvocation(game.boardstate, game.player1_powers, game.player2_powers, game.player1_count, game.player2_count, gameId)

