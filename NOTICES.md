# Credits and components

Mirror’s Edge: Backrooms is an unofficial, single-player fan level. It is unaffiliated with Electronic Arts and DICE. Mirror’s Edge and the associated game content belong to their respective owners.

## Game and artwork

The generated geometry, surface designs, layouts, lighting, launcher and scripted events are part of this project. The generator writes references to game objects by package name. The Steam installation supplies the retail meshes, sounds, animations and movement mechanics at play time. The download does not include the retail game, its maps or its content packages.

The guide images and launcher background are in-game captures of this level. The level draws on the isolation, changing corridors and fluorescent offices described in [Level 0, “Threshold”](https://backrooms-wiki.wikidot.com/level-0) and the [archived Level 0 entry](https://backrooms-wiki.wikidot.com/archived:level-0-2020). The Backrooms Wiki credits DivineAtlas, DrAkimoto and RobertGoerman. The linked articles carry the [Creative Commons Attribution-ShareAlike 3.0 license](https://creativecommons.org/licenses/by-sa/3.0/).

## Windows runtime

The portable ZIP includes selected files from the [Python Software Foundation's CPython 3.14.11 Windows embeddable distribution](https://www.python.org/downloads/release/python-31411/). The package uses the original Python and Microsoft runtime binaries, an isolated module search path and the supplied standard library bytecode without the interactive documentation. The official copyright and license text is included in `Backrooms data/Runtime/LICENSE.txt`.

The level generator and floor plan run locally. The launcher starts the installed Steam client to launch the game. It does not upload seeds, configuration files or saves. The example plans in the release are generated at build time. The source tree excludes the local game configuration, personal maps, account data, save files and logs.
