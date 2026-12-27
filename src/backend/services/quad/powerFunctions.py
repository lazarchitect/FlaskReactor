import random

from backend.services.quad.quadConstants import TOTAL_ROWS, TOTAL_COLS
from backend.services.quad.quadUtils import *
from backend.services.quad.PowerContext import PowerContext
from backend.services.quad.quadUtils import combinePowers


def raiseTile(ctxt: PowerContext):
	tile = ctxt.tile
	if tile['elevation'] != 5:
		tile['elevation'] += 1

def lowerTile(ctxt: PowerContext):
	tile = ctxt.tile
	if tile['elevation'] != 1:
		tile['elevation'] -= 1

def plateau(ctxt: PowerContext):
	row, col, size, boardstate = ctxt.row, ctxt.col, ctxt.size, ctxt.boardstate

	for affectedRow, affectedCol in radialTiles(row, col, size):
		boardstate[affectedRow][affectedCol]['elevation'] = 5

def moat(ctxt: PowerContext):
	row, col, size, boardstate = ctxt.row, ctxt.col, ctxt.size, ctxt.boardstate

	for affectedRow, affectedCol in radialTiles(row, col, size):
		boardstate[affectedRow][affectedCol]['elevation'] = 1
	boardstate[row][col]['elevation'] = 5

def wall(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate

	for affectedRow, affectedCol in rcrFn(row, col, size):
		boardstate[affectedRow][affectedCol]['elevation'] = 5

def trench(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate

	for affectedRow, affectedCol in rcrFn(row, col, size):
		boardstate[affectedRow][affectedCol]['elevation'] = 1

def invert(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate

	for affectedRow, affectedCol in rcrFn(row, col, size):
		affectedTile = boardstate[affectedRow][affectedCol]
		currElevation = affectedTile['elevation']
		affectedTile['elevation'] = 6 - currElevation

def dredge(ctxt: PowerContext):
	""" this power cares about who is casting it. """
	row, col, size, rcrFn, boardstate, activeColor  = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate, ctxt.activeColor

	for affectedRow, affectedCol in rcrFn(row, col, size):
		affectedTile = boardstate[affectedRow][affectedCol]
		if 'torus' in affectedTile:
			torus = affectedTile['torus']
			if torus['color'] == activeColor:
				affectedTile['elevation'] = 5
			else:
				affectedTile['elevation'] = 1

def refurb(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate

	for affectedRow, affectedCol in rcrFn(row, col, size):
		affectedTile = boardstate[affectedRow][affectedCol]
		affectedTile['mods'] = []

def bankrupt(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate, activeColor = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate, ctxt.activeColor
	# Bulk of the bankrupt logic occurs upon tile move, we just set the mod here
	# TODO this is untested and not supported on UI yet
	qualifiedName = "Bankrupt_" + activeColor
	for affectedRow, affectedCol in rcrFn(row, col, size):
		affectedTile = boardstate[affectedRow][affectedCol]
		if 'torus' not in affectedTile and qualifiedName not in affectedTile['mods']:
			affectedTile['mods'].append(qualifiedName)

def hotspot(ctxt: PowerContext):
	row, col, boardstate, activeColor = ctxt.row, ctxt.col, ctxt.boardstate, ctxt.activeColor
	qualifiedName = "Hotspot_" + activeColor
	tileMods = boardstate[row][col]['mods']
	if qualifiedName not in tileMods:
		tileMods.append(qualifiedName)

def destroy(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate, activeColor = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate, ctxt.activeColor

	for affectedRow, affectedCol in rcrFn(row, col, size):
		affectedTile = boardstate[affectedRow][affectedCol]
		if 'torus' in affectedTile:
			torus = affectedTile['torus']
			if torus['color'] != activeColor:
				# TODO any time a Torus is killed, its powers should be removed from list of player powers (Destroy, Acidic, Bombs, Smart Bombs, Kamikaze as well)
				# removeTorusPowersFromList(torus['name'], player1Powers, player2Powers)
				del affectedTile['torus']

def kamikaze(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate, activeColor = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate, ctxt.activeColor

	for affectedRow, affectedCol in rcrFn(row, col, size):
		affectedTile = boardstate[affectedRow][affectedCol]
		if 'torus' in affectedTile:
			del affectedTile['torus']

def acidic(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate, activeColor = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate, ctxt.activeColor

	for affectedRow, affectedCol in rcrFn(row, col, size):
		affectedTile = boardstate[affectedRow][affectedCol]
		if 'torus' in affectedTile:
			torus = affectedTile['torus']
			if torus['color'] != activeColor:
				del affectedTile['torus']
				affectedTile['mods'] = ['Ruined']

def pilfer(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate, activeColor = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate, ctxt.activeColor

	activePlayerPowers, inactivePlayerPowers = determinePlayerPowers(ctxt)

	originTorus = boardstate[row][col]['torus']
	originTorusName = originTorus['name']

	for affRow, affCol in rcrFn(row, col, size):
		affTile = boardstate[affRow][affCol]
		if 'torus' in affTile and affTile['torus']['color'] != originTorus['color']:
			enemyTorus = affTile['torus']
			enemyTorusName = enemyTorus['name']
			enemyTorusPowers = inactivePlayerPowers.get(enemyTorusName, None)
			if enemyTorusPowers is not None:
				originTorusPowers = activePlayerPowers[originTorusName]
				activePlayerPowers[originTorusName] = combinePowers(originTorusPowers, enemyTorusPowers)

				del inactivePlayerPowers[enemyTorusName]
				enemyTorus['hasPowers'] = False

def inhibit(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate, activeColor = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate, ctxt.activeColor

	for affectedRow, affectedCol in rcrFn(row, col, size):
		affectedTile = boardstate[affectedRow][affectedCol]
		if 'torus' in affectedTile:
			torus = affectedTile['torus']
			if torus['color'] != activeColor:
				torus['mods'].append("Inhibit")

def twoX(ctxt: PowerContext):
	""" get list of powers for this torus. Double the counts. """
	torus = ctxt.tile['torus']
	torusName = torus['name']
	playerPowers = ctxt.player1Powers if torus['color'] == ctxt.player1Color else ctxt.player2Powers
	torusPowers = playerPowers[torusName]
	for k in torusPowers.keys():
		torusPowers[k]*=2

def learn(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate
	activePlayerPowers, _ = determinePlayerPowers(ctxt)

	originTorus = boardstate[row][col]['torus']
	originTorusName = originTorus['name']
	for affectedRow, affectedCol in rcrFn(row, col, size):
		affectedTile = boardstate[affectedRow][affectedCol]
		if 'torus' in affectedTile:
			affectedTorus = affectedTile['torus']
			if affectedTorus != originTorus and affectedTorus['color'] == originTorus['color']:
				affectedTorusPowers = activePlayerPowers.get(affectedTorus['name'], None)
				originTorusPowers = activePlayerPowers.get(originTorusName, {})
				if affectedTorusPowers is not None:
					activePlayerPowers[originTorusName] = combinePowers(affectedTorusPowers, originTorusPowers)

def teach(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate
	activePlayerPowers, _ = determinePlayerPowers(ctxt)

	originTorus = boardstate[row][col]['torus']
	originTorusName = originTorus['name']
	originTorusPowers = activePlayerPowers.get(originTorusName, None)
	for affectedRow, affectedCol in rcrFn(row, col, size):
		affectedTile = boardstate[affectedRow][affectedCol]
		if 'torus' in affectedTile:
			affectedTorus = affectedTile['torus']
			if affectedTorus != originTorus and affectedTorus['color'] == originTorus['color']:
				affectedTorusName = affectedTorus['name']
				affectedTorusPowers = activePlayerPowers.get(affectedTorusName, {}) # empty dict if no powers
				activePlayerPowers[affectedTorusName] = combinePowers(affectedTorusPowers, originTorusPowers)
				affectedTorus['hasPowers'] = True

def beneficiary(ctxt: PowerContext):
	originRow, originCol, boardstate = ctxt.row, ctxt.col, ctxt.boardstate
	activePlayerPowers, _ = determinePlayerPowers(ctxt)

	originTorus = boardstate[originRow][originCol]['torus']
	originTorusName = originTorus['name']

	for row in boardstate:
		for tile in row:
			if 'torus' in tile and tile['torus']['color'] == originTorus['color'] and tile['torus'] != originTorus:
				affectedTorus = tile['torus']
				affectedTorusName = affectedTorus['name']
				affectedTorusPowers = activePlayerPowers.get(affectedTorusName, None)
				if affectedTorusPowers is not None:
					originTorusPowers = activePlayerPowers.get(originTorusName, {})
					activePlayerPowers[originTorusName] = combinePowers(originTorusPowers, affectedTorusPowers)

					del activePlayerPowers[affectedTorusName]
					affectedTorus['hasPowers'] = False

def moveDiagonal(ctxt: PowerContext):
	row, col, boardstate, activeColor = ctxt.row, ctxt.col, ctxt.boardstate, ctxt.activeColor
	activePlayerPowers, _ = determinePlayerPowers(ctxt)
	torus = boardstate[row][col]['torus']
	addModIfNotPresent("Move Diagonal", torus['mods'])

def jumpProof(ctxt: PowerContext):
	row, col, boardstate, activeColor = ctxt.row, ctxt.col, ctxt.boardstate, ctxt.activeColor
	activePlayerPowers, _ = determinePlayerPowers(ctxt)
	torus = boardstate[row][col]['torus']
	addModIfNotPresent("Jump Proof", torus['mods'])

def growQuadradius(ctxt: PowerContext):
	row, col, boardstate, activeColor = ctxt.row, ctxt.col, ctxt.boardstate, ctxt.activeColor
	activePlayerPowers, _ = determinePlayerPowers(ctxt)
	torus = boardstate[row][col]['torus']
	addOrIncrementTorusMod("Grow Quadradius", torus['mods'])

def relocate(ctxt: PowerContext):
	"""Moves the powered torus to a random empty spot on the board."""
	sourceRow, sourceCol, boardstate = ctxt.row, ctxt.col, ctxt.boardstate

	targetCol, targetRow = findEmptyLocation(boardstate)

	targetTile = boardstate[targetRow][targetCol]
	sourceTile = boardstate[sourceRow][sourceCol]
	targetTile['torus'] = sourceTile['torus']
	del sourceTile['torus']

def orbicRehash(ctxt: PowerContext):
	""" For each orb on the board, find that many empty spots, load new orbs there, then remove the original orbs. """
	boardstate = ctxt.boardstate
	oldOrbLocations = getOrbLocations(boardstate)
	for _ in oldOrbLocations:
		newCol, newRow = findEmptyLocation(boardstate)
		boardstate[newRow][newCol]['orb'] = True # NOTE - later, for Orb Spy, we will need orbs to have identifiable powers via mapped ID in DB
	for (oldRow, oldCol) in oldOrbLocations:
		del boardstate[oldRow][oldCol]['orb']

def scramble(ctxt: PowerContext):
	""" For all tiles in RCR area, remove any tori from them, tracking their data and locations.
	Then, for each torus, place it in a random tile in the RCR area which has no torus, orb, or Ruined mod.
	:returns: the tori's source and target locations, so the UI can show the animation."""
	row, col, size, rcrFn, boardstate = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate
	affectedZoneCoords = rcrFn(row, col, size)

	scrambleSourceCoords = [(row,col) for (row,col) in affectedZoneCoords if 'torus' in boardstate[row][col]]
	scrambleTargetCoords = []

	# remove existing tori
	tori = [boardstate[row][col].pop('torus') for (row,col) in scrambleSourceCoords]

	while tori: # not empty
		randomRow, randomCol = random.choice(affectedZoneCoords)
		randomDestTile = boardstate[randomRow][randomCol]
		if 'torus' not in randomDestTile and 'orb' not in randomDestTile and 'Ruined' not in randomDestTile['mods']:
			torus = tori.pop()
			randomDestTile['torus'] = torus
			scrambleTargetCoords.append((torus, (randomRow,randomCol)))

	return {"sources": scrambleSourceCoords, "targets": scrambleTargetCoords} # used for UI animation

def snakeTunneling(ctxt: PowerContext):
	row, col, size, boardstate, activeColor = ctxt.row, ctxt.col, ctxt.size, ctxt.boardstate, ctxt.activeColor
	tunnelCount = size * 10
	tunneledCoords = []
	for tunnelStep in range(tunnelCount):
		tunneledCoords.append((row, col))
		tile = boardstate[row][col]
		tile['elevation'] = 5
		if 'torus' in tile and tile['torus']['color'] != activeColor:
			del tile['torus']
		while True:
			direction = random.choice(["up", "down", "left", "right"])
			newRow, newCol = -1, -1
			match direction:
				case "down":  newRow, newCol = row + 1, col
				case "up":    newRow, newCol = row - 1, col
				case "right": newRow, newCol = row, col + 1
				case "left":  newRow, newCol = row, col - 1
			if not outOfBounds((newRow, newCol)):
				row, col = newRow, newCol
				print(row, col)
				break

	return tunneledCoords

def bombs(ctxt: PowerContext):
	size, boardstate = ctxt.size, ctxt.boardstate
	bombCount = 15 * size

	bombedCoordsList = [(randint(0, TOTAL_ROWS-1), randint(0, TOTAL_COLS-1)) for _ in range(bombCount)]

	for coords in bombedCoordsList:
		randTile = boardstate[coords[0]][coords[1]]
		if 'Ruined' in randTile['mods']:
			pass
		elif randTile['elevation'] != 1:
			randTile['elevation'] -= 1
		else:
			randTile['mods'].append("Ruined")
		randTile.pop('torus', None)
		randTile.pop('orb', None)
	return bombedCoordsList

def smartBombs(ctxt: PowerContext):
	size, boardstate, activeColor = ctxt.size, ctxt.boardstate, ctxt.activeColor
	bombCount = 15 * size

	bombedCoordsList = []

	for i in range(bombCount):
		coords = randint(0, 7), randint(0, 9)
		randTile = boardstate[coords[0]][coords[1]]
		while 'torus' in randTile and randTile['torus']['color'] == activeColor:
			coords = randint(0, 7), randint(0, 9)
			randTile = boardstate[coords[0]][coords[1]]
		bombedCoordsList.append(coords)
		if 'Ruined' in randTile['mods']:
			pass
		elif randTile['elevation'] != 1:
			randTile['elevation'] -= 1
		else:
			randTile['mods'].append("Ruined")

		randTile.pop('torus', None)
		randTile.pop('orb', None)
	return bombedCoordsList

def recruit(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate, activeColor = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate, ctxt.activeColor

	activePlayerPowers, inactivePlayerPowers = determinePlayerPowers(ctxt)

	for affectedRow, affectedCol in rcrFn(row, col, size):
		affectedTile = boardstate[affectedRow][affectedCol]
		if 'torus' in affectedTile:
			torus = affectedTile['torus']
			if torus['color'] != activeColor:
				torusName = torus['name']
				torusPowers = inactivePlayerPowers.get(torusName, None)
				if torusPowers is not None:
					activePlayerPowers[torusName] = torusPowers
					del inactivePlayerPowers[torusName]

				torus['color'] = activeColor

def swap(ctxt: PowerContext):
	row, col, size, rcrFn, boardstate, activeColor = ctxt.row, ctxt.col, ctxt.size, ctxt.rcrFn, ctxt.boardstate, ctxt.activeColor
	inactiveColor = getInactiveColor(ctxt)

	activePlayerPowers, inactivePlayerPowers = determinePlayerPowers(ctxt)

	for affectedRow, affectedCol in rcrFn(row, col, size):
		affectedTile = boardstate[affectedRow][affectedCol]
		if 'torus' in affectedTile:
			torus = affectedTile['torus']
			torusName = torus['name']
			if torus['color'] == activeColor:
				torus['color'] = inactiveColor
				torusPowers = activePlayerPowers.get(torusName, None)
				if torusPowers is not None:
					inactivePlayerPowers[torusName] = torusPowers
					del activePlayerPowers[torusName]
			else:
				torus['color'] = activeColor
				torusPowers = inactivePlayerPowers.get(torusName, None)
				if torusPowers is not None:
					activePlayerPowers[torusName] = torusPowers
					del inactivePlayerPowers[torusName]

def multiply(ctxt: PowerContext):
	"""
	Other functions are given some expectation of how the board will look after they are done. Wall raises tiles, Moat lowers and raises, etc.
	Multiply is fundamentally no different. We know at this point that the user has activated Multiply and chosen where to put the new torus.
	All we need to do is modify the boardstate to represent that torus in that location.
	So, the context from the front end should include this. First thing's first, we need to edit the front end code to ensure this.
	It is unique in this regard that there is extra game data incoming that no other power uses, and an extra step on the front end.
	"""
	pass