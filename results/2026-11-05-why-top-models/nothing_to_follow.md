# What happens when the careful script has nothing to follow

Observational: from the logs of Table 1's 105 games per player. *Kills in the window*: this answer and the next five.

## 1. Where the lead over the script comes from

Each cell is share of answers x kills in the window, so a row adds up to about 6 x kills per answer. *Lead from nothing to follow* is that rule's part of the row's difference from the script.

| Player | Turret | Clear shot | Firing spot | Right now | Dodge | Power-up | Total | Lead over the script | Lead from nothing to follow |
|---|---|---|---|---|---|---|---|---|---|
| Opus | 0.266 | 0.151 | 0.166 | 0.088 | 0.009 | 0.068 | 0.748 | +0.165 | 55% |
| Sol | 0.332 | 0.175 | 0.167 | 0.076 | 0.006 | 0.059 | 0.815 | +0.232 | 67% |
| Luna | 0.196 | 0.135 | 0.148 | 0.081 | 0.006 | 0.048 | 0.614 | +0.031 | 65% |
| Haiku | 0.173 | 0.119 | 0.134 | 0.076 | 0.007 | 0.041 | 0.551 | -0.032 | - |
| Sonnet | 0.184 | 0.138 | 0.157 | 0.087 | 0.006 | 0.051 | 0.623 | +0.041 | 22% |
| GLM 5 | 0.159 | 0.122 | 0.138 | 0.082 | 0.006 | 0.035 | 0.543 | -0.040 | - |
| Jev | 0.106 | 0.100 | 0.081 | 0.055 | 0.006 | 0.013 | 0.361 | -0.222 | - |
| Careful script | 0.175 | 0.142 | 0.154 | 0.074 | 0.006 | 0.032 | 0.583 | +0.000 | - |

## 2. After a nothing-to-follow answer

| Player | Share of its answers | What the next answer's text offers: clear shot or a target right now | a firing spot | a power-up | still nothing | Nearest enemy before, median cells | Change after one answer, median |
|---|---|---|---|---|---|---|---|
| Opus | 44% | 12% | 12% | 1% | 74% | 15.4 | -1.80 |
| Sol | 49% | 13% | 12% | 1% | 74% | 14.2 | -2.70 |
| Luna | 49% | 10% | 11% | 1% | 78% | 15.7 | -1.30 |
| Haiku | 50% | 8% | 11% | 1% | 80% | 14.9 | -1.30 |
| Sonnet | 46% | 10% | 12% | 1% | 78% | 15.2 | -1.60 |
| GLM 5 | 48% | 9% | 12% | 1% | 78% | 15.1 | -1.30 |
| Jev | 58% | 7% | 7% | 0% | 85% | 16.0 | -1.10 |
| Careful script | 50% | 7% | 12% | 1% | 80% | - | - |

## 3. Words in the plans written at those moments

Share of plans mentioning each. A rough count of words, not a measure of what the model actually did.

| Player | Plans | Intercept, ambush, cut off | From the side or behind | Hold fire, gun ready, don't waste | Wait, hold position | Route, go around, reassess | Out of a line of fire, safe | Open or clear a way through brick |
|---|---|---|---|---|---|---|---|---|
| Opus | 5776 | 11% | 41% | 5% | 15% | 5% | 7% | 20% |
| Sol | 5814 | 41% | 35% | 27% | 4% | 19% | 13% | 27% |
| Luna | 5087 | 6% | 24% | 12% | 4% | 61% | 27% | 30% |
| Haiku | 5882 | 0% | 43% | 12% | 45% | 16% | 62% | 15% |
| Sonnet | 4774 | 4% | 21% | 6% | 29% | 5% | 16% | 25% |
| GLM 5 | 4731 | 23% | 39% | 0% | 10% | 11% | 12% | 25% |

## 4. A sample of what they wrote at those moments

**Opus**

- Drive right to col 10 under F, face up and shoot it head-on while exactly lined up (our bullet cancels any it fires); G behind it is next.
- Drive up column 8 through the forest toward the middle to intercept A as it comes down, holding fire so the gun is ready.
- Just respawned with no spare lives; hold at the start position beside the eagle while shielded and watch the armor tanks' approach. Hit them from the side when one comes 
- No enemies on the field; head left toward col 12 where I can cover the middle spawn column and move toward the new enemy at top-left.
- Hold near the eagle; armor F and J are still far up and blocked by steel, so don't waste shots. Engage them from the side once they reach the open area around rows 18-22.
- Shoot through the brick above in column 8 to open a path north toward armor A, staying near the eagle. Then hit A from the side once it comes down.
- Drop to row 10 in column 6 and face right, where the line is open across the map to column 24, then fire as Q comes down column 24 toward rows 8-10.
- L is frozen. Drive left to col 9, then go down to about row 5 and shoot L from the side, to the left through the forest.
- Move up to row 10 in column 16 and face left to ambush H from the side as it drives down column 14 toward the eagle. Fire once H enters row 10-11.
- Hold at row 20 col 4 facing right, out of armor I's line of fire, so we can hit its side as it drives down past rows 19-21. Fire only once I enters our row.

**Sol**

- Move past the steel toward the center spawn lane to intercept the next wave before it approaches the eagle's open top. Hold fire until a target appears.
- Advance up the open lane to intercept N before it approaches the base. Avoid wasting another shot until an enemy lines up.
- Move left toward the central spawn approach and clear the brick blocking that route. Keep near the top to intercept the six remaining enemies early.
- Move to row 10 to open the left corridor, then pursue D from the side. Keep the gun ready rather than firing into steel.
- Advance right along the clear corridor, staying outside O's firing lane. Aim to attack the armor tank from the side as it moves down.
- Wait to respawn, with fire held upward to intercept E approaching the starting lane. Do not shoot toward the eagle.
- Move left toward the spawning enemy to intercept it before it heads toward the eagle. Keep the gun ready until there is a target.
- Advance up the safe lane toward A, then work around the steel barrier to find a firing angle. Hold fire while steel blocks the shot.
- Wait to respawn, then advance up the clear central lane to intercept enemies while staying near the base.
- Continue left toward the spawning armor tank, preparing to attack from its side rather than head-on.

**Luna**

- Move up through the open lane toward the upper passage, then reassess a route to A.
- I’m still destroyed, so this turn cannot affect the fight. Once I reappear, move left out of the steel-blocked lane and find a safe shot on G before it can threaten the e
- Move right into the open column-2/3 lane, then climb toward B and attack from its side. Keep fire off while facing toward the eagle.
- Keep firing up to break through the damaged brick barrier and open the central lane. Hold position until the shot clears, then reassess the enemy.
- Move toward the central entrance and face down, firing to begin clearing the brick below it for a shot lane.
- Advance up the open lane toward the central passage, then approach D from the side while avoiding a head-on fight with its armor.
- Drop below I and J without entering I's firing line, then route around the steel to attack from a safer angle.
- Move right to the open lane at column 22, then face down to start going around the steel barrier. Hold fire until an enemy is in my line of fire.
- Move right along the safe lower lane toward the far-right passage, then climb around the central wall to hunt the enemies. Avoid wasting shots on the brick barrier ahead.
- Move down through the safe lane and fire into the brick blocking the route. Reassess the opening and enemy positions next turn.

**Haiku**

- Hold near the eagle with the gun ready. Fire up column 8, which is clear of enemies and walls, and watch for enemies crossing my column while avoiding the row 6 line of F
- Hold position near the eagle with my gun ready. Enemies C and D are not lined up with me and no safe firing spot is one drive away, so I'll wait for one to enter my line 
- Advance right along row 20 toward the centre to hunt the enemies coming down the right side, staying out of every enemy line of fire.
- Advance right 2 cells along row 18, which is clear of enemy lines of fire, to get a shot at D or E from the side next turn while keeping the eagle covered.
- R is out of reach of the eagle's wall in time, so I am moving left along row 18 toward R's side, staying clear of S's line of fire (safe until 9.2 cells) and Q's column. 
- Stay in place under the steel and watch. Enemy A is behind steel at row 14 facing left, and B is far away, so there is no clear shot yet. Never fire right toward the eagl
- Advance up column 11 toward fast tank A, which is near the top, staying out of every enemy line of fire. Then I'll look for a shot from the side or behind.
- Hold position at column 6 outside enemy lines of fire. Fast tank C is at row 7 col 4 facing down and not lined up with me, so I'll wait for a side or behind shot rather t
- Enemy C is shooting down at the eagle's top wall. I'll drive down to row 20 so I can move right along row 20 and sit above the wall, where my tank can block its shots.
- Advance right 2 cells toward the centre of the field to get a shot at the enemies (O, N, S) while staying out of every enemy's line of fire. Re-check the lines of fire ne

