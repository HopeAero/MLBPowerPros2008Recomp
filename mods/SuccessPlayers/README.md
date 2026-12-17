# Success Players

A mod that comes with the game. Turn it on in the launcher (**MODS**), then press PLAY.

- **Passwords:** on **My Data > Password Input**, press **Import**. The 14 players are listed with
  `[SuccessPlayers]` after their names. Pick one, then go to OK and press A, as with a pasted password.
- **Faces in every mode:** `players/looks.txt` draws these players with their own Success head and face
  wherever they play. The mod turns on the support for it
  (the same one as the **Success Teams** option), so the Success teams also show up in Exhibition.
- **Transfer:** once a player is in My Data, Player Transfer (F10) lists him under the Success players.
  Save him, then **Put on a team** in a loaded Season or MLB Life career.

## Files

- `players/<First Last> password.txt`: one password each, in the screen's groups of 3 and rows of 18.
- `players/looks.txt`: `<character id> <last name> [<first name>] [<position>]`, 4002 (Marvin) to 4016.
  Lines in your own `UserData/players/looks.txt` win over these.

A mod's `players/` folder may also hold saved players (`.ppr`, from Player Transfer's Save). This one
only has text files, because the repository does not take binary files (`tools/check_no_game_data.py`).
