from random import choice

from backend.services.quad.PowerContext import createPowerContext
from backend.services.quad.powerFunctions import *

# Some TODO notes, to myself:
# invisible - remove from boardstate when sending to front end? send owner of invis piece its location, then modify boardstate render to show a translucent image only to them? server will handle destroying it when an enemy lands on it.
# climb tile - another simple torus mod. if torus has climb tile, its valid move checks ignore height restrictions. (dropLogic.js).

POWER_FUNCTIONS = {
	### Elevation
	"Raise Tile": raiseTile, "Lower Tile": lowerTile, "Moat": moat, "Plateau": plateau, "Wall": wall, "Trench": trench, "Invert": invert, "Dredge": dredge,
	# Tile Mods
	"Refurb": refurb, "Bankrupt": bankrupt, "Hotspot": hotspot, #"Bunker": bunker, #"Orb Spy": orbSpy, #"Power Plant": powerPlant,
	# Offensive
	"Destroy": destroy, "Kamikaze": kamikaze, "Acidic": acidic, "Pilfer": pilfer, "Inhibit": inhibit, #"Tripwire": tripwire, "Parasite": parasite, "Spyware": spyware,
	### Power Utilities
	"2x": twoX, "Learn": learn, "Teach": teach, "Beneficiary": beneficiary,
	### Mobility Torus Mods
	# "Move Again": moveAgain, #"Recursive": recursive, #"Flat To Sphere": flatToSphere, #"Centerpult": centerpult,
	"Move Diagonal": moveDiagonal, #"Climb Tile": climbTile, #"Switcheroo": switcheroo,
	### Other Torus Mods
	"Jump Proof": jumpProof, "Grow Quadradius": growQuadradius, #"Scavenger": scavenger, #"Network Bridge": networkBridge, #"Invisible": invisible,
	### RNG effects
	"Relocate": relocate, "Orbic Rehash": orbicRehash, "Scramble": scramble, "Snake Tunneling": snakeTunneling, "Bombs": bombs, "Smart Bombs": smartBombs,
	#### Team Building
	"Multiply": multiply, "Recruit": recruit, "Swap": swap
}

def invokePower(power, coords, game):
	""" Given a power, triggers the function for that power, modifying boardstate, power lists, etc.
	Some powers have info to pass to UI, but most logic is performed on in-memory data structures. """

	### FIXME DEBUG LINES, REMOVE WHEN QUADRADIUS IS DONE
	#power.name = "Move Diagonal"#choice(["Raise Tile", "Lower Tile", "Moat", "Plateau", "Wall", "Trench"])
	#power.rcr = "Row" #choice(["Row", "Column", "Radial"])
	print(power.name, power.rcr)

	# dispatch logic
	powerFn = POWER_FUNCTIONS[power.name]
	context = createPowerContext(power, coords, game)
	result = powerFn(context)
	return result