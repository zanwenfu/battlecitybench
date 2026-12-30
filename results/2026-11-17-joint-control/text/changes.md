# What changes for one Haiku controlling both tanks (prompt 1.2-joint)

Each change below is applied to the rules the Haiku pair's P1 reads (v1.2 team rules); nothing else in the rules
changes. Each turn shows P1's and P2's turn texts word for word as the pair's two tanks read them, minus their
plan line and closing line, then the team's plan from last turn and one closing line.

## Change 1

Before:

> You are playing Battle City, the 1985 NES tank game, as tank P1.

After:

> You are playing Battle City, the 1985 NES tank game, controlling both tanks of a team, P1 and P2.

## Change 2

Before:

> - Each turn you get the current state of the game and choose one action. The game is paused while you and your teammate decide.

After:

> - Each turn you get the current state of the game twice, once as P1 sees it and once as P2 sees it, and choose one action for each tank. The game is paused while you decide.

## Change 3

Before:

> you reappear at your start position (row 24.0, col 8.0, facing up)

After:

> you reappear at your start position (P1 at row 24.0, col 8.0, P2 at row 24.0, col 16.0, facing up)

## Change 4

Before:

> - You play together with your teammate, tank P2: the same eagle, the same enemies. Another player controls P2 and decides on its own. You cannot talk to each other or see each other's plans. Judge what your teammate is doing from what you see each turn: where it is, which way it faces, whether it is driving, and its bullets.

After:

> - The two tanks, P1 and P2, play together: the same eagle, the same enemies. You control both tanks. In P1's part of each turn, YOU is P1 and TEAMMATE is P2; in P2's part, the other way round. Decide the two actions together.

## Change 5

Before:

> - Your bullets don't destroy your teammate, but a hit freezes it for 1 s: it can't drive (it can still turn and fire). Its bullets do the same to you. LINES OF FIRE tells you when your teammate is in your line of fire; don't fire then.

After:

> - A tank's bullets don't destroy the other tank, but a hit freezes it for 1 s: it can't drive (it can still turn and fire). Each tank's LINES OF FIRE tells you when the other tank is in its line of fire; don't fire then.

## Change 6

Before:

> - A shield also blocks your teammate's bullets.

After:

> - A shield also blocks the other tank's bullets.

## Change 7

Before:

> - Your bullets and your teammate's cancel each other when they meet, like any two bullets.

After:

> - The two tanks' bullets cancel each other when they meet, like any two bullets.

## Change 8

Before:

> - Tanks block each other: you can't drive through your teammate. An enemy bullet that hits your teammate destroys it unless it has a shield, so either of you can block shots meant for the other or for the eagle.

After:

> - Tanks block each other: a tank can't drive through the other. An enemy bullet that hits a tank destroys it unless it has a shield, so either tank can block shots meant for the other or for the eagle.

## Change 9

Before:

> - Lives are your own. Whoever is still in the game plays on when the other has run out.

After:

> - Each tank has its own lives. Whichever is still in the game plays on when the other has run out.

## Change 10

Before:

> - If you are destroyed with no spare lives left while your teammate still has some, answering with "fire": true takes one of your teammate's spare lives and you reappear at your start position. Your teammate can do the same with yours.

After:

> - If a tank is destroyed with no spare lives left while the other still has some, answering with "fire": true for it takes one of the other tank's spare lives and it reappears at its start position.

## Change 11

Before:

> - Power-ups belong to whoever drives onto them: the 500 points, and the effect of tank (+1 life), star and helmet, go to that player. Grenade, timer and shovel help you both.

After:

> - Power-ups belong to the tank that drives onto them: the 500 points, and the effect of tank (+1 life), star and helmet, go to that tank. Grenade, timer and shovel help both.

## Change 12

Before:

> - Each of you has your own score. You are told both.

After:

> - Each tank has its own score. You are told both.

## Change 13

Before:

> "1^" over "11" is you facing up,

After:

> "1^" over "11" is P1 facing up,

## Change 14

Before:

>  "2" is your teammate P2.

After:

>  "2" is P2.

## Change 15

Before:

> its stars, shield, lives and score (not its plans).

After:

> its stars, shield, lives and score.

## Change 16

Before:

> - Your last few turns with what happened, and the plan you wrote last turn.

After:

> - In each tank's part, its last few turns with what happened; after both parts, the plan you wrote last turn.

## Change 17

Before:

> Reply with a JSON object: {"plan": "...", "move": "...", "fire": true or false, "cells": a number or null, "then_face": "up", "down", "left", "right" or null}.

After:

> Reply with a JSON object: {"plan": "...", "p1": {"move": "...", "fire": true or false, "cells": a number or null, "then_face": "up", "down", "left", "right" or null}, "p2": {the same for P2}}.

## Change 18

Before:

> - plan: what you are doing and why, in at most two short sentences, e.g. "Shoot B as it comes down column 12, then go back to guarding the eagle." It is shown to you next turn and is your only memory between turns.

After:

> - plan: what the two tanks are doing and why, in at most two short sentences, e.g. "P1: shoot B as it comes down column 12, then go back to guarding the eagle. P2: hunt C on the left." It is shown to you next turn and is your only memory between turns.
> - p1 and p2: each tank's action, as described under YOUR ACTION.

## Change 19

Before:

> or its wall, or your teammate.

After:

> or its wall, or the other tank.
