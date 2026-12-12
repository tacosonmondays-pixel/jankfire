# Avatars: one body, one set of moves

The owner asked for this on 12 Dec 2026:

> can we lock it to default running and jumping animations I have a custom to jump and in game my legs do like a spin which is funny but it has to be consistent also what do we do about people with offet size avatars I think people call them minis

Since v1367 every gun hits the body's real parts (`shared/Hitbox.luau`). A small body is a small target. It also sits lower behind cover and sees from lower down. So every player gets the same body and the same movement clips, wherever they are (hub, training, matches).

The work happens in `server/BodySize.server.luau`, with a hit floor in `shared/Hitbox.luau` and the movement-clip lock in `shared/DefaultAnims.luau` (run by the server and by `client_root/DefaultAnims.client`). Two client scripts read the fitted hip: `Move.client` and `CrouchPoses`.

## What happens on every spawn

| Step | When | What |
|---|---|---|
| `HitStd` attribute | as soon as the body exists | Hitbox treats the body as a player: each part hits as at least that part's size on Roblox's standard body (`Hitbox.STD`) |
| Animation guard | as soon as the body exists (R15), on the server and on the player's own client | Any clip the avatar loader writes into the idle/walk/run/jump/fall/climb/swim slots of `Animate` is replaced at once by Roblox's own clip. The client half is needed because the pack reaches the client one frame before the server's fix: without it, the pack's idle played its whole ~3 s loop after every spawn. If `Animate` already started a pack clip, the client stops it and restarts `Animate` |
| Scales | once the appearance has loaded (about 1–2 s) | Height, width, depth and head go to 1, body type and proportions to 0 (classic), and the seven animation fields go to 0. All in one `ApplyDescription`. Clothes, accessories, face, colours, emotes and mood are kept |
| Standard parts | if the root is still more than 0.25 studs off 3 over the feet, or the neck joint more than 0.15 off 4 over the feet | Roblox's standard torso, arms and legs replace the package's (what RIVALS gives everyone). Mini packages always land here. So do short-torso packages, which hide the head lower behind cover (the owner's own neck sat 0.33 low). `PARTS_FOR_ALL = true` gives everyone the standard parts |
| Head size | if the head's biggest side is more than 0.12 off 1.2 studs | `HeadScale` is set so the head is a standard 1.2 |
| Head seat | if the head's neck joint is more than 0.05 off a standard head's for its height | The head's `NeckRigAttachment` is moved so its centre sits at the standard height over the neck (a standard head: 0.586 over the neck for 1.2 tall). The Mini Plushie's head sat 0.24 low |
| `HipBase` attribute | after the fix | The fitted hip height. `Move.client` holds the body at this hip every frame. Before 12 Dec it read the hip once, at spawn, before the fix, so a fitted body stood at its old height. `CrouchPoses` reads it for the slide check |
| Eye | every frame (Move.client) | The camera stands at the root + 1.5. Move takes a root still off 3 over the feet (within the 0.25) back off the camera, so every R15 eye is 4.5 over the feet, as the server's shot origin assumes |

R6 bodies are not resized. They are the R6 standard already. They get `HitStd` and `HipBase` too.

## Measured 12 Dec 2026 (Studio)

The leg spin, measured as the lower torso's turn against the root at the top of a jump:

| Clips | Lower body turn |
|---|---|
| The owner's custom pack (jump clip 130373407996664) | 177° |
| The same pack with our own poses (CrouchPoses) off | 141–155° |
| Roblox's default clips | 2° |

The spin comes from the pack's jump clip itself, not from our code.

Bodies made in Studio, measured as the guns hit them: front area in square studs, rest pose, heights over the feet. The owner's head was 0.36 low before; it now sits at 4.56.

| Body | Head top as made | Hit area as made | Hit area after | Head centre after | What the fix did |
|---|---|---|---|---|---|
| Standard R15 (blank description) | 5.46 | 13.7 | 13.7 | 4.59 | scales to 1 |
| Mini Plushie (bundle) | 3.59 | 4.6 | 13.3 | 4.59 | scales, standard parts, head size, head seat |
| Tiny Blocky (3-stud head) | 4.04 | 9.2 (head 8.7) | 13.5 (head 1.5) | 4.60 | scales, standard parts, head size |
| Small Blocky | 2.39 | 3.9 | 13.3 | 4.56 | scales, standard parts, head seat |
| The owner's slim package at their scales | 4.73 | 8.1 | 13.3 | 4.59 | scales, standard parts (neck 0.37 low) |
| R6 | 5.13 | 13.4 | 13.4 | 4.50 | nothing |

The before/after sheet is `SHEET_avatar_fairness_12dec.jpg` in main's notes folder.

## What it leaves alone

- Emotes: Roblox's own and our trend emotes. `ApplyDescription` keeps the description's emotes, which is why the fix uses the applied description. `GetHumanoidDescriptionFromUserId` returns no emotes.
- The face (MoodAnimation).
- Everything the game plays itself: weapon poses, crouch, slide, prone, finishers, victory scenes, mocap moves.

## What other games do (research, 12 Dec)

- **RIVALS**: R15, scales locked at 1, torso/arms/legs swapped for the classic blocky parts, the head left to the player, default animations forced.
- **Jailbreak**: scales small avatars up and gives everyone a minimum hitbox.
- **Combat Warriors**: R6 with scales locked.
- **Arsenal, Phantom Forces, Bad Business, Counter Blox**: their own character models.
- **Murder Mystery 2**: real-part hits with minis left tiny, a common complaint.
- **Roblox**: Avatar Settings / `AvatarRules` (Dec 2026) can do this per experience. We don't use them:
  - `LoadCharacterWithAvatarRulesAsync` always loads R15, and the owner keeps R6.
  - The animation rule flips the experience-wide `AllowCustomAnimations`.
  - A later `ApplyDescription` drops the rules.

## Known window

The size fix waits for the appearance, about 2 s after spawn. In that time a mini is small. Spawn protection covers it in matches. The animations have no window: the guard runs from the first frame.

## Studio test hook

`ServerStorage.JankBodyTest` (Studio only):

| Op | Argument | Does |
|---|---|---|
| `"fit"` | a Model | Runs the same fix on a stand-in and answers the measure after |
| `"measure"` | a Model | Gives the root over the feet, the head, the scales, and the front area drawn (`areaBody`/`areaHead`) and hit (`hitBody`/`hitHead`) |
| `"make"` | a description table | Builds a stand-in body from it; `rig = "R6"` builds an R6 one |
| `"guard"` | a Model | Starts the animation guard on it |
