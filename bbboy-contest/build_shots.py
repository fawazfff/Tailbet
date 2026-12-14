"""Single source of truth for the story. Run: python3 build_shots.py
Writes shots.json (for generate_shots.py / make_voice.py) and SCRIPT.md."""
import json
STYLE = ("glossy 3D vinyl toy render, black square 'B'-shaped character with small devil horns, "
         "white eyes with heavy deadpan lids, tiny gold mouth, thin black tube limbs, white cartoon gloves, "
         "black-and-white high-top sneakers, black silver and gold palette, soft studio lighting, smooth slow camera")
# (scene, pose 1-6, background, action, voice line or None)
S = [
 ("1 Wake-up", 1, "tiny grey apartment, one bed, cracked phone alarm", "BB Boy lies flat on a bed, eyes half open, alarm rings, he stares at the ceiling", None),
 ("1 Wake-up", 6, "tiny grey apartment, mailbox slot", "an envelope slides under the door, BB Boy side-eyes it", None),
 ("1 Wake-up", 2, "tiny grey apartment", "he opens it: a silver card reads RICH FOR A DAY, he reads it, no expression", "Rich for a day. Sure."),
 ("1 Wake-up", 5, "tiny grey apartment", "a silver wallet with a gold coin pops out of the envelope, his eyes go wide", None),
 ("1 Wake-up", 1, "tiny grey apartment, white flash", "he flips the gold coin, white flash, everything changes", None),
 ("2 Penthouse", 3, "black marble penthouse, glass walls, city skyline at dawn", "BB Boy stands in the middle of a huge penthouse, looks around slowly", None),
 ("2 Penthouse", 6, "penthouse dining table, silver cloche", "a robot butler lifts a cloche: a plate of gold coins, BB Boy stares at it", "I wanted noodles."),
 ("2 Penthouse", 2, "penthouse kitchen", "he pokes a gold coin with one glove, taps it, sighs", None),
 ("2 Penthouse", 1, "penthouse, floor-to-ceiling window", "he stands at the window with hands on hips, city below, completely unimpressed", None),
 ("2 Penthouse", 4, "penthouse hallway", "the butler offers a gold remote, BB Boy side-eyes it and presses it, a wall opens", None),
 ("2 Penthouse", 5, "walk-in closet full of sneakers", "the wall opens onto a sneaker wall, his eyes go wide for one second", None),
 ("3 Shopping", 1, "luxury sneaker boutique, silver shelves", "BB Boy walks in, shelves of identical black and white high-tops", None),
 ("3 Shopping", 4, "boutique counter", "he points at every shelf, the shop owner faints", "All of them."),
 ("3 Shopping", 2, "boutique, mountain of shoe boxes", "he sits on a mountain of boxes wearing his same old pair", "Same ones."),
 ("3 Shopping", 6, "boutique exit", "he walks out, a line of porters carries boxes behind him", None),
 ("3 Shopping", 3, "street at sunset", "he stops, looks at a street noodle cart across the road, then at the gold wallet", None),
 ("3 Shopping", 1, "street", "the wallet buzzes, a glowing timer shows 11:59 left, he sighs and walks on", None),
 ("4 Cars", 3, "black supercar on a coastal road", "BB Boy sits in a huge black supercar, only his horns and eyes visible over the dashboard", None),
 ("4 Cars", 4, "coastal road, fast", "the car speeds, his eyes slide left then right, no smile", None),
 ("4 Cars", 5, "superyacht deck at golden hour", "he stands on a silver yacht, a seagull steals a gold coin, his eyes go wide", None),
 ("4 Cars", 2, "yacht deck", "he watches the seagull fly away with the coin and shrugs", "Take it."),
 ("4 Cars", 6, "private jet cabin", "he sits alone in a jet seat, champagne in a glass, he does not drink it", None),
 ("4 Cars", 1, "jet window with clouds", "he looks at the clouds, then at the empty seat next to him", None),
 ("5 Party", 3, "rooftop party at night, spotlights, crowd silhouettes", "a crowd cheers BB BOY, confetti falls, he stands still in the middle", None),
 ("5 Party", 2, "rooftop party", "a DJ points at him, he gives a tiny nod", None),
 ("5 Party", 4, "rooftop party", "crowd lifts him up, his legs dangle, face still deadpan", None),
 ("5 Party", 6, "rooftop party, quieter", "he sits on the edge of the roof alone, music muffled behind him", None),
 ("5 Party", 1, "rooftop at night", "he looks at the city lights, slow push in", None),
 ("6 Vault", 5, "glass house vault full of gold and silver B coins", "BB Boy opens a vault door, glittering glass house full of coins, eyes wide", "Okay. That's a lot."),
 ("6 Vault", 3, "vault", "he dives into a pile of coins, splash of gold", None),
 ("6 Vault", 2, "vault, coins up to his chin", "he floats in coins, gold glints, face still flat", None),
 ("6 Vault", 1, "vault", "he sinks slowly into coins until only horns show", None),
 ("7 Midnight", 6, "vault door, clock tower strikes twelve", "the wallet timer hits zero, bells ring, he looks at the wallet", None),
 ("7 Midnight", 5, "vault", "the gold coin turns to dust, the vault goes dark, his eyes go wide", None),
 ("7 Midnight", 1, "white flash", "flash, he lands on his bed in the tiny apartment, same alarm clock", None),
 ("8 Twist", 3, "tiny grey apartment, small table", "he sits at the table with a cup of instant noodles, steam rising", None),
 ("8 Twist", 4, "tiny apartment", "he finds one gold coin left in his glove, looks at it, sets it under the noodle cup as a coaster", None),
 ("8 Twist", 2, "tiny apartment", "he slurps the noodles, eyes closed, the gold mouth curves into a real smile", "Best day ever."),
 ("8 Twist", 1, "tiny apartment, window light warms up", "slow push in on his smile, the city outside looks warm and golden", None),
 ("9 End card", 1, "plain black background", "BB Boy waves one glove, fade to black, silver text RICH IS WHAT MAKES YOU SMILE, BiFu logo", None),
]
shots=[]
for i,(sc,pose,bg,act,line) in enumerate(S,1):
    shots.append(dict(id=f"s{i:02d}",scene=sc,pose=f"assets/bbboy_pose{pose}.png",
        background=bg,action=act,voice=line,seconds=4,
        prompt=f"{act}, set in {bg}, {STYLE}"))
json.dump(shots,open("shots.json","w"),indent=1)
with open("SCRIPT.md","w") as f:
    f.write("# BB Boy: Rich for a Day  (target 2:30-2:50)\n\nTwist: the pass expires at midnight and the richest moment is a cup of noodles.\n")
    cur=None
    for s in shots:
        if s["scene"]!=cur: cur=s["scene"]; f.write(f"\n## Scene {cur}\n")
        v=f'  \n  VOICE: "{s["voice"]}"' if s["voice"] else ""
        f.write(f"- **{s['id']}** (pose {s['pose'][-5]}): {s['action']} [{s['background']}]{v}\n")
print(len(shots),"shots,",len(shots)*4,"s")
