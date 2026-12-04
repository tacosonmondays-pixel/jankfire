--!strict
-- RANKED STYLE: how a rank looks (clients only: it makes GUI objects). the Play screen and the player card
-- (ProfileUI's right-hand mark, agreed with the player-cards session) draw ranks with it:
--   RankedStyle.badge(parent, size, ranked) -> a square Frame `size` px across, no text in it. the caller places it
--   RankedStyle.label(ranked) -> "GOLD II", "APEX 2,114", "PLACEMENTS 2/5", "UNRANKED"
--   RankedStyle.color(ranked) -> the colour that line is drawn in
-- `ranked` is a rank view from the server (RankedData.view): { tier = "gold", div = 1..3 or nil, placed, name, r, n,
-- need, mode? } or nil / { unranked = true }. a player card's `ranked` is the player's best mode (RankedData.summary),
-- with the same fields.
-- the badge, drawn from frames (no uploaded pictures): a shield in the tier's metal (Shared.Ranks' colours) with a dark
-- core and 1 to 3 chevrons for the division (III one, I three); a frame round it from Platinum, side blades from
-- Diamond, a crown point from Master, three points for Apex. placements: a pale hollow shield with a dot per
-- placement match (filled = played). unranked: a hollow grey shield with a short dash.
local Shared = script.Parent
local Ranks = require(Shared:WaitForChild("Ranks"))
local Ranked = require(Shared:WaitForChild("Ranked"))

local RankedStyle = {}

local CORE = Color3.fromRGB(18, 20, 24)
local GREY = Color3.fromRGB(120, 126, 136)
local PALE = Color3.fromRGB(196, 200, 208)

local metal: { [string]: { color: Color3, deep: Color3 } } = {}
for _, t in Ranks.TIERS do metal[t.id] = { color = t.color, deep = t.deep } end

local function new(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in props do (o :: any)[k] = v end
	if parent then o.Parent = parent end
	return o
end

local function unranked(v: any): boolean
	return v == nil or v.unranked == true or (type(v.n) == "number" and v.n <= 0 and v.placed ~= true)
end
local function placing(v: any): boolean
	return not unranked(v) and v.placed ~= true
end
local function tierIndex(v: any): number
	for i, t in Ranked.TIERS do if t.id == v.tier then return i end end
	return 1
end

-- ------------------------------------------------------------------ Party Ranked's badges (the classic modes' ladder)
-- each tier's badge hints at what it is made of, drawn clean from frames like the duels' shields: a damp napkin with its
-- corner folded, a taped cardboard box, a kraft bag with a crinkled top, a roll of duct tape, a riveted metal plate, a
-- framed glass pane, a rubber duck in a small crown. the division is 1 to 3 round pips under it (III one, I three)
local PARTY: { [string]: { color: Color3, deep: Color3 } } = {
	napkin = { color = Color3.fromRGB(226, 234, 242), deep = Color3.fromRGB(150, 176, 204) },
	cardboard = { color = Color3.fromRGB(186, 138, 88), deep = Color3.fromRGB(122, 84, 48) },
	paperbag = { color = Color3.fromRGB(210, 174, 120), deep = Color3.fromRGB(150, 116, 72) },
	ducttape = { color = Color3.fromRGB(158, 164, 174), deep = Color3.fromRGB(88, 94, 104) },
	sheetmetal = { color = Color3.fromRGB(196, 206, 218), deep = Color3.fromRGB(112, 124, 140) },
	glass = { color = Color3.fromRGB(150, 220, 236), deep = Color3.fromRGB(64, 132, 156) },
	duck = { color = Color3.fromRGB(255, 208, 64), deep = Color3.fromRGB(214, 140, 30) },
}
RankedStyle.PARTY = PARTY

local function isParty(v: any): boolean
	return v ~= nil and (v.ladder == "party" or PARTY[v.tier] ~= nil)
end

local function round(f: Frame, r: number?)
	new("UICorner", { CornerRadius = if r then UDim.new(0, r) else UDim.new(1, 0) }, f)
end
local function box(parent: Instance, name: string, x: number, y: number, w: number, h: number, color: Color3, z: number, rot: number?): Frame
	return new("Frame", { Name = name, BorderSizePixel = 0, BackgroundColor3 = color, ZIndex = z, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(math.max(1, math.floor(w)), math.max(1, math.floor(h))), Rotation = rot or 0 }, parent)
end

local DRAW: { [string]: (Frame, number, any) -> () } = {}
-- (each draws into a square of s px, centred on (s/2, s*0.44): the pips sit under it)
DRAW.napkin = function(b, s, c)
	local cx, cy, w = s / 2, s * 0.37, math.floor(s * 0.54)
	-- a square sheet with its top right corner dog-eared: the sheet less that corner, and the flap folded down over it
	-- (built from straight pieces, so nothing is painted in the background's colour)
	local sheet = new("Frame", { Name = "Napkin", BackgroundTransparency = 1, ZIndex = 2, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(cx, cy), Size = UDim2.fromOffset(w, w) }, b)
	local L = math.max(2, math.floor(w * 0.36))
	local function piece(name: string, x: number, y: number, pw: number, ph: number)
		new("Frame", { Name = name, BorderSizePixel = 0, BackgroundColor3 = c.color, ZIndex = 2,
			Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(pw, ph) }, sheet)
	end
	piece("Left", 0, 0, w - L, w)
	piece("LowerRight", w - L, L, L, w - L)
	-- the flap: the lower left half of the corner's square, cut by a clipped turned square
	local corner = new("Frame", { Name = "Corner", BackgroundTransparency = 1, ClipsDescendants = true, ZIndex = 3,
		Position = UDim2.fromOffset(w - L, 0), Size = UDim2.fromOffset(L, L) }, sheet)
	box(corner, "Flap", 0, L, L * 1.42, L * 1.42, c.deep:Lerp(c.color, 0.4), 3, 45)
	-- two drips hanging under it
	for i, o in { { -0.13, 0.27, 0.1 }, { 0.12, 0.29, 0.14 } } do
		local d = box(b, "Drip" .. i, cx + o[1] * s, cy + o[2] * s, s * 0.065, s * o[3], c.deep, 1)
		round(d)
	end
end
DRAW.cardboard = function(b, s, c)
	local cx, cy, w = s / 2, s * 0.44, s * 0.6
	local face = box(b, "Box", cx, cy, w, w * 0.84, c.color, 2)
	round(face, math.max(1, math.floor(w * 0.06)))
	box(b, "Flap", cx, cy - w * 0.2, w, math.max(1, s * 0.025), c.deep, 3)
	box(b, "Tape", cx, cy - w * 0.08, w * 0.2, w * 0.66, c.color:Lerp(Color3.new(1, 1, 1), 0.45), 3)
end
DRAW.paperbag = function(b, s, c)
	local cx, cy, w = s / 2, s * 0.47, s * 0.52
	local bag = box(b, "Bag", cx, cy, w, w * 0.92, c.color, 2)
	round(bag, math.max(1, math.floor(w * 0.06)))
	-- the crinkled top: a row of small turned squares along its edge
	local n = 4
	for i = 1, n do
		local x = cx - w / 2 + (i - 0.5) * (w / n)
		box(b, "Crinkle" .. i, x, cy - w * 0.46, w / n * 0.72, w / n * 0.72, c.color, 2, 45)
	end
	box(b, "Fold", cx, cy - w * 0.28, w, math.max(1, s * 0.022), c.deep, 3)
end
DRAW.ducttape = function(b, s, c)
	local cx, cy, w = s / 2, s * 0.44, s * 0.58
	local tail = box(b, "Tail", cx + w * 0.28, cy + w * 0.36, w * 0.5, w * 0.2, c.color, 1, -18)
	round(tail, math.max(1, math.floor(s * 0.02)))
	local roll = box(b, "Roll", cx, cy, w, w, c.color, 2)
	round(roll)
	new("UIGradient", { Color = ColorSequence.new(c.color:Lerp(Color3.new(1, 1, 1), 0.25), c.deep), Rotation = 60 }, roll)
	local hole = box(b, "Core", cx, cy, w * 0.44, w * 0.44, CORE, 3)
	round(hole)
end
DRAW.sheetmetal = function(b, s, c)
	local cx, cy, w = s / 2, s * 0.44, s * 0.58
	local plate = box(b, "Plate", cx, cy, w, w, c.color, 2)
	round(plate, math.max(1, math.floor(w * 0.1)))
	new("UIGradient", { Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, c.deep), ColorSequenceKeypoint.new(0.45, c.color:Lerp(Color3.new(1, 1, 1), 0.35)),
		ColorSequenceKeypoint.new(1, c.deep) }), Rotation = 35 }, plate)
	for _, o in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
		local r = box(b, "Rivet", cx + o[1] * w * 0.34, cy + o[2] * w * 0.34, s * 0.065, s * 0.065, c.deep:Lerp(CORE, 0.4), 3)
		round(r)
	end
end
DRAW.glass = function(b, s, c)
	local cx, cy, w = s / 2, s * 0.44, s * 0.6
	local frame = box(b, "Frame", cx, cy, w, w, c.deep, 2)
	round(frame, math.max(1, math.floor(w * 0.08)))
	local pane = box(b, "Pane", cx, cy, w * 0.78, w * 0.78, c.color, 3)
	round(pane, math.max(1, math.floor(w * 0.05)))
	pane.BackgroundTransparency = 0.18
	pane.ClipsDescendants = true
	-- two clean sheen lines across it
	for i, o in { { -0.12, 0.06 }, { 0.12, 0.03 } } do
		box(pane, "Sheen" .. i, w * 0.39 + o[1] * w, w * 0.39, w * o[2] + 1, w * 1.3, Color3.new(1, 1, 1), 4, 35).BackgroundTransparency = 0.35
	end
end
DRAW.duck = function(b, s, c)
	local cx, cy = s / 2, s * 0.48
	local body = box(b, "Body", cx + s * 0.03, cy + s * 0.07, s * 0.58, s * 0.36, c.color, 2)
	round(body)
	new("UIGradient", { Color = ColorSequence.new(c.color:Lerp(Color3.new(1, 1, 1), 0.2), c.deep), Rotation = 90 }, body)
	local head = box(b, "Head", cx - s * 0.12, cy - s * 0.16, s * 0.3, s * 0.3, c.color, 3)
	round(head)
	local beak = box(b, "Beak", cx - s * 0.3, cy - s * 0.13, s * 0.15, s * 0.08, Color3.fromRGB(255, 132, 40), 4)
	round(beak)
	local eye = box(b, "Eye", cx - s * 0.16, cy - s * 0.2, s * 0.05, s * 0.05, CORE, 4)
	round(eye)
	-- the top tier's crown: three small points over the head
	for i = -1, 1 do
		box(b, "Crown", cx - s * 0.12 + i * s * 0.07, cy - s * 0.33 - (if i == 0 then s * 0.02 else 0), s * 0.07, s * 0.07,
			if i == 0 then Color3.fromRGB(255, 240, 200) else c.deep, 4, 45)
	end
end

-- ------------------------------------------------------------------ the rank emblems (4 Dec 2026)
-- the owner: "can the ranked icons be flat 3d? like the rivals ones?", then, after our own Blender set (rank_emblems.py,
-- kept, retired): "can you find free ranked emblems we can use?" and "Use pack A": the RhosGFX "Vector Ranks" pack
-- (CC0, no credit required, no text). tools/roblox/rank_pack_build.py renders the picks from its SVGs: the main ladder
-- on its outlined Shields, Iron to Apex climbing its rank steps and colourways (Onyx 1, Bronze 2, Silver 4, Gold 5,
-- Platinum 7, Sapphire 9, Amethyst 11, Ruby 12: Apex is the big winged crest); the party ladder on its Hexagons (Silver
-- 1 to Gold 12), so the two never mix. the division stays live: 1 to 3 pips under the picture (III one, I three). a
-- tier with no picture, or USE_EMBLEMS = false, draws the frames below as before (and so do unranked and placements,
-- which carry live dots)
RankedStyle.USE_EMBLEMS = true
-- (uploaded 4 Dec 2026 as Images: tools/roblox/rank_pack_build.py, 512 px each)
RankedStyle.EMBLEMS = {
	iron = "rbxassetid://71178679265116",
	bronze = "rbxassetid://85261661017638",
	silver = "rbxassetid://76676810786559",
	gold = "rbxassetid://109242235541037",
	platinum = "rbxassetid://97030732632061",
	diamond = "rbxassetid://88624900728515",
	master = "rbxassetid://82003090286297",
	apex = "rbxassetid://124828786300396",
	napkin = "rbxassetid://117265173242053",
	cardboard = "rbxassetid://79404557571094",
	paperbag = "rbxassetid://140485671817937",
	ducttape = "rbxassetid://115556955258463",
	sheetmetal = "rbxassetid://114623595114721",
	glass = "rbxassetid://106047254932425",
	duck = "rbxassetid://98745710986780",
} :: { [string]: string }
-- (48 px and under: the same emblem filling its frame, with a thin light keyline, so it holds on dark panels too)
RankedStyle.EMBLEMS_SMALL = {
	iron = "rbxassetid://130082479640863",
	bronze = "rbxassetid://95607350252874",
	silver = "rbxassetid://136821775326244",
	gold = "rbxassetid://124837569374857",
	platinum = "rbxassetid://113198712811287",
	diamond = "rbxassetid://126997708135517",
	master = "rbxassetid://99532279255413",
	apex = "rbxassetid://104226962735109",
	napkin = "rbxassetid://83980199942898",
	cardboard = "rbxassetid://97284708717887",
	paperbag = "rbxassetid://123475588785486",
	ducttape = "rbxassetid://104363174472935",
	sheetmetal = "rbxassetid://114916632201540",
	glass = "rbxassetid://74294105700084",
	duck = "rbxassetid://71493217994178",
} :: { [string]: string }

-- ------------------------------------------------------------------ the higher tiers' effects (4 Dec 2026)
-- the owner: "can the higher ones also have effects?". live UI layers over the still picture (it stays clean at 32 px):
--   Gold a shine sweep; Platinum the shine and a pale glow; Diamond shine, glow and glints on its star tips; Master
--   a slow purple glow pulse and embers drifting up; Apex a slowly turning ray burst, a crimson and gold glow pulse,
--   glints and the shine; the party ladder's Glass a glint, the Duck a gold shine and glints
-- painted textures only: the game's soft glow and four-point sparkle, the rays from the licensed VFX Designer library
-- (light_rays: one painted ray fanned, tools/roblox/rank_fx_rays.py), the shine a white silhouette of the emblem under a moving gradient. full effects over 48 px; at 48 and
-- under a faint still glow, no motion. tweens only, nothing written every frame: one slow loop per big badge starts the
-- timed ones, holds while its screen is hidden, and ends with the badge. Settings > RANK EFFECTS (gfx.rankFx) or the
-- particles slider at 0 turns them off
RankedStyle.FX_ON = true
RankedStyle.FX_TEX = { glow = "rbxassetid://107753175681578", sparkle = "rbxassetid://118739981349944", rays = "rbxassetid://123027865015530" }
RankedStyle.SHINE = {
	gold = "rbxassetid://101757007064377",
	platinum = "rbxassetid://72530198540075",
	diamond = "rbxassetid://108125810398279",
	master = "rbxassetid://109402913886929",
	apex = "rbxassetid://91666803601312",
	glass = "rbxassetid://91232588302262",
	duck = "rbxassetid://84596547357385",
} :: { [string]: string } -- (each effect tier's white silhouette: the shine's mask)
local FX: { [string]: any } = {
	gold = { shine = 3.8 },
	platinum = { shine = 3.6, glow = Color3.fromRGB(196, 255, 232) },
	-- (glints in the picture's own 0-1 square: the tips of the pack's star, crown and gems)
	diamond = { shine = 3.4, glow = Color3.fromRGB(110, 160, 255), glints = { Vector2.new(0.49, 0.12), Vector2.new(0.3, 0.33), Vector2.new(0.69, 0.33) } },
	master = { glow = Color3.fromRGB(170, 90, 255), pulse = 2.6, embers = Color3.fromRGB(230, 180, 255) },
	-- (main on the preview: Apex's burst read as an orange smudge small. the rays crisp and thin now (the library's single
	-- painted ray, fanned), the warm glow softer and its pulse gentler: a halo, not an explosion)
	apex = { shine = 3.0, glow = Color3.fromRGB(255, 70, 70), glow2 = Color3.fromRGB(255, 196, 90), pulse = 2.2, rays = Color3.fromRGB(255, 222, 170),
		glowA = 0.64, glowPeak = 0.42, glow2A = 0.78, glow2Peak = 0.58, raysA = 0.25, raysSize = 1.9,
		glints = { Vector2.new(0.49, 0.06), Vector2.new(0.31, 0.36), Vector2.new(0.67, 0.36) } },
	glass = { shine = 4.2, glints = { Vector2.new(0.48, 0.07) } },
	duck = { shine = 3.6, glow = Color3.fromRGB(255, 214, 90), glints = { Vector2.new(0.5, 0.08), Vector2.new(0.87, 0.43) } },
}
RankedStyle.FX = FX
local TweenService = game:GetService("TweenService")
local settingsMod: any = false
local function fxAllowed(): boolean
	if not RankedStyle.FX_ON then return false end
	if settingsMod == false then
		settingsMod = nil
		local lp = game:GetService("Players").LocalPlayer
		local ps = lp and lp:FindFirstChild("PlayerScripts")
		local j = ps and ps:FindFirstChild("Jankfire")
		local m = j and j:FindFirstChild("Settings")
		if m and m:IsA("ModuleScript") then local ok, r = pcall(require, m); if ok then settingsMod = r end end
	end
	if settingsMod and type(settingsMod.get) == "function" then
		local ok1, on = pcall(settingsMod.get, "gfx.rankFx")
		if ok1 and on == false then return false end
		local ok2, pa = pcall(settingsMod.get, "gfx.particles")
		if ok2 and type(pa) == "number" and pa <= 0 then return false end
	end
	return true
end
local function onScreen(o: GuiObject): boolean
	local lc = o:FindFirstAncestorWhichIsA("LayerCollector")
	if not lc or not o:IsDescendantOf(game) then return false end
	if lc:IsA("ScreenGui") and not lc.Enabled then return false end
	local p: Instance? = o
	while p and p ~= lc do
		if p:IsA("GuiObject") and not p.Visible then return false end
		p = p.Parent
	end
	return true
end
-- (4 Dec 2026, the Studio test: a ScreenGui with Global ZIndex put ZIndex 0 glows under the panel behind the badge.
-- every layer now counts up from the badge's own ZIndex: glow z0 + 1, the emblem z0 + 2, the shine + 3, sparkles + 4,
-- which keeps the order under either ZIndexBehavior)
local function addFx(holder: Frame, s: number, artH: number, v: any, z0: number)
	local fx = FX[v.tier]
	if not fx then return end
	local T = RankedStyle.FX_TEX
	local mid = UDim2.fromOffset(s / 2, artH / 2)
	local function img(name: string, tex: string, size: number, z: number, color: Color3, alpha: number): ImageLabel
		return new("ImageLabel", { Name = name, BackgroundTransparency = 1, Image = tex, AnchorPoint = Vector2.new(0.5, 0.5), Position = mid,
			Size = UDim2.fromOffset(size, size), ZIndex = z, ImageColor3 = color, ImageTransparency = alpha }, holder)
	end
	local glowC: Color3? = fx.glow or fx.glow2
	if s <= 48 then
		-- small: a faint still glow behind it, nothing moving (the party grid, the scoreboard rows)
		if glowC and fxAllowed() then img("FxGlow", T.glow, s * 1.25, z0 + 1, glowC :: Color3, 0.72) end
		return
	end
	if not fxAllowed() then return end
	local rays = if fx.rays and T.rays ~= "" then img("FxRays", T.rays, s * (fx.raysSize or 1.75), z0 + 1, fx.rays, fx.raysA or 0.3) else nil
	local glow = if glowC then img("FxGlow", T.glow, s * 1.45, z0 + 1, glowC :: Color3, fx.glowA or 0.5) else nil
	local glow2 = if fx.glow2 then img("FxGlow2", T.glow, s * 1.1, z0 + 1, fx.glow2, fx.glow2A or 0.65) else nil
	local shineG: UIGradient? = nil
	local mask = RankedStyle.SHINE[v.tier]
	if fx.shine and type(mask) == "string" and mask ~= "" then
		local sh = new("ImageLabel", { Name = "FxShine", BackgroundTransparency = 1, Image = mask, ScaleType = Enum.ScaleType.Fit,
			Size = UDim2.fromOffset(s, artH), ZIndex = z0 + 3, ImageTransparency = 0.3 }, holder)
		shineG = new("UIGradient", { Rotation = 24, Offset = Vector2.new(-1, 0), Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 1), NumberSequenceKeypoint.new(0.5, 0.15),
			NumberSequenceKeypoint.new(0.6, 1), NumberSequenceKeypoint.new(1, 1) }) }, sh)
	end
	local glints: { ImageLabel } = {}
	for i, at in fx.glints or {} do
		glints[i] = new("ImageLabel", { Name = "FxGlint", BackgroundTransparency = 1, Image = T.sparkle, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromOffset(s / 2 + (at.X - 0.5) * artH, at.Y * artH), Size = UDim2.fromOffset(0, 0), ZIndex = z0 + 4 }, holder)
	end
	local embers: { ImageLabel } = {}
	if fx.embers then
		for i = 1, 4 do
			embers[i] = new("ImageLabel", { Name = "FxEmber", BackgroundTransparency = 1, Image = T.glow, AnchorPoint = Vector2.new(0.5, 0.5),
				Size = UDim2.fromOffset(s * 0.08, s * 0.08), ZIndex = z0 + 4, ImageColor3 = fx.embers, ImageTransparency = 1 }, holder)
		end
	end
	-- the endless ones (the rays turning, the glow breathing) run while it's on screen; the timed ones (the shine, a
	-- glint, an ember) start from one slow loop
	local running: { Tween } = {}
	local function startLoops()
		if rays then table.insert(running, TweenService:Create(rays, TweenInfo.new(26, Enum.EasingStyle.Linear, Enum.EasingDirection.InOut, -1), { Rotation = 360 })) end
		if glow and fx.pulse then
			table.insert(running, TweenService:Create(glow, TweenInfo.new(fx.pulse, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true),
				{ ImageTransparency = fx.glowPeak or 0.18, Size = UDim2.fromOffset(s * 1.65, s * 1.65) }))
		end
		if glow2 and fx.pulse then
			table.insert(running, TweenService:Create(glow2, TweenInfo.new(fx.pulse * 1.3, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true),
				{ ImageTransparency = fx.glow2Peak or 0.35 }))
		end
		for _, t in running do t:Play() end
	end
	local function stopLoops()
		for _, t in running do t:Cancel() end
		table.clear(running)
	end
	task.spawn(function()
		local on = false
		local nextShine, nextGlint, nextEmber = os.clock() + 0.5, os.clock() + 1, os.clock()
		while holder.Parent do
			local show = onScreen(holder) and fxAllowed()
			if show ~= on then
				on = show
				if on then startLoops() else stopLoops() end
			end
			if on then
				local now = os.clock()
				if shineG and now >= nextShine then
					nextShine = now + fx.shine
					local g = shineG :: UIGradient
					g.Offset = Vector2.new(-1, 0)
					TweenService:Create(g, TweenInfo.new(0.9, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), { Offset = Vector2.new(1, 0) }):Play()
				end
				if #glints > 0 and now >= nextGlint then
					nextGlint = now + 1.1
					local g = glints[math.random(1, #glints)]
					local gs = s * 0.22
					g.Rotation = math.random(0, 45)
					local up = TweenService:Create(g, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromOffset(gs, gs) })
					up.Completed:Once(function()
						if g.Parent then TweenService:Create(g, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Size = UDim2.fromOffset(0, 0) }):Play() end
					end)
					up:Play()
				end
				if #embers > 0 and now >= nextEmber then
					nextEmber = now + 0.6
					local e = embers[math.random(1, #embers)]
					local x = s * (0.3 + math.random() * 0.4)
					e.Position = UDim2.fromOffset(x, artH * 0.78); e.ImageTransparency = 0.15
					TweenService:Create(e, TweenInfo.new(2.2, Enum.EasingStyle.Sine, Enum.EasingDirection.Out),
						{ Position = UDim2.fromOffset(x + (math.random() - 0.5) * s * 0.25, artH * 0.02), ImageTransparency = 1 }):Play()
				end
			end
			task.wait(if on then 0.25 else 1)
		end
		stopLoops()
	end)
end

local function emblem(parent: Instance, s: number, v: any): Frame?
	if not RankedStyle.USE_EMBLEMS or unranked(v) or placing(v) then return nil end
	local img = (if s <= 48 then RankedStyle.EMBLEMS_SMALL[v.tier] else nil) or RankedStyle.EMBLEMS[v.tier]
	if type(img) ~= "string" or img == "" then return nil end
	local z0 = if parent:IsA("GuiObject") then (parent :: GuiObject).ZIndex else 1
	local holder = new("Frame", { Name = if isParty(v) then "PartyBadge" else "RankedBadge", BackgroundTransparency = 1, Size = UDim2.fromOffset(s, s), ZIndex = z0 }, parent)
	local pips = v.div ~= nil
	local artH = if pips then math.floor(s * 0.86) else s
	new("ImageLabel", { Name = "Emblem", BackgroundTransparency = 1, Image = img, ScaleType = Enum.ScaleType.Fit,
		Position = UDim2.fromOffset(0, 0), Size = UDim2.fromOffset(s, artH), ZIndex = z0 + 2 }, holder)
	addFx(holder, s, artH, v, z0)
	if pips then
		local count = math.clamp(math.floor(v.div), 1, 3)
		local c = if isParty(v) then (PARTY[v.tier] or PARTY.napkin).color else (metal[v.tier] or metal.iron).color
		local dot = math.max(3, math.floor(s * 0.085))
		for i = 1, count do
			local p = box(holder, "Pip", s / 2 + (i - (count + 1) / 2) * dot * 1.8, s - dot * 0.9, dot, dot, c:Lerp(Color3.new(1, 1, 1), 0.3), z0 + 3)
			round(p)
			new("UIStroke", { Color = Color3.fromRGB(22, 20, 30), Thickness = math.max(1, math.floor(s / 48)) }, p) -- (the emblems' own outline)
		end
	end
	return holder
end
-- (the pictures load once, when the first screen that shows ranks comes up, so a badge doesn't pop in late)
task.defer(function()
	if not game:GetService("RunService"):IsClient() then return end
	local ids = {}
	for _, t in { RankedStyle.EMBLEMS, RankedStyle.EMBLEMS_SMALL, RankedStyle.SHINE } do for _, id in t do table.insert(ids, id) end end
	if RankedStyle.FX_TEX.rays ~= "" then table.insert(ids, RankedStyle.FX_TEX.rays) end
	if #ids > 0 then pcall(function() game:GetService("ContentProvider"):PreloadAsync(ids) end) end
end)

local function partyBadge(parent: Instance, s: number, v: any): Frame
	local pic = emblem(parent, s, v)
	if pic then return pic end
	local b = new("Frame", { Name = "PartyBadge", BackgroundTransparency = 1, Size = UDim2.fromOffset(s, s) }, parent)
	if unranked(v) or placing(v) then
		-- a hollow round tile: a dash, or a dot per placement match
		local tile = box(b, "Tile", s / 2, s * 0.46, s * 0.62, s * 0.62, CORE, 1)
		round(tile, math.floor(s * 0.16))
		new("UIStroke", { Color = if unranked(v) then GREY else PALE, Thickness = math.max(1, math.floor(s * 0.04)) }, tile)
		if unranked(v) then
			local d = box(b, "Dash", s / 2, s * 0.46, s * 0.22, math.max(2, s * 0.05), GREY, 2)
			round(d)
		else
			local need = math.max(1, math.floor(tonumber(v.need) or Ranked.PLACEMENTS))
			local played = math.clamp(math.floor(tonumber(v.n) or 0), 0, need)
			local dot = math.max(3, math.floor(s * 0.07))
			for i = 1, need do
				local f = box(b, "Dot", s / 2 + (i - (need + 1) / 2) * dot * 1.6, s * 0.46, dot, dot, if i <= played then PALE else GREY, 2)
				f.BackgroundTransparency = if i <= played then 0 else 0.55
				round(f)
			end
		end
		return b
	end
	local c = PARTY[v.tier] or PARTY.napkin
	local draw = DRAW[v.tier] or DRAW.napkin
	-- the drawing is scaled up in its box so it fills it like the duels' shields fill theirs (the player-cards session:
	-- at 53 px the art was about 30 px). its centre stays at (s/2, s*0.44), or s/2 for the top tier, which has no pips
	local S = math.floor(s * 1.3)
	local cy = if v.div ~= nil then s * 0.44 else s * 0.5
	local art = new("Frame", { Name = "Art", BackgroundTransparency = 1, Size = UDim2.fromOffset(S, S),
		Position = UDim2.fromOffset(math.floor(s / 2 - S / 2), math.floor(cy - S * 0.44)) }, b)
	draw(art, S, c)
	-- the division: pips under it
	if v.div ~= nil then
		local count = math.clamp(math.floor(v.div), 1, 3)
		local dot = math.max(3, math.floor(s * 0.075))
		for i = 1, count do
			local p = box(b, "Pip", s / 2 + (i - (count + 1) / 2) * dot * 1.7, s * 0.91, dot, dot, c.color:Lerp(Color3.new(1, 1, 1), 0.3), 5)
			round(p)
		end
	end
	return b
end

function RankedStyle.label(v: any): string
	if unranked(v) then return "UNRANKED" end
	if type(v.name) == "string" and v.name ~= "" then
		-- the player card names the mode its rank is from: "GOLD II  ·  2V2"
		if v.card == true and v.placed == true and type(v.mode) == "string" then return v.name .. "  ·  " .. (if v.mode == "party" then "PARTY" else string.upper(v.mode)) end
		return v.name
	end
	return "RANKED"
end

function RankedStyle.color(v: any): Color3
	if unranked(v) then return GREY end
	if placing(v) then return PALE end
	if isParty(v) then local c = PARTY[v.tier] or PARTY.napkin; return c.color:Lerp(Color3.new(1, 1, 1), 0.15) end
	local m = metal[v.tier] or metal.iron
	return m.color:Lerp(Color3.new(1, 1, 1), 0.25)
end

-- one shield shape, W wide, its top-left at (x, y) in the box: a rounded block over a point (a turned square)
local function shield(box: Frame, x: number, y: number, W: number, color: Color3, z: number, alpha: number?): { Frame }
	local a = alpha or 0
	local top = new("Frame", { Name = "ShieldTop", BorderSizePixel = 0, BackgroundColor3 = color, BackgroundTransparency = a, ZIndex = z,
		Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(W, math.floor(W * 0.74)) }, box)
	new("UICorner", { CornerRadius = UDim.new(0, math.max(2, math.floor(W * 0.16))) }, top)
	local side = math.floor(W / math.sqrt(2) + 0.5)
	local pt = new("Frame", { Name = "ShieldPoint", BorderSizePixel = 0, BackgroundColor3 = color, BackgroundTransparency = a, ZIndex = z,
		AnchorPoint = Vector2.new(0.5, 0.5), Rotation = 45, Position = UDim2.fromOffset(x + W / 2, y + W * 0.68),
		Size = UDim2.fromOffset(side, side) }, box)
	new("UICorner", { CornerRadius = UDim.new(0, math.max(1, math.floor(W * 0.06))) }, pt)
	return { top, pt }
end

-- a chevron (a V pointing down) centred at (cx, cy), w wide
local function chevron(box: Frame, cx: number, cy: number, w: number, thick: number, color: Color3, z: number)
	local len = w * 0.6
	for _, sgn in { -1, 1 } do
		local b = new("Frame", { Name = "Chevron", BorderSizePixel = 0, BackgroundColor3 = color, ZIndex = z, AnchorPoint = Vector2.new(0.5, 0.5),
			Rotation = sgn * -32, Position = UDim2.fromOffset(cx + sgn * w * 0.24, cy), Size = UDim2.fromOffset(math.floor(len), thick) }, box)
		new("UICorner", { CornerRadius = UDim.new(1, 0) }, b)
	end
end

function RankedStyle.badge(parent: Instance, size: number, v: any): Frame
	local s = math.max(16, math.floor(size))
	if isParty(v) then return partyBadge(parent, s, v) end -- (Party Ranked: the classic modes' playful ladder)
	local pic = emblem(parent, s, v)
	if pic then return pic end
	local box = new("Frame", { Name = "RankedBadge", BackgroundTransparency = 1, Size = UDim2.fromOffset(s, s) }, parent)
	-- the shield: 0.62 of the box wide, its point near the bottom
	local W = math.floor(s * 0.62)
	local x0, y0 = math.floor((s - W) / 2), math.floor(s * 0.1)
	if unranked(v) or placing(v) then
		local edge = if unranked(v) then GREY else PALE
		shield(box, x0, y0, W, edge, 1)
		local inset = math.max(2, math.floor(s * 0.045))
		shield(box, x0 + inset, y0 + inset, W - inset * 2, CORE, 2)
		if unranked(v) then
			local d = new("Frame", { Name = "Dash", BorderSizePixel = 0, BackgroundColor3 = GREY, ZIndex = 3, AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromOffset(s / 2, y0 + W * 0.5), Size = UDim2.fromOffset(math.floor(W * 0.36), math.max(2, math.floor(s * 0.05))) }, box)
			new("UICorner", { CornerRadius = UDim.new(1, 0) }, d)
		else
			-- a dot per placement match: played ones filled
			local need = math.max(1, math.floor(tonumber(v.need) or Ranked.PLACEMENTS))
			local played = math.clamp(math.floor(tonumber(v.n) or 0), 0, need)
			local dot = math.max(3, math.floor(W * 0.11))
			local gap = math.max(2, math.floor(dot * 0.55))
			local total = need * dot + (need - 1) * gap
			for i = 1, need do
				local f = new("Frame", { Name = "Dot", BorderSizePixel = 0, ZIndex = 3, BackgroundColor3 = if i <= played then PALE else GREY,
					BackgroundTransparency = if i <= played then 0 else 0.55,
					Position = UDim2.fromOffset(math.floor(s / 2 - total / 2 + (i - 1) * (dot + gap)), math.floor(y0 + W * 0.5 - dot / 2)),
					Size = UDim2.fromOffset(dot, dot) }, box)
				new("UICorner", { CornerRadius = UDim.new(1, 0) }, f)
			end
		end
		return box
	end
	local ti = tierIndex(v)
	local m = metal[v.tier] or metal.iron
	local light = m.color:Lerp(Color3.new(1, 1, 1), 0.35)
	-- side blades (Diamond up): two slim bars behind the shield, swept up
	if ti >= 5 then
		for _, sgn in { -1, 1 } do
			local b = new("Frame", { Name = "Blade", BorderSizePixel = 0, BackgroundColor3 = m.color, ZIndex = 1, AnchorPoint = Vector2.new(0.5, 0.5),
				Rotation = sgn * 24, Position = UDim2.fromOffset(s / 2 + sgn * W * 0.62, y0 + W * 0.42),
				Size = UDim2.fromOffset(math.max(3, math.floor(s * 0.08)), math.floor(W * 0.72)) }, box)
			new("UICorner", { CornerRadius = UDim.new(1, 0) }, b)
			new("UIGradient", { Color = ColorSequence.new(light, m.deep), Rotation = 90 }, b)
		end
	end
	-- the frame (Platinum up): a slightly bigger shield in the deep metal behind the body
	if ti >= 4 then
		local pad = math.max(2, math.floor(s * 0.045))
		shield(box, x0 - pad, y0 - pad, W + pad * 2, m.deep, 1)
	end
	-- the body, a lit edge along its top, and the dark core
	shield(box, x0, y0, W, m.color, 2)
	local lit = new("Frame", { Name = "Lit", BorderSizePixel = 0, BackgroundColor3 = light, ZIndex = 3,
		Position = UDim2.fromOffset(x0 + math.floor(W * 0.14), y0), Size = UDim2.fromOffset(math.floor(W * 0.72), math.max(1, math.floor(s * 0.03))) }, box)
	new("UICorner", { CornerRadius = UDim.new(1, 0) }, lit)
	local inset = math.max(2, math.floor(s * 0.07))
	shield(box, x0 + inset, y0 + inset, W - inset * 2, CORE, 3)
	-- crown points (Master: one, Apex: three) over the top edge
	if ti >= 6 then
		local n = if ti >= 7 then 3 else 1
		local pt = math.max(4, math.floor(s * 0.13))
		for i = 1, n do
			local off = if n == 1 then 0 else (i - 2) * W * 0.3
			local c = new("Frame", { Name = "Crown", BorderSizePixel = 0, BackgroundColor3 = if i == 2 or n == 1 then light else m.color, ZIndex = 4,
				AnchorPoint = Vector2.new(0.5, 0.5), Rotation = 45, Position = UDim2.fromOffset(s / 2 + off, y0 - pt * 0.15),
				Size = UDim2.fromOffset(pt, pt) }, box)
			new("UICorner", { CornerRadius = UDim.new(0, math.max(1, math.floor(pt * 0.15))) }, c)
		end
	end
	-- the division: chevrons (III one, II two, I three); Apex one long bright bar
	local cw = W - inset * 2
	local thick = math.max(2, math.floor(s * 0.05))
	if v.div == nil then
		local bar = new("Frame", { Name = "Top", BorderSizePixel = 0, BackgroundColor3 = light, ZIndex = 5, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromOffset(s / 2, y0 + W * 0.5), Size = UDim2.fromOffset(math.floor(cw * 0.5), thick + 1) }, box)
		new("UICorner", { CornerRadius = UDim.new(1, 0) }, bar)
	else
		local count = math.clamp(math.floor(v.div), 1, 3)
		local step = math.max(thick + 2, math.floor(cw * 0.17))
		local mid = y0 + W * 0.52
		for i = 1, count do
			chevron(box, s / 2, mid + (i - (count + 1) / 2) * step, cw * 0.62, thick, light, 5)
		end
	end
	return box
end

return RankedStyle
