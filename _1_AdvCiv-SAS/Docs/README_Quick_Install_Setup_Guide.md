# Install Civilization 4 Beyond the Sword and the AdvCiv-SAS mod

To install and play this mod AdvCiv-SAS, you can follow the steps in this document.

## Menu

[Install Civilization 4 Beyond the Sword (skip if already done)](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#install-civilization-4-beyond-the-sword-skip-if-already-done)\
[Download this mod AdvCiv-SAS](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#download-this-mod-advciv-sas)\
&emsp;[Stable Version](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#stable-version)\
&emsp;[Development version](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#development-version)\
&emsp;[Any version](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#any-version)\
[Extract the mod to your civ4 BTS/BTS/Mods folder](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#extract-the-mod-to-your-civ4-btsbtsmods-folder)\
[Place a shortcut of the mod on your desktop](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#place-a-shortcut-of-the-mod-on-your-desktop)\
[If the game is stretched, such as the GOG one at 1920 x 1080 windowed looking like a blurry 1440p on a 4K screen, and Civ4 screenshots incorrectly capture part of the desktop](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#if-the-game-is-stretched-such-as-the-gog-one-at-1920-x-1080-windowed-looking-like-a-blurry-1440p-on-a-4k-screen-and-civ4-screenshots-incorrectly-capture-part-of-the-desktop)\
[If nothing happens when launching the mod](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#if-nothing-happens-when-launching-the-mod)\
[Configure the mod](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#configure-the-mod)\
&emsp;[Disable the Steam overlay](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#disable-the-steam-overlay)\
&emsp;[Game options](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#game-options)\
&emsp;[BUG options](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#bug-options)\
&emsp;[Tuning the mod's settings](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#tuning-the-mods-settings)\
&emsp;[Settings if you want to develop/modify the mod or try some autoplay or such (skip this section if only playing without wanting extra details)](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#settings-if-you-want-to-developmodify-the-mod-or-try-some-autoplay-or-such-skip-this-section-if-only-playing-without-wanting-extra-details)\
[Multiple instances and LAN multiplayer](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#multiple-instances-and-lan-multiplayer)\
[Mod Version](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#mod-version)\
&emsp;[Version number](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#version-number)\
&emsp;[Upgrading/Downgrading version of the mod](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#upgradingdowngrading-version-of-the-mod)\
&emsp;[If you have trouble downloading/installing/using/upgrading/downgrading the mod](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#if-you-have-trouble-downloadinginstallingusingupgradingdowngrading-the-mod)\
[Modify the mod (its development version)](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#modify-the-mod-its-development-version)\
[Where to download more/other mods](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#where-to-download-moreother-mods)

## Install Civilization 4 Beyond the Sword (skip if already done)

First you need to install (or have it installed already) Civilization 4 Beyond the Sword. (skip if already done)

If you don't have the game, i recommend buying it from GOG rather than Steam (i have no affiliation with either xd).

- Until 2026-12-02 i used the Steam version, partly for the convenience of one library for all games.
- From that date, AdvCiv-SAS development moved to the GOG version, which i now have too: its executable is the 2009 build, without the DRM wrapper of Steam's, which is a later rebuild.
  - For modders, this notably lets a debugger stop inside the mod's DLL, which the Steam one does not; see the [DLL Debugging Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Debugging.md#what-works-on-the-steam-and-gog-games).
- The Steam version is likely to still work, as it did until then, but it is no longer tested, so a Steam-only issue may go unnoticed; see [Not supported in AdvCiv-SAS](/README.md#not-supported-in-advciv-sas).

## Download this mod AdvCiv-SAS

### Stable Version

You can download the latest stable version from:

- the [ModDB website](https://www.moddb.com/mods/advciv-sas-simple-advanced-strategy)
- or alternatively from GitHub (you can get it from the [github tags](https://github.com/wonderingabout/AdvCiv-SAS/tags) page (that also has links to cumulative changes since last version in git history format for each version), or clone from github if you know how as you prefer).

### Development version

If you want the latest functionnalities even if it might be buggy (generally not, but saying this just in case it might be), consider also testing the development version!

It should be further enhanced with possibly a stronger AI or other changes if any (if you want to see the list of changes, see the [git commit history, as of now here](https://github.com/wonderingabout/AdvCiv-SAS/commits/main/)).

To download the development version, go to the [mod's github main page](https://github.com/wonderingabout/AdvCiv-SAS), and click on the green rectangle on the top right, then click "download zip".

(example of how to do it in the screenshot below, click to view it full screen)

<img src="/_1_AdvCiv-SAS/Images/tools/1.250_download-zip-github.png" alt="1.250_download-zip-github.png" width="250"></img>

Note: if you want to modify AdvCiv-SAS, this player development version is missing some files, see [Modify the mod (its development version)](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#modify-the-mod-its-development-version) for details.

Update: now that i now seemingly know how to use .pdb files with WindDbg to inspect crashes or code issues precisely (it tells the line that crashed it seems), as was used to successfully resolve [KI#475.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-475.2) and [KI#475.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-475.3), i may not update as often the Release DLL if it is too tedious, as i may have an already compiled locally Debug-opt DLL, but that seems inconvenient to share for legal or sth reason (check if accurate as i don't know much about these) according to ChatGPT or Codex so i may not share it, meaning i may not update the shipped Release DLL as often as well.

### Any version

With github you can actually download the mod at any version/commit if i'm not mistaken, but it is a bit less intuitive how to do it if you don't know how, todo write.

## Extract the mod to your civ4 BTS/BTS/Mods folder

Extract the archive in the Mods folder of your civ4 BTS/BTS folder (be careful twice BTS (i.e. "Beyond The Sword")), for example, using GOG the path of AdvCiv-SAS should be **(remove version name such as "-5860" or any name like "-main" (git branch name, remove when extracting to your civ4 mods folder)** or similar or anything else xd in your folder destination name so it is **strictly "AdvCiv-SAS"**):

```C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS\```

Or, using Steam:

```C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\AdvCiv-SAS\```

If you installed civ4 elsewhere, you'll just have to change the path to where civ4 was installed.

- Note: be careful while extracting, a common error (which i made too having no clue why it didn't work...) is to extract with an extra subfolder, then i don't think the game would function.
  - So for example for the GOG version of the game, one of the mod files such as AdvCiv-SAS.ini should be found in `C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS\AdvCiv-SAS.ini` and NOT in `C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS\AdvCiv-SAS\AdvCiv-SAS.ini` (i.e. don't do this `\AdvCiv-SAS\AdvCiv-SAS\`).

## Place a shortcut of the mod on your desktop

Finally, add a shortcut to your desktop which link is, for example for GOG:

```"C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Civ4BeyondSword.exe" mod=\AdvCiv-SAS```

Or for Steam:

```"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Civ4BeyondSword.exe" mod=\AdvCiv-SAS```

For convenience i have also provided both shortcuts of this same link, ready to use (`_AdvCiv-SAS (game) - GOG shortcut.lnk` and `_AdvCiv-SAS (game) - Steam shortcut.lnk`: see [Windows_shortcuts](/_1_AdvCiv-SAS/Windows_shortcuts/)). You can just move the one for your version to the desktop for your convenience.

Note: Make sure you run AdvCiv-SAS from the windows shortcut and not another way.

<img src="/_1_AdvCiv-SAS/Images/tools/1.260_windows_shortcut.PNG" alt="1.260_windows_shortcut.PNG" width="250"></img>

If you don't see the same main menu wallpaper as below when opening AdvCiv-SAS, then maybe other things could be missing as well, which could lead to unexpected errors or missing features. So it is recommended to run AdvCiv-SAS from a windows shortcut.

<img src="/_1_AdvCiv-SAS/Images/main_menu/1.300_main_menu_home%20(1).JPG" alt="1.300_main_menu_home (1).JPG" width="250"></img>

Note 2: you can do this same process (download and install a Civ 4 mod(s), then place a shortcut of it to desktop or wherever you want/prefer) for any number of mods you want, just extract it in same Mods folder but with a different folder name, for example you could play Cavemen2Cosmos, Middle-earth mod, even AdvCiv alongside AdvCiv-SAS as long they are in different folders, they are/should be totally independent in theory if i'm not mistaken, the settings or files of one will/should not override or affect the other mods, thanks to the very awesome design of Civ 4, thanks!

## If the game is stretched, such as the GOG one at 1920 x 1080 windowed looking like a blurry 1440p on a 4K screen, and Civ4 screenshots incorrectly capture part of the desktop

This happened on 2026-12-02, when moving development from the Steam game to the GOG game, on a 4K screen that Windows scales at 150% (Windows Settings, Display, Scale): the game windowed at 1920 x 1080 looked like a blurry 1440p one, and Civ4's screenshots captured part of the desktop instead of the whole game.

- Steam: the Steam game on the same computer does not seem to show this issue as it is set up today, but whether it did before, and whether it has or had a setting like the one below, is unknown.

- Before the fix: the screenshot below is a real Civ4 one, `Civ4ScreenShot0886.JPG`, taken with the game windowed at 1920 x 1080 on a 4K screen at 150%. The image is 1920 x 1080 too, but it shows the Windows desktop above and left of the game, and the game itself enlarged and blurry, with its window title bar showing and the Options screen cut off at the right and bottom.

<img src="/_1_AdvCiv-SAS/Images/tools/1.285_gog_bts_options_before_dpi_fix.JPG" alt="1.285_gog_bts_options_before_dpi_fix.JPG" width="250">

- Cause: Windows stretches a program that does not say it handles scaling itself. The GOG executable, `Beyond the Sword\Civ4BeyondSword.exe` in the GOG install folder, had no such setting, so a 1920 x 1080 game was drawn 1.5 times larger.
- Fix: right click the `Civ4BeyondSword.exe` your shortcut starts, in your install's `Beyond the Sword` folder, then Properties, the Compatibility tab, "Change high DPI settings", tick "Override high DPI scaling behavior" and choose "Application" for "Scaling performed by", then OK twice. The screenshots below are from a French Windows.

<img src="/_1_AdvCiv-SAS/Images/tools/1.286_gog_bts_exe_properties.PNG" alt="1.286_gog_bts_exe_properties.PNG" width="250">
<img src="/_1_AdvCiv-SAS/Images/tools/1.287_gog_bts_exe_compatibility_tab.PNG" alt="1.287_gog_bts_exe_compatibility_tab.PNG" width="250">
<img src="/_1_AdvCiv-SAS/Images/tools/1.288_gog_bts_exe_high_dpi_override.PNG" alt="1.288_gog_bts_exe_high_dpi_override.PNG" width="250">

- Result: the next launch drew the game sharp at its own size, and its screenshots showed the whole game again. The screenshot below, `Civ4ScreenShot0888.JPG`, is the same Graphics tab in the same 1920 x 1080 windowed game: its 1920 x 1080 image now holds the whole game screen, sharp, with no desktop and nothing cut off.

<img src="/_1_AdvCiv-SAS/Images/tools/1.289_gog_bts_options_after_dpi_fix.JPG" alt="1.289_gog_bts_options_after_dpi_fix.JPG" width="250">

## If nothing happens when launching the mod

Disclaimer: try at your own risk.

Sometimes, rarely, when launching the mod nothing happens (i.e. the mod does not start as usual). I don't know the cause, but empirically i have found that going to Windows Task Manager, right click on civ4 process, kill it, then launch the mod again fixes it.

- Update (2026-11-20): a dump of such a leftover showed its cause. The previous Civ4 had quit normally but hung while Steam's `steamclient.dll` unloaded, so Steam still counted the game as running; it shows in Task Manager with almost no memory, such as 0.1 MB. See [KI#1102](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1102).
  - To help find what makes Steam hang, right click it and choose "Create dump file" before ending it, then keep the `Civ4BeyondSword.DMP` file it names, as Windows' Temp folder gets cleaned.
- Update (2026-11-26): a third case showed two corrections. Such a leftover can also hold hundreds of MB, 263 MB that time, so its memory alone does not tell it apart; and what turns the new launch away is Civ4's own check for a running copy, not Steam, whose running flag read 0. Ending it in Task Manager stays the fix.
  - AI agents end it themselves with a direct `TerminateProcess`, as PowerShell's `Stop-Process` and `taskkill` left it in place; see [A client that will not go away](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md#a-client-that-will-not-go-away).

Note that sometimes it seems named either "Sid Meier's Civilization 4 : Beyond The Sword (32 bits)", or more rarely "Civ IV: Beyond The Sword" but the cure/fix seems to be the same regardless.

<img src="/_1_AdvCiv-SAS/Images/tools/1.270_kill_civ4_sid_process.png" alt="1.270_kill_civ4_sid_process.png" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/tools/1.271_kill_civ4_civ_process.png" alt="1.271_kill_civ4_civ_process.png" width="250"></img>

## Configure the mod

### Disable the Steam overlay

Optionally, for steam users, consider disabling the Steam Overlay if you don't use it in Civ4; allows access to the F12 key that won't screenshot anymore (as of now default In-game is Open Sevopedia).

Overlays in general seemed to cause all kinds of issues in Civ4, as seemed to be mentioned on the Realism Invictus CivFanatics forums (not verified here), so if you encounter issues, or if convenient, consider disabling other overlays too.

### Game options

Change your config as you prefer. As for me i find these to work well for example:

- i play at 1920x1080 (seems to display best ingame, even though i have a larger screen actually (4K) i also optimized Sevopedia features like the AI personality panel for 1920x1080 (but may work as well for higher resolutions although i didn't test it))
- in full screen, but when i need to debug or test the windowed mode is so much more practical.
- skip the intro movie at civ4 launch (`nointromovie = 1` in `Documents\My Games\beyond the sword\CivilizationIV.ini`).
- the Graphics Level on High, in the in-game Options' Graphics tab, as Civ4 may pick a lower level for your computer on its own.
- let Civ4 offer a crash dump when it crashes (`generatecrashdumps = 1` in the same file): its "Program Execution Problem" prompt then saves a dump, which shows where the game failed, so a crash can be reported and fixed rather than guessed at; see the [DLL Debugging Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Debugging.md#crash-dumps).
- increase the number of autosaves Civ4 keeps (in the same file, e.g. from `maxautosaves = 5` to `maxautosaves = 100`), so that an earlier turn can be reloaded to look back at a decision.
  - The interval is set in the same file too, e.g. `autosaveinterval = 4` for an autosave every 4 turns, each named by the game's year in `Saves\single\auto`.
    - For example `AutoSave_Initial_BC-50000`, `AutoSave_BC-30000`, `AutoSave_BC-20000`, `AutoSave_BC-16000` and `AutoSave_BC-12750`: with `maxautosaves = 5`, the next one, `AutoSave_BC-10500`, deletes `AutoSave_Initial_BC-50000`, while with `maxautosaves = 100` both are kept.
  - However, after reloading `AutoSave_BC-30000` and playing on, the new `AutoSave_BC-20000`, `AutoSave_BC-16000` and `AutoSave_BC-12750` overwrite the earlier ones of the same name.
    - So even with `maxautosaves = 100`, making more than 100 autosaves can leave fewer than 100 files: an autosave of a year already saved replaces that file instead of adding one.
    - To keep useful autosaves from being overwritten, back them up before reloading an earlier turn: copy them to another folder, or save the game under its own name. This way, if a later autosave of the same year replaces the file, or the autosaves are lost, you still have a backed-up copy.

There are some ingame options i use personally in ingame settings that like (not exhaustive as i don't remember or rechecked them all), as you prefer:

- wait at end of turn
- quick attack
- quick defense
- quick moves
- single unit graphics
- numbers on city bar

### BUG options

Then in BUG Menu options i also use this for example hehe but do as you prefer as well (non-exhaustive in case i forgot / didn't show some):

- wide city bars

### Tuning the mod's settings

Many of the mod's settings can be tuned in [`GlobalDefines_advciv_sas.xml`](/Assets/XML/GlobalDefines_advciv_sas.xml), and those only Python reads, such as the interface's, in [`SASSessionTunables.py`](/Assets/Python/SASSessionTunables.py), both with Civ4 closed.

A few, such as the font sizes, can also change while Civ4 runs, without a restart; see [Live define overrides](/README.md#live-define-overrides).

Note: the root README's [Tunability](/README.md#tunability) explains which file holds which setting, and why.

### Settings if you want to develop/modify the mod or try some autoplay or such (skip this section if only playing without wanting extra details)

(skip this section if only playing without wanting extra details)

If you're developping a mod, or simply want to run some autoplays or such yourself, you'd most likely want to enable debug mode as well as do autoplay runs yourself.

See [Modding_Resources/README.md#how-to-autoplay-let-the-ai-play-for-you-super-fast-gameplay--testing-tool-in-map-loaded-save-file-new-game-etc-view](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md#how-to-autoplay-let-the-ai-play-for-you-super-fast-gameplay--testing-tool-in-map-loaded-save-file-new-game-etc-view) for details on how to do it and such.

Also, if you're developping/modding or doing autoplays or such, i highly recommend "windowed" rather than fullscreen (`fullscreen = 0` in CivilizationIV.ini file (or maybe in ingame settings although i didn't test it)), as this is so much more convenient in order to do screenshots and browse them easily, as well as go back and forth to your windows folders without having a lag of several seconds everytime you click outside of the game.

Otherwise fullscreen is nice for playing i think and much more immersive at least i'd prefer it i think, but fullscreen is way too tedious when modding and testing.

## Multiple instances and LAN multiplayer

For a step-by-step example of starting two copies of AdvCiv-SAS on the same Windows computer and joining the same LAN game, see the [two-client LAN walkthrough](/_1_AdvCiv-SAS/Docs/README_Multiple_Instances.md).

<img src="/_1_AdvCiv-SAS/Images/multiple_instances/1.297_m_08_right_join.JPG" alt="1.297_m_08_right_join.JPG" width="250">
<img src="/_1_AdvCiv-SAS/Images/multiple_instances/1.297_m_13_both_chat_private.JPG" alt="1.297_m_13_both_chat_private.JPG" width="250">

## Mod Version

### Version number

See [/README.md (Version number)](/README.md#version-number).

### Upgrading/Downgrading version of the mod

If you want to change the version of AdvCiv-SAS (be it an upgrade to a newer version, or a downgrade to an older version, process is the same), delete the entire mod folder and put instead your new version of AdvCiv-SAS (deleting it does not delete savegames as they are not located in this mod folder anyway if i'm not mistaken) (or make a backup if you want to be safe of the old AdvCiv-SAS folder until you see all works well or want to keep it longer in case, but it shouldn't be useful unless the development version crashes and you want to switch back (even then you could just redownload it if you want to)).

### If you have trouble downloading/installing/using/upgrading/downgrading the mod

AdvCiv-SAS no longer uses CivFanatics for project support or discussion.

As of November 2026, it is not yet determined if there are or will be places to reach out for support or questions. As for why we decided to split from CFC, see the main README's CivFanatics status note for the November 2026 project-detachment context.

## Modify the mod (its development version)

If you want to modify AdvCiv-SAS (or whatever this mod is named), the player "download ZIP" options do not include all files (images, some texts, etc.) as they are not needed just to play yet take significant size needlessly.

You'd need to git clone this repo or some similar method so that the exclusion list at [`.gitattributes`](/.gitattributes) is not applied.

If you rebrand/fork AdvCiv-SAS, the runtime display/project name is centralized through `[CONFIG] Name` in [`AdvCiv-SAS.ini`](/AdvCiv-SAS.ini); see [KI#110.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-110.2) for the startup rationale.

The INI filename follows the actual installed mod-folder name, while `[CONFIG] Name` is the branded name shown by runtime UI/logging/replay code. Folder-based theme/resource paths still need manual review when the installed folder is renamed; see [Main Changes Guide: Mod Name/Version](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#mod-nameversion).

## Where to download more/other mods

If you want to try/play other mods than AdvCiv-SAS or browse them (but you may already know if you downloaded this, still, or if not, maybe this can help you too), consider visiting, among other possible sources/websites:

- ModDB (but does not have as much mods i think, AdvCiv (base mod) is not listed for example (which is the most interesting of the AdvCiv mods i think, except my awesome (xd) mod maybe as interesting maybe as AdvCiv)): [ModDB website (Civilization 4 Mods)](https://www.moddb.com/games/civilization-iv/mods).
