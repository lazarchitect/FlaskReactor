from random import choice

from backend.services.quad.PowerContext import createPowerContext
from backend.services.quad.powerFunctions import *

# Some TODO notes, to myself:
# invisible - remove from boardstate when sending to front end? send owner of invis piece its location, then modify boardstate render to show a translucent image only to them? server will handle destroying it when an enemy lands on it.
# grow Q - should be very easy. a Torus mod that causes any invocations the torus sends to have size += #growQ. Maybe the simplest torus mod, good place to start.
# climb tile - another simple torus mod. if torus has climb tile, its valid move checks ignore height restrictions. (dropLogic.js).

POWER_FUNCTIONS = {
	### Elevation
	"Raise Tile": raiseTile, "Lower Tile": lowerTile, "Moat": moat, "Plateau": plateau, "Wall": wall, "Trench": trench, "Invert": invert, "Dredge": dredge,
	# Tile Mods
	"Refurb": refurb, "Bankrupt": bankrupt, "Hotspot": hotspot, # "Orb Spy": orbSpy, "Power Plant": powerPlant, "Bunker": bunker,
	# Offensive
	"Destroy": destroy, "Kamikaze": kamikaze, "Acidic": acidic, "Pilfer": pilfer,  # "Inhibit": inhibit, "Parasite": parasite, "Spyware": spyware, "Tripwire": tripwire,
	### Power Utilities
	"2x": twoX, "Learn": learn, "Teach": teach, "Beneficiary": beneficiary,
	### Mobility Torus Mods
	# "Move Again": moveAgain, "Recursive": recursive, "Flat To Sphere": flatToSphere, "Centerpult": centerpult,
	# "Climb Tile": climbTile, "Switcheroo": switcheroo, "Move Diagonal": moveDiagonal
	### Other Torus Mods
	"Jump Proof": jumpProof, "Grow Quadradius": growQuadradius,# "Scavenger": scavenger, "Network Bridge": networkBridge, "Invisible": invisible,
	### RNG effects
	"Relocate": relocate, "Orbic Rehash": orbicRehash, "Scramble": scramble, "Snake Tunneling": snakeTunneling, "Bombs": bombs, "Smart Bombs": smartBombs,
	#### Team Building
	"Multiply": multiply, "Recruit": recruit, "Swap": swap
}

def invokePower(power, coords, game):
	""" Given a power, triggers the function for that power, modifying boardstate, power lists, etc.
	Some powers have info to pass to UI, but most logic is performed on in-memory data structures. """

	### FIXME DEBUG LINES, DO NOT MERGE TO MAIN
	#power.name = "Jump Proof"#choice(["Raise Tile", "Lower Tile", "Moat", "Plateau", "Wall", "Trench"])
	#power.rcr = "Row" #choice(["Row", "Column", "Radial"])
	print(power.name, power.rcr)

	# dispatch logic
	powerFn = POWER_FUNCTIONS[power.name]
	context = createPowerContext(power, coords, game)
	result = powerFn(context)
	return result