# Performance (Roblox)

The owner, 16 Nov 2026, playing in Studio: "I think the hologram is super laggy?? something lags really badly in the
training hub". This page covers what was slow, how it was measured, what changed, and how to measure again.

## The cause: the old training mirror (37 ms a frame)

In the owner's own Play test, standing in training at (-65, 243, -8313): **9.5 to 12 fps, an 84 ms frame, of which
40 ms was render CPU** (`Stats.RenderCPUFrameTime`). Heartbeat (0.2 ms) and physics (1.1 ms) were small.

To prove the cause, the old mirror was rebuilt Play-only in training, as it was before training's push 27 and
Hologram v447:
- a full 1.8x clone of the avatar, with its layered clothing and the idle animation playing;
- a new CFrame every frame;
- Neon plus 6 scanline `Texture`s on each of its 48 parts (288 Textures);
- **every part's Transparency and Color, and every Texture's Transparency and OffsetStudsV, written every frame**.

| training, Studio Play (60 fps cap) | fps | render CPU |
|---|---|---|
| new mirror (still statue, plain Neon) | 60 | 6.3 ms |
| no mirror | 60 | 6.2 ms |
| old clone, plain (layered clothing, animation, moving) | 60 | 6.0 ms |
| **old mirror, full (with the per-frame writes)** | **22** | **43.1 ms** |
| old mirror, per-frame writes stopped | 60 | 6.1 ms |

So the lag was the per-frame property writes on hundreds of Textures and parts. Each write makes the renderer redo
that object. Layered clothing, the playing animation and the moving root cost nothing measurable.

**Already fixed before this pass, by the owners:**
- Training push 27 (TrainingDoors): the mirror is a still statue. Layered clothing, tools and joints are gone, it
  is posed once and anchored, and it is rebuilt only when your character or appearance changes.
- Hologram v447 (VFX, commit 1bd5519): no Texture objects. The `lines` look is ForceField material. Parts are
  written only during the build-in and scan-out, and only when a value changes.

**Rule for every client effect:** never write properties on many instances every frame. Write once; animate with
the GPU (materials, Beams, ParticleEmitters, a Highlight); or write only when the value really changes, and only
for what is near and on screen.

## The rest of the frame, measured (training, after the mirror fix)

Each suspect was switched off on the client, one at a time, 2 s per sample:

| change | render CPU |
|---|---|
| baseline | 6.2 ms |
| the three Rooftops and Map.Models out of the client's world | 3.9 ms |
| plus the hub's Rotunda and Playground (only training left) | 3.7 ms |
| every light in the place off | 6.0 ms |
| every light's shadows off | 6.2 ms |
| `Lighting.GlobalShadows` off | 5.8 ms |

On this PC, lights and shadows cost almost nothing. The geometry of the far maps costs about 2.5 ms. That is now
removed by ZoneCull (below). No lamp budget is needed. Keep shadow-casting lights where they are (hub 9, training 5,
`R.check` caps the hub at 11).

## ZoneCull: each client draws only where you are

`StarterPlayerScripts.Jankfire.ZoneCull` (`roblox/src/client/ZoneCull.client.luau`).

- **Pieces.** Every child of `workspace.Map` with 200 or more parts (Rooftop, Models, RooftopV2, RooftopV3), every
  such child of `Map.Hub` (Rotunda, Playground, TrainingGround) and every match copy in `Map.ArenaCopies`. Small
  folders always stay: spawns, doors, zones, queue pads, barriers.
- **Hiding.** A piece is moved, on this client only, to `ReplicatedStorage.ZoneCullHidden`, which is not drawn.
  This happens once neither your character nor your camera has been within 250 + 60 studs of its box for 1 s.
- **Showing.** A piece comes back the same frame your character or camera is within 250 studs of its box. The check
  runs in PreSimulation, so a teleport lands on a floor, and in PreRender. In a match, the arena named by your
  `Arena` attribute also stays.
- **The server.** It keeps the real map, so hits, matches, spawns and other players are untouched. Its changes to a
  hidden piece still arrive. A rebuild that swaps in a new instance is picked up within 2 s.
- **Switch.** Set the `workspace` attribute `ZoneCull` to `false` to show everything, in Edit or on one client. The
  script's own attribute `Hidden` lists what is hidden now.
- **For script writers.** A hidden piece is missing from `workspace`:
  - TrainingDoors' `trainingGround()` returns nil while TrainingGround is hidden, and rescans within 2 s of its return.
  - GunHatsClient's racks also look in `ZoneCullHidden`.
  - HubHolo's holograms are already off outside the hub.
  - Anything new that finds map parts by path, or keeps a list of them, must cope with the piece being away.
- **Teleport test, 16 Nov.** Training → Rooftop v3 → hub → back lot. Each target piece was back on the arrival frame,
  with no drop in the root's height. The hide list was right at each stop.
- **Match in a copy, 16 Nov.** Ghost matches held RooftopV2 and RooftopV3, then a real match was started with the
  player in it (`JankMatchTest` "ghost" with the player), so it went to `ArenaCopies.RooftopV2_copy1`.
  - Inside it, the copy was drawn (4,301 parts) and the floor below was the copy's. Photo:
    `roblox/docs/perf/match-copy-zonecull.jpg`.
  - Back in the hub after the match, the Rotunda was back, everything else was hidden, and the copy the server
    destroyed was gone from `ZoneCullHidden` as well (the server's Destroy reaches a hidden piece, a few seconds
    after you leave).
  - A small saving is still possible: in a copy, the original arena stays drawn, because it is kept by the `Arena`
    attribute's name. That rule could be skipped while your body is inside another piece.
- **Network ownership.** Unanchored map parts are NPCs anchored at the root, so a hidden floor can't drop them. Dummy
  debris belongs to whoever is near it, and anyone that close has training drawn.

| Studio Play, render CPU | cull off | cull on |
|---|---|---|
| training | 6.3 ms | 4.0 ms |
| back lot | 6.3 ms | 3.9 ms |
| hub | 6.8 ms | 4.2 ms |

## Films: nothing pops in (CullKeep, CineKit.prewarm)

The owner, 27 Nov: "Things pop in because it renders as the clip plays". A film's lens cuts to places your body isn't,
so the map piece it shows could still be put aside by ZoneCull, and meshes and pictures nobody has drawn yet load while
the shot plays.

- **The keep hook.** `client/CullKeep.luau` holds asks: `CullKeep.keep(key, { names = {...}, points = {...}, seconds = n })`,
  `CullKeep.release(key)`. ZoneCull keeps a piece an ask names, or one within its margin of an ask's point (exactly
  like the camera rule), and brings it back the frame the ask arrives. `CullKeep.pieces(points, names)` gives the pieces
  those keep (ZoneCull fills in the lookup).
- **`CineKit.prewarm(shots, opts) -> warm`** yields at most `opts.timeout` (default 4 s). Run it before the film: under
  a black lead, an open, a sting, a countdown, a loading moment; never as a frozen screen mid-film. It
  1. turns every shot's camera spot and look point (u = 0, 0.5 and 1) plus `opts.points` into a keep;
  2. waits two frames for ZoneCull, then runs `ContentProvider:PreloadAsync` on everything those pieces and `opts.sets`
     use: meshes, textures, SurfaceAppearances, decals, clothes, sounds, animations, particles, beams, images (one
     instance per asset id), plus `opts.anims` and `opts.sounds` ids;
  3. returns `warm = { ok, waited, assets, pieces, release() }`.
  `opts.keep = false` loads the assets only (the pieces are looked up, hidden or not, but nothing is brought back or
  kept drawn): for loading well ahead, as ZOMBIES does from the moment a party picks the mode.
  Hand it to `CineKit.play(shots, { pre = warm })` and play releases it at stop, or call `warm.release()` yourself.
- **Mesh detail.** A game script can't change `RenderFidelity` ("Cannot change SolidModel RenderFidelity during
  Run-Time"). Set a film's hero meshes to Precise in Edit, on the kit. The zombies helicopters are Precise.
- **Fetched is not drawn (finishers, 27 Nov).** A mesh is only built for drawing once it is in the workspace.
  Preloading fetches the asset, but a clone made on a film's first frame still pops in.
  - The case: Tidecrest's katana and sheath were placed, and fetched (`GetAssetFetchStatus` Success), from frame 1. They
    were cloned into the workspace on that frame and showed up 5-7 frames into the first shot, with the preload and
    without it. The set, built ahead and parked, never had the problem.
  - The rule: during the prewarm, before the first frame, park every film object in the workspace (out of view: the
    warm stage, under the set's floor), and let the film take those copies (`FinisherPro` `parkKit`).
  - A second run in the same session hides the problem, because the meshes are built by then. Check the first film of a
    fresh Play.
  - The zombies extraction film does it too (`ZombieCine` `parkCast`): at the call, 90 s before, the crew member with his
    helmet and a seated copy of each other squad member are built and parked at (-4000, 3000, -40000); the film takes
    those copies, a fresh one only if none is parked. The intro's gate crowd is placed at the gate from the black lead.
- **See-through parts behind Glass aren't drawn.** A part with Transparency > 0 behind a Glass-material surface (a
  window) doesn't show: the zombies crew member's Glass visor came on only as the helicopter door slid open, with a
  white glint (27 Nov). A film prop seen through a window: opaque (the visor is SmoothPlastic + Reflectance now).
  - Bodies too (finishers): a copy of each player's look is parked at the scenes' warning, off-map under the stage
    (`Finisher` `parkBodies`), so the film's own copies of them draw whole from frame 1.
- **A film's first frame after a light change is mis-lit.** A film that puts on its own Lighting (night, exposure,
  atmosphere) on its first frame shows that frame wrong: bodies pale and see-through, props black. The renderer catches
  up a frame later. Hold the first frames black (the finishers' scenes: 3 frames, 50 ms) as a cut from the game reads.
- **Strip the game's own systems off a film's body copies at once.** The replay ghosts carry the `TPRig` tag, so
  ThirdPerson draws a gun on them. Untagged 0.05 s late, it drew the gun again for 2 frames: from High Noon's overhead
  lens a brown shape stood where the victim was. The scenes now delete `TPGun` / `TPItem` / `TPRigArms` / `HeldWeapon`
  and untag the copy the moment they take it.
- **Broken surfaces show up as pop-in too.** "Failed to upload TexturePack ... Referenced Asset 9 is NOT found" means a
  SurfaceAppearance names a glTF texture index that was never uploaded (the zombies helicopters' glow pieces, fixed by
  pointing their emissive mask at the glow atlas). Studio's output lists every one at load.
- **Checked, 27 Nov (zombies, Studio, frames at 30 fps):**
  - the keep: from the hub, with the school's original put aside, a prewarm on it brought it back (385 assets, 0.98 s)
    and it went away again 1 s after the release;
  - the news intro: 1.4 s black lead, 1,566 assets, 5 pieces, every cut clean;
  - the extraction film: the prewarm runs at the call (509 assets, 0.32 s, 90 s ahead) and the helicopter is sharp
    from the film's first frame. Before, it was drawn as the shot started and its texture came in blurry over 6 frames.
  - Before/after clip: `roblox/docs/perf/popin-before-after-27nov.mp4`.
  The frame check: `tools/roblox/popscan.py` lists the frames where one part of the picture jumps (a cut, a flash, a
  pop-in); look at the ones that aren't cuts.

**Live servers (3 Dec 2026).** The owner, after playing live: "Certain things don't render before the start of the
cutscene like the helicopter renders after the guy spawned ... In the winning cinematic for hunters sometimes stuff pops
in too." Studio has no latency, so the 27 Nov checks were clean. StreamingEnabled is off, so it isn't streaming. On a live
server:
- a film whose clock is the server's starts late, by the ping, and skips its opening;
- anything the server makes for the film (a helicopter, a cast body) arrives after the start;
- that thing's meshes and textures are fetched then, cold, while the film plays.

The fix is in CineKit (commit 0bb4f5f, Studio v1813; its header has the API):
- `CineKit.prewarmStart(spec)` starts the work in the background as soon as the film is known. `spec.need` waits for
  what the server makes, until it's on this client and has stopped growing. `spec.images` draws GUI pictures once.
- `warm.await({ hold = true, draw = true, timeout = 2.5 })` at the film's start: a black cover (DisplayOrder 60) goes
  up, it waits up to 2.5 s, then the camera visits every shot's view for 2 frames under the cover, so each mesh and
  texture has been drawn once.
- `CineKit.play(shots, { pre = warm })` draws its first 3 frames under the cover, then lifts it.
- `spec.stream` does nothing unless StreamingEnabled is turned on. If it is, each spot gets
  `RequestStreamAroundAsync`, first shot first, and Studio warns about a needed Model that isn't
  `ModelStreamingMode = Persistent` (the server sets that).

The test: Studio's `settings().Network.IncomingReplicationLag = 0.3` (back to 0 after). The server sets the film's start
time, then makes a ServerStorage model 0.4 s later, as the extraction helicopter is made. Each film frame was logged:
visible or not, the model there or not, its meshes fetched or not (`ContentProvider:GetAssetFetchStatus`).

| | film shown from | visible frames without the model | visible frames with its meshes still loading | held |
|---|---|---|---|---|
| before (play at the signal, server clock) | 351 ms in | 19 | 92 | none |
| after (prewarm need + hold + draw) | 56 ms in (3 frames under the cover) | 0 | 0 | 2.75 s |

The hold was the cap: the 22 cold meshes took 2.7 s to download (timed apart: found at 0.45 s, assets listed at
0.48 s, done at 3.22 s). Start the prewarm as soon as the film is known and the hold is zero. Clips are in the notes'
`video/cinekit_prewarm_test_BEFORE/AFTER.mp4`.
- **The order (push K, e833ca3 + 0dfcf74, Studio v1845):** what's known (spots, sets, clips, sounds, pictures) is fetched
  at once, and `need` is waited for alongside. Only what the needed instances add is fetched after they arrive, with
  asset ids shared between the two batches. Zombies' extraction had held 0.69-0.85 s, its 573 assets queued behind a
  helicopter that comes 55 s after the call. Test: the zombies heli kit in `sets`, the server cloning it 2 s after the
  signal, lag 0.3 s. Kit listed at 0.04 s, heli found at 2.07 s, done at 2.08 s, await held 0.07 s (just the draw pass).
  A real extraction in Studio after K (zombies-fix): all in, held 0.20 s, 584 assets, 0 missing.
- **The cover stays CineKit's** (hunt-mode, 4 Dec): a film that saves and restores every HUD screen's `Enabled` saved
  the cover while it was up and turned it back on: black for good. CineKit now puts the cover's `Enabled` back to what
  it wants, whoever sets it.
- **Trap, a film without a flag:** pass `flag` to play. MenuCursor clears `LoadoutOpen` once it has been true for
  0.5 s with no menu and no `Finishing` flag, and the hub's dock and top bar came back mid-film (the bare test film).
- **The finishers** now run their set's prewarm in the background and hand it to the scene. A scene that isn't ready
  holds on black at its first frame, with its clock stopped, for up to 2.5 s (`Scene.ready`, `Finisher.luau`
  `HOLD_MAX`), then plays its 3-frame black lead. Tidecrest in Studio: cold (no warning first) held 2.51 s; warmed
  as in a match, it held 0 ms.

## Joining: what a client downloads, and the join screen (28-29 Nov 2026)

The owner, after playing the live game: "Big thing is fixing the initial loading into the experience!!".
`workspace.StreamingEnabled` is false (checked in the 27 Nov place), so a joining client gets ALL of Workspace and
ReplicatedStorage before `game.Loaded`. The server spawns you right away (Fight.addPlayer → LoadCharacter), so the
wait is that download.

**What it was (27 Nov place, parsed offline from Studio's auto-recovery file; 29 Nov in Studio):**

| sent at join | instances | data |
|---|---|---|
| Workspace (Map) | 74,932 | 24.6 MB of properties (compress ~7x) + 10.4 MB collision hulls |
| ReplicatedStorage | 5,278 | 3.4 MB of properties + 5.1 MB collision hulls |
| built by the server at start (MeshSwap's Map.Models for Rooftop v1, NPCs, boards...) | ~10,900 | |
| client scripts | 184 | 4.7 MB of source |
| **total the server counts for a joiner** | **91,059** | **14.7 MB of unique hull data** |

- **Collision hulls were the biggest cost.** Every MeshPart's `PhysicalConfigData` goes with it, and it doesn't
  compress. But 22,962 of 23,470 MeshParts have CanCollide, CanQuery and CanTouch all off (the maps collide on their
  invisible `Solid` boxes), so nothing ever uses those hulls.
- **Spare maps** were in the join: Rooftop v1 (10.5k, plus ~3.5k MeshSwap builds at start; not in ArenaPool), the
  school spares v1 and v2A (5.4k; Enabled false, ZombiesMap false), Map.Hub.Concourse (2.5k; HubTravel.OFF).

**What changed (phase 1, no change to play or looks):**
1. `CollisionFidelity = Box` on every decorative MeshPart (all three flags off, anchored or massless) in Workspace,
   ReplicatedStorage and ServerStorage templates. Left as they are: rigs (Humanoid / AnimationController), door
   parts (attribute `Shut`, `DoorBlock`), anything with "Hunt" in its full name (HOUSE HUNT's Edit checks read real
   shapes), `ReplicatedStorage.JankfireZmKit` (ragdolls). Tool: `ServerStorage.PolishBackup.JoinWeight`:
   `report()`, `box({ dry = true })`, `box()`. **It is slow: Studio rebuilds each shape from its mesh asset** (22,279
   meshes in one call took 50 minutes on 29 Nov and blocked every MCP call); it now does at most 2,000 per call:
   call it again until it reports 0 left.
   **Run `box()` again after a map rebuild or new skins**: `JoinLoad.server` warns in Studio Play when hulls are back.
2. Spare maps moved (not deleted) into `ServerStorage.MapSpares`: `JoinWeight.park(name)` / `unpark(name)` /
   `parked()`. Nothing in the game reaches them: ArenaPool has no Rooftop (Map.Arena = RooftopV2, so Arena.DEFAULT's
   "Rooftop" is never used), the zombies queue lists only ZombiesMap = true schools, and `HubTravel.OFF` has the
   Concourse (it isn't on the HUBS list; a saved LastHub of it falls back to the default hub). **Edit-time switches
   that need the map back first, `JoinWeight.unpark(name)`, then park it again after:**
   - `PolishBackup.RooftopV3`'s `R.build()` (v3 copies v1's hit boxes from `Map.Rooftop`) and `R.use("v1" | "all")`;
     `PolishBackup.RooftopV2`'s v1 switch; the old SeriousPass / StructurePass (they `WaitForChild("Rooftop")`);
   - `PolishBackup.WebArena`'s `W.schoolVariant("v1" | "v2A")` (a parked school reports "not built");
   - bringing the Concourse back: unpark it, then delete its line in `HubTravel.OFF`.
   - Not needed for a zombies TEST on a spare school: Zombies' `source(name)` also finds a school parked there
     (zombies-fix's change, in its next push).
3. **The join screen**, `ReplicatedFirst.JankLoading` (`src/first/JankLoading.client.luau`), UiKit B BROADCAST: a
   black slab, JANKFIRE, one bar, LOADING. Its bar follows the instances received against the server's count
   (`JoinLoad.server` writes `Expect` on it). It stays until your body is in a hub (player attribute `Hub`), then until
   the meshes and pictures within 220 studs of your spawn are in (at most 4 s), then fades. In Studio it goes as soon
   as your body is placed (workspace attribute `LoadScreenStudio = true` for the full screen). Others can wait on
   the player attribute `JankLoaded`. THE HOUSE place can reuse it (attribute `PlacedAttr`).

**Measured (Studio Play solo: loopback, so this is the client's own work, not bandwidth; bytes aren't reported):**

| Studio Play (saved as v1677) | instances the server sends | unique hull data | server place loaded | client loading finished |
|---|---|---|---|---|
| before | 91,059 | 14.7 MB | 2.63 s | 8.32 s |
| after | 69,305 (-24%) | ~1.2 MB | 2.22 s | 6.97 s (-16%) |

- The times are Studio's own Play waypoints in the Studio log (`PSMServerLoadedCB`, `PSMClientLoadingFinished`, ms
  since Play start). Seven Play tests before the change, that day: client loading 4.6 to 8.3 s, growing with Studio's
  memory. Compare runs at similar Studio memory, and skip the first Play right after a long Edit operation (it ran at
  14.1 s while Team Create was still syncing).
- Loopback hides the network: a live joiner also stops downloading ~13 MB of incompressible hull data, so the live
  gain is larger than these numbers. Studio Play doesn't report bytes received (`Stats.DataReceiveKbps` stays 0).
- **Parking side effect, fixed:** `CollectionService:GetTagged` also returns tagged parts in ServerStorage, so
  HubNPCs built (and tried to seat) NPCs inside the parked maps. HubNPCs and HubSeats now skip spots outside
  Workspace (MiniGames already checked `IsDescendantOf(Map)`). Any new tag-driven builder must do the same.
- **Restore the Box change on one map** (exact for maps that had no Box meshes before, as the school, Backrooms and
  SuburbV2 had none): every MeshPart under it with CanCollide, CanQuery and CanTouch all false back to
  `CollisionFidelity.Default` (no builder in the repo sets fidelity, so Default is what they were).

**Phase 2a, 3 Dec 2026 (place version 1711): the arenas off the join, and a join screen that waits for the hub.**
- `server/ArenaStore.luau`: when a server starts, the 14 arenas in ArenaPool (24,425 instances) move to
  `ServerStorage.ArenaStore`; an empty stub with the same name, attributes and pivot stays in Map (the default arena's
  stub keeps a copy of its Spawns). `Matches.claimSite` then plays every match in a copy of the stored arena, the path a
  match always took when its arena was busy. Edit mode is untouched. Switch: Map attribute `ArenaStore = false`.
  Anything that clones an arena by name must clone `ArenaStore.template(name)` (HuntRound's copyMap, test rounds only).
- The owner, 3 Dec, "can the loading screen load until it's sure everything is loaded" (after the 4 s cap they saw an
  empty sky behind the menu: the hub's meshes still downloading): the screen now waits for every mesh and picture within
  700 studs of the spawn, the camera on your body and 6 drawn frames, 45 s from the start at most (`TimedOut`), and hides
  Roblox's own top bar until it goes.
- JoinWeight's Box pass also skips HOUSE HUNT's kit templates (`JankfireMeshes.hh_*`, `hp_*`, `hx_*`): 409 of them were
  put back to Default on 3 Dec (the house is built from them; hunt-mode's checks want real shapes).

| Studio Play | instances the server sends | game.Loaded | body in the hub | join screen gone | client loading finished |
|---|---|---|---|---|---|
| phase 1 (v1688, 29 Nov) | 69,305 | 2.64 s | 7.96 s | 8.65 s | 6.97 s |
| phase 2a (v1711, 3 Dec) | 44,002 (-36%) | 1.23 s | 4.30 s | 5.51 s | 4.09 s (today's two runs before it: 4.67 / 5.85 s) |

Checked in Play on v1711: ghost matches on RooftopV3 (pool water in the copy, none left where the stored one was),
Gut (walled, own sky), Crate (web arena) and DesertV2 (storm): each copy the same instance count as its stored arena,
KillY / SkyY / CentreX, Victory spot, TeamSpawns. Me in a Forest copy: Forest's look (HubLook), ZoneCull keeps the copy,
ForestLife's flashlight and blinkers. Me in a Gut copy: GutSky, GutLife's heart beating, then a won match: the victory
scene from the copy's map spot ("scene, winner 1, 1 on stage, map spot"). A ranked queue match (startQueued, the path of
cross-server and private duels) took a fresh Gut copy. Every match start path (pads, map rooms, QUICK JOIN, classic
modes, ranked, cross-server, private duels) goes through claimSite.
- Cost moved, not removed: each match start now sends its copy (141 to 4,620 instances) to every client, a hitch in the
  hub, as a second match in an arena always did.

**The void after the screen, and rejoining your hub (3 Dec 2026, place version 1724).** The owner: "you were still
floating in the void for upwards 20 seconds until you spawned in the hub".
- The join screen ends only when your body is placed (Hub, Arena, ZmArena or Hunt set), a ray from the root finds a
  floor, the world within 700 studs is fetched and 6 frames are drawn; 45 s from the start at most, and then it warns
  why. Before, a 12 s body wait could end it with the body still in the void.
- `JoinLoad.server` stamps each join on the server's clock (ServerStartT, JoinT, JoinReadT, JoinCharT, JoinPlacedT), and
  the screen prints one line, `[JankLoading] world .. s, body .. s; server: boot->join .., join->LastHub read ..,
  join->body .., join->placed ..`, in a live client's F9 console. That line names where a slow join's time goes.
- Rejoining never put you back in your last hub: the first spawn didn't wait for the LastHub DataStore read, and the hub
  tracker then saved where you had spawned over it. Now `HubTravelServer` sets `HubRead` once the read lands, the
  tracker writes nothing before it, the first spawn waits for it 1.5 s at most (`Matches.spawnAt` ->
  `HubTravel.awaitRead`), and a read that lands later moves you on to the saved hub once your body is in the default one
  (unless you're already in a match, a mini-game or a party room).
- Studio's first DataStore read takes about 4 s; that's what the late move is for. Rejoin test: travel to the Hotel,
  save, rejoin: spawned in the Grand at 2.5 s, read at 3.9 s, moved to the Hotel, screen gone with the Hotel loaded.
- With 0.5 s of simulated replication lag (`settings().Network.IncomingReplicationLag`): world 1.05 s, body 2.02 s,
  screen gone 3.86 s, no timeout. The play-of-the-match replay on a copied arena (a dummy killed in a RooftopV3 copy):
  the camera went Scriptable, the replay ghost drew, and all 134 map parts the replay camera uses came from the copy.

**No body from the server (4 Dec 2026, place version 1799).** The owner, on the live game: "I waited a bit in the
loading screen then after it brought me in I was in the void for like 30 seconds died and then I could move around".
Their own client log (`%LOCALAPPDATA%\Roblox\logs`, 01:44 UTC, a fresh server) had `[JankLoading] gave up at 45 s: no
body ... join->LastHub read 0.1 s, join->body ? s`: the server made no body for 45 s. LastHub, streaming (off) and
anchoring were not it. The server's spawn is `Fight.spawn` -> `Player:LoadCharacter()`, which on a live server fetches
the avatar; a failed one returned with no body and nothing tried again, and a body Roblox makes before the server places
it stands at (0, 0, 0), in empty space (there are no SpawnLocations in Workspace), where the fall line killed it.
- `Fight.spawn`: a failed or empty LoadCharacter tries again (1, 2, 3, 3, 3 s, then the watchman); a spawn point that
  errors falls back to the arena's spawns instead of leaving `spawning` set for good; a placed body has its fall speed
  zeroed.
- The watchman (`Fight.init`): a player who has never had a body 8 s (`Fight.JOIN_KICK`) after their fighter was made,
  with no spawn under way, gets one asked for again (every 5 s, 10 times at most, `JoinKicks`); a LoadCharacter still
  out after 15 s is warned in the server log.
- `Main.server`'s fall line skips a body while its LoadCharacter is still under way.
- The join screen: with no body at MaxWait (45 s) it stays, "WAITING FOR THE SERVER", Roblox's menu back (Leave works),
  up to NoBodyWait (180 s); a late body gets LateBody (20 s) to be placed and the world round it drawn.
- Stamps (server clock, first of each): workspace `FightInitT`; per player `JoinFightT`, `JoinSpawnT`, `JoinLoadT`,
  `JoinLoadedT`, `JoinLoadErr`, `JoinKicks`. The F9 line now reads `boot->join, boot->fighters, join->LastHub read,
  join->spawn asked, join->LoadCharacter back, join->body, join->placed` plus any LoadCharacter error, re-asks and hold.
- Studio test (one Play): LastHub saved as the parked Concourse, Fight's attribute `TestFailLoads` = 7 (Studio only:
  fails the next n loads), JankLoading `MaxWait` 6, 0.5 s lag: screen held at 6.0 s, 5 retries + 2 watchman re-asks,
  body at 14.4 s, placed in the Grand (the parked hub fell back), screen gone at 14.6 s with the area fetched; a death
  after respawned in 3.4 s. `concourse`, `lanes`, `lab`, `hublab` all resolve to nothing, so the Grand.
- Same turn: `JoinWeight.box()` set 2,397 new decorative meshes (today's rebuilds) to Box; its skip list now covers
  every `JankfireMeshes.hh* / hp* / hx*` kit (HOUSE HUNT's `hh2_` included).
- Box and builders (the hub session, 4 Dec): Box makes a mesh's collision its bounding box, so a builder that finds spots
  by raycasting onto kit pieces (HubKit's `K.seatsOn`) lands on the box tops: the rebuilt hubs lost their sofa seats.
  Place seats before `box()`, or from template attributes, never from a mesh's collision.

**Still on the table (measure first):** travel hubs on demand (their Scenery holds the spots NPCs, mini-games and the
armory are built from; audit in side-session-notes .../join-load-28nov.md), training behind the gate, the background preloads
(Arsenal, GunHats, Fx, KillFx) waiting for `JankLoaded`. StreamingEnabled stays off: about 100 client paths find map
parts by path, films park objects far off-map, and server teleports would need RequestStreamAroundAsync.

## Before and after

| | fps | frame | render CPU |
|---|---|---|---|
| training, owner's test, before | 9.5 to 12 | 84 ms | 40 ms |
| training, now | 60 (Studio's cap) | 16.7 ms | 4.0 ms |
| back lot / hub, now | 60 | 16.7 ms | 3.9 / 4.2 ms |

Studio Play runs the server and the client in one process, and an unfocused Studio window throttles, so a real
client will do better than these numbers. Compare the relative costs, not the absolute ones.

## How to measure

In a Play test, from the Client datamodel (`execute_luau`):

```lua
local RS, S = game:GetService("RunService"), game:GetService("Stats")
local n, sum, rc = 0, 0, 0
local c = RS.RenderStepped:Connect(function(dt) n += 1; sum += dt; rc += S.RenderCPUFrameTime end)
task.wait(2); c:Disconnect()
return string.format("fps=%.1f rcpu=%.1f ms", n / sum, rc / n * 1000)
```

- **Isolating a suspect.** Switch it off on the client, measure again, then put it back. For example: reparent a map
  piece to a folder in ReplicatedStorage; set `Enabled = false` on lights; park `MirrorSpot` (`Parent = nil`) and the
  mirror drops itself.
- **More stats.** `Stats.PerformanceStats` (CPU, GPU, Memory) and `Stats.RenderBreakdown` (tris and draws per pass)
  can also be read.
- **Rebuilding something old Play-only.** Do it the way the old mirror was rebuilt above: it proves a cause without
  touching the place.
