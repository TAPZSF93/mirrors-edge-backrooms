# Mirror’s Edge: Backrooms

A fluorescent office maze for the **original 2008 Mirror’s Edge on Steam**. Run through three interconnected wings, follow a side passage above a hallway you remember, and see what changed on the way back. No enemies, timers or painted parkour routes.

![A circular opening cut through yellow wallpaper, with another hallway visible beyond](Backrooms%20data/Aperture.png)

## Play on Windows

1. Open **Releases** on GitHub and download **Mirrors-Edge-Backrooms-v14.0.0-Windows-x64.zip**. The automatic source archives are for development.
2. Extract the whole ZIP into an empty, writable folder. Keep `Backrooms data` next to the launcher. The mod can live outside the Steam library.
3. Run the original game through Steam once, then close it. Stay signed in to Steam.
4. Open **Mirror's Edge - Backrooms.exe** and choose **Enter level**. Leave the launcher open while playing.

The download includes a ready-made featured floor, the generator, the lighting tool and an isolated Python runtime. The Windows launcher is unsigned. This is an unofficial mod for 64-bit Windows with .NET Framework 4.x. It requires the Steam version of the original game. Catalyst is a different game.

## Find a different way through

Select **New seed** or type up to six digits. **Build & enter** bakes the lights and installs the new floor locally. A seed reproduces the same starting layout within this version. **Featured** returns to `417017`.

| Seed | Starting area | What to look for |
| --- | --- | --- |
| `417017` | Transfer ramp | A swing off a wallrun and a pair of bars farther on |
| `000045` | Aperture floor | A raised walkway beyond the round opening |
| `000246` | Balcony tenants | A street under a ceiling and the sound of many fans |
| `000083` | Assembly | An absurd amount of space |

Use your normal Mirror’s Edge controls. At the default keyboard bindings, press **Space** to jump or release a swing, **Q** for a quick turn, **Left Shift** to slide and **left click** to barge a door. Press **F1** in the launcher for help.

The offline **Play guide.html** includes a seed index, controls and optional spoilers. **Floor plan** draws the current seed. Switch between floors to see different paths to the exit.

<details>
<summary>What changes between seeds?</summary>

There are 26 starting areas. Ramps connect the two elevations, and large rooms can open into looping passages, raised entrances and dead ends with jumps over a drop. Look for partly buried rooftop equipment and a hall of 30 to 48 working fans. The two exits in the last wing lead back to Reception. Replaying resets the doors and room changes.

![Rows of turning fans beneath a tiled office ceiling](Backrooms%20data/StillAir.png)

</details>

## Return to the campaign

Close the game, let the launcher finish restoring normal startup, then launch Mirror’s Edge from Steam as usual. The mod uses a custom map in the game's Documents folder. It temporarily changes the startup map and intro setting in `TdEngine.ini`, keeps a recovery copy and requests that checkpoint saving and achievements be disabled for the mod session.

If a session was interrupted, close the game and reopen the launcher to complete recovery. If it reports a recovery error, keep the backup and pending marker. The **Local files, recovery and removal** section of the play guide lists the paths and removal steps.

## Verify a download

Download `SHA256SUMS.txt` alongside the ZIP from the same release. From PowerShell in that folder, compare the result below with the published checksum.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath '.\Mirrors-Edge-Backrooms-v14.0.0-Windows-x64.zip'
```

The extracted folder contains a separate checksum list for its individual files. See [NOTICES.md](NOTICES.md) for credits and dependencies. The source checkout also includes the build instructions and tests.
