"""Material keys, real-world repeat in cm, diffuse reflectance and impact type."""
# Colors below are the diffuse albedo for bounced light, not screen RGB.
PAPER=(.60,.48,.225)
BOARD=(.29,.225,.125)
CARPET=(.285,.207,.104)
PANEL=(.64,.625,.536)
IRON=(.18,.16,.11)
types={
    "Paper":(216,288,PAPER,None),
    "Oat":(216,288,(.61,.565,.45),None),
    "Gold":(216,288,(.53,.378,.149),None),
    "Linen":(230,230,(.64,.62,.55),None),
    "Carpet":(442,442,CARPET,"Carpet.Dirty.PM_Carpet_Dirty"),
    "Damp":(442,442,(.20,.159,.09),"Carpet.Wet.PM_Carpet_Wet"),
    "Tile":(240,240,PANEL,None),
    "Siding":(240,240,(.48,.51,.49),None),
    "Oak":(128,256,(.32,.19,.085),"Wood.PM_Wood"),
    "Skirt":(240,12,BOARD,"Plastic.PM_Plastic"),
    "Bone":(120,120,(.55,.50,.397),"Wood.PM_Wood"),
    "Black":(120,120,(.03,.026,.022),"Metal.PM_Metal"),
    "Iron":(120,120,IRON,"Metal.PM_Metal"),
    "Nickel":(110,110,(.39,.385,.364),"Metal.PM_Metal_Floor"),
    "Oxblood":(120,120,(.47,.024,.009),"Metal.PM_Metal"),
    "Rubber":(60,60,(.043,.039,.035),"Plastic.PM_Plastic"),
    "VCT":(180,180,(.454,.426,.354),"Plastic.PM_Plastic"),
    "Cloud":(180,180,(.47,.465,.434),None),
    "Island":(0,0,(.29,.46,.39),None),
    "Canopy":(0,0,(.44,.58,.84),None),
    "Blind":(0,0,(.075,.101,.085),None),
    "LitBlind":(0,0,PANEL,'emit'),
    "CoolBlind":(0,0,PANEL,'emit'),
    "Medallion":(0,0,(.28,.21,.14),None),
    "Fern":(422,422,(.096,.143,.048),"Carpet.Dirty.PM_Carpet_Dirty"),
}
for n in ['Vent','Panel','Dark','Outlet','Switch','Clock','Clock2','Socket','LiftPanel','Grate','Louvre','Directory','Plate','Unit','Alarm','Entry','Inspect','Lift','End']:
    types[n]=(0,0,IRON,None)
for n in ['Fluor','Fatigue','Emergency','Mist','Green','Exit','Ember','Dial','White','Neon','Arrow','Line','ExitRev','Number','RedDot']:
    types[n]=(0,0,PANEL,'emit')
